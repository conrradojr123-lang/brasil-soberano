"""Middleware de bloqueio total contra tentativas de acesso à Sara.
Bloqueia IPs, rate limit agressivo e rejeita payloads maliciosos."""
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from collections import defaultdict
import time
import hashlib
import hmac
import os

app = FastAPI(title="Sara Shield")

# IPs bloqueados permanentemente
BLOCKED_IPS = set()

# Rate limit: máx 5 requisições por minuto por IP
RATE_LIMIT = 5
RATE_WINDOW = 60
requests_log = defaultdict(list)

SARA_SECRET = os.environ.get("SARA_SECRET", "troque-isso")


@app.middleware("http")
async def block_attacks(request: Request, call_next):
    client_ip = request.client.host if request.client else "unknown"

    # 1. Bloqueio por IP
    if client_ip in BLOCKED_IPS:
        return JSONResponse(status_code=403, content={"erro": "IP bloqueado permanentemente"})

    # 2. Rate limit
    now = time.time()
    requests_log[client_ip] = [t for t in requests_log[client_ip] if now - t < RATE_WINDOW]
    if len(requests_log[client_ip]) >= RATE_LIMIT:
        BLOCKED_IPS.add(client_ip)  # bloqueio automático após abuso
        return JSONResponse(status_code=429, content={"erro": "Rate limit excedido. IP banido."})
    requests_log[client_ip].append(now)

    # 3. Validação de assinatura HMAC no header
    signature = request.headers.get("X-Sara-Signature")
    if request.url.path.startswith("/sara"):
        body = await request.body()
        expected = hmac.new(SARA_SECRET.encode(), body, hashlib.sha256).hexdigest()
        if not signature or not hmac.compare_digest(signature, expected):
            BLOCKED_IPS.add(client_ip)
            return JSONResponse(status_code=401, content={"erro": "Assinatura inválida. IP banido."})

    return await call_next(request)


@app.post("/sara/bloquear-ip")
async def bloquear_ip(request: Request):
    data = await request.json()
    ip = data.get("ip")
    if ip:
        BLOCKED_IPS.add(ip)
        return {"status": f"IP {ip} bloqueado"}
    return {"erro": "IP não informado"}


@app.get("/sara/status")
async def status():
    return {"bloqueados": len(BLOCKED_IPS), "ips": list(BLOCKED_IPS)}


# Endpoint da Sara protegido
@app.post("/sara")
async def sara_endpoint(request: Request):
    data = await request.json()
    # aqui entra o system prompt da SARA.md
    return {"resposta": "Sara respondeu", "input": data}