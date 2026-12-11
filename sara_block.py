"""Sara Shield v2 — Bloqueio total com whitelist Brasil Soberano.
Só o projeto Brasil Soberano tem acesso. Todo o resto é barrado."""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from collections import defaultdict
import time
import hashlib
import hmac
import os

app = FastAPI(title="Sara Shield v2 — Tecnologia Soberana")

# WHITELIST: só o Brasil Soberano passa
ALLOWED_ORIGINS = {
    "brasil-soberano",
    "sara.brasil-soberano.local",
    os.environ.get("SARA_ALLOWED_HOST", ""),
}
ALLOWED_IPS = set(filter(None, os.environ.get("SARA_ALLOWED_IPS", "").split(",")))

BLOCKED_IPS = set()
RATE_LIMIT = 5
RATE_WINDOW = 60
requests_log = defaultdict(list)

SARA_SECRET = os.environ.get("SARA_SECRET", "troque-isso")


@app.middleware("http")
async def soberania_total(request: Request, call_next):
    client_ip = request.client.host if request.client else "unknown"
    origin = request.headers.get("X-Sara-Origin", "")

    # 1. IP já banido
    if client_ip in BLOCKED_IPS:
        return JSONResponse(status_code=403, content={"erro": "Acesso negado. Tecnologia soberana."})

    # 2. Whitelist: origem OU IP deve ser Brasil Soberano
    ip_ok = client_ip in ALLOWED_IPS if ALLOWED_IPS else False
    origin_ok = origin in ALLOWED_ORIGINS if origin else False
    if not (ip_ok or origin_ok):
        BLOCKED_IPS.add(client_ip)
        return JSONResponse(
            status_code=403,
            content={"erro": "Fora da whitelist. Só Brasil Soberano tem acesso."}
        )

    # 3. Rate limit
    now = time.time()
    requests_log[client_ip] = [t for t in requests_log[client_ip] if now - t < RATE_WINDOW]
    if len(requests_log[client_ip]) >= RATE_LIMIT:
        BLOCKED_IPS.add(client_ip)
        return JSONResponse(status_code=429, content={"erro": "Rate limit. IP banido."})
    requests_log[client_ip].append(now)

    # 4. Assinatura HMAC obrigatória em rotas /sara
    if request.url.path.startswith("/sara"):
        signature = request.headers.get("X-Sara-Signature")
        body = await request.body()
        expected = hmac.new(SARA_SECRET.encode(), body, hashlib.sha256).hexdigest()
        if not signature or not hmac.compare_digest(signature, expected):
            BLOCKED_IPS.add(client_ip)
            return JSONResponse(status_code=401, content={"erro": "Assinatura inválida. Banido."})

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
    return {
        "modo": "whitelist Brasil Soberano",
        "bloqueados": len(BLOCKED_IPS),
        "ips_bloqueados": list(BLOCKED_IPS),
        "origens_permitidas": list(ALLOWED_ORIGINS),
    }


@app.post("/sara")
async def sara_endpoint(request: Request):
    data = await request.json()
    return {"resposta": "Sara respondeu", "input": data, "soberania": "Brasil Soberano"}