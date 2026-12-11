"""Sara Shield v3 — Bloqueio total + detecção de IAs falsas.
Só o projeto Brasil Soberano tem acesso. IAs falsas, bots e clones são banidos na hora."""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from collections import defaultdict
import time
import hashlib
import hmac
import os
import re

app = FastAPI(title="Sara Shield v3 — Tecnologia Soberana")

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

# Assinaturas de IAs falsas / clones / bots conhecidos
FAKE_AI_PATTERNS = [
    re.compile(r"openai", re.I),
    re.compile(r"anthropic", re.I),
    re.compile(r"claude-bot", re.I),
    re.compile(r"gptbot", re.I),
    re.compile(r"chatgpt", re.I),
    re.compile(r"perplexity", re.I),
    re.compile(r"bytespider", re.I),
    re.compile(r"ccbot", re.I),
    re.compile(r"scrapy", re.I),
    re.compile(r"python-requests", re.I),
    re.compile(r"curl/", re.I),
    re.compile(r"wget", re.I),
    re.compile(r"libwww", re.I),
    re.compile(r"java/", re.I),
    re.compile(r"go-http-client", re.I),
    re.compile(r"masscan", re.I),
    re.compile(r"nmap", re.I),
    re.compile(r"nikto", re.I),
    re.compile(r"sqlmap", re.I),
    re.compile(r"zgrab", re.I),
]

FAKE_AI_HEADER_KEYS = {
    "x-openai-key", "x-anthropic-key", "x-api-key",
    "authorization", "x-goog-api-key", "x-ms-client-request-id",
}


def is_fake_ai(request: Request) -> bool:
    ua = request.headers.get("user-agent", "")
    # User-agent vazio ou batendo em padrão de IA falsa
    if not ua or any(p.search(ua) for p in FAKE_AI_PATTERNS):
        return True
    # Headers típicos de API de IA falsa
    for key in FAKE_AI_HEADER_KEYS:
        if key in request.headers:
            # autorização só é aceita se vier com a assinatura HMAC válida
            if key != "authorization":
                return True
    # Ausência de Accept ou Accept estranho
    accept = request.headers.get("accept", "")
    if accept and "application/json" not in accept and "*/*" not in accept:
        return True
    return False


@app.middleware("http")
async def soberania_total(request: Request, call_next):
    client_ip = request.client.host if request.client else "unknown"
    origin = request.headers.get("X-Sara-Origin", "")

    # 0. IA falsa / bot / clone — banimento imediato
    if is_fake_ai(request):
        BLOCKED_IPS.add(client_ip)
        return JSONResponse(
            status_code=403,
            content={"erro": "IA falsa detectada. Banimento permanente."}
        )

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
        "modo": "whitelist Brasil Soberano + antifake v3",
        "bloqueados": len(BLOCKED_IPS),
        "ips_bloqueados": list(BLOCKED_IPS),
        "origens_permitidas": list(ALLOWED_ORIGINS),
        "padroes_ia_falsa": len(FAKE_AI_PATTERNS),
    }


@app.post("/sara")
async def sara_endpoint(request: Request):
    data = await request.json()
    return {"resposta": "Sara respondeu", "input": data, "soberania": "Brasil Soberano"}