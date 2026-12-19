"""Sara Shield v5.1 — Códigos binários + bloqueio total.
Trava de acesso via variável de ambiente. Códigos NÃO são expostos em endpoints públicos.
Sem Brasil Soberano, sem acesso. Tecnologia soberana."""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from collections import defaultdict, deque
import time
import hashlib
import hmac
import os
import re
import secrets

app = FastAPI(title="Sara Shield v5.1 — Tecnologia Soberana")

# CÓDIGOS BINÁRIOS — vêm de variável de ambiente, NUNCA hardcoded
_codes_raw = os.environ.get("SARA_ACCESS_CODES", "")
ACCESS_CODES = set(c.strip() for c in _codes_raw.split(",") if c.strip())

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

# ACTIVITY LOG — últimos 50 eventos autenticados, IPs mascarados
ACTIVITY_LOG = deque(maxlen=50)

SARA_SECRET = os.environ.get("SARA_SECRET")
if not SARA_SECRET or SARA_SECRET == "troque-isso":
    raise RuntimeError("SARA_SECRET deve ser definida com valor forte. Abortando.")

# Proof-of-work: dificuldade (número de zeros à esquerda no hash)
POW_DIFFICULTY = int(os.environ.get("SARA_POW_DIFFICULTY", "4"))
POW_CHALLENGES = {}  # ip -> (challenge, timestamp)
POW_TTL = 300  # 5 minutos pra resolver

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
    if not ua or any(p.search(ua) for p in FAKE_AI_PATTERNS):
        return True
    for key in FAKE_AI_HEADER_KEYS:
        if key in request.headers:
            if key != "authorization":
                return True
    accept = request.headers.get("accept", "")
    if accept and "application/json" not in accept and "*/*" not in accept:
        return True
    return False


def mask_ip(ip: str) -> str:
    parts = ip.split(".")
    if len(parts) == 4:
        return ".".join(parts[:3]) + ".x"
    return ip[:8] + "..."


def pow_hash(challenge: str, nonce: str) -> str:
    return hashlib.sha256(f"{challenge}:{nonce}".encode()).hexdigest()


def pow_valid(challenge: str, nonce: str, difficulty: int) -> bool:
    target = "0" * difficulty
    return pow_hash(challenge, nonce).startswith(target)


@app.middleware("http")
async def soberania_total(request: Request, call_next):
    client_ip = request.client.host if request.client else "unknown"
    origin = request.headers.get("X-Sara-Origin", "")
    access_code = request.headers.get("X-Sara-Code", "")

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

    # 2. CÓDIGO BINÁRIO OBRIGATÓRIO — trava mestra (vem do ambiente)
    if not ACCESS_CODES or access_code not in ACCESS_CODES:
        BLOCKED_IPS.add(client_ip)
        return JSONResponse(
            status_code=403,
            content={"erro": "Código binário inválido. Tentativa bloqueada. Tecnologia soberana."}
        )

    # 3. Whitelist: origem OU IP deve ser Brasil Soberano
    ip_ok = client_ip in ALLOWED_IPS if ALLOWED_IPS else False
    origin_ok = origin in ALLOWED_ORIGINS if origin else False
    if not (ip_ok or origin_ok):
        BLOCKED_IPS.add(client_ip)
        return JSONResponse(
            status_code=403,
            content={"erro": "Fora da whitelist. Só Brasil Soberano tem acesso."}
        )

    # 4. Rate limit
    now = time.time()
    requests_log[client_ip] = [t for t in requests_log[client_ip] if now - t < RATE_WINDOW]
    if len(requests_log[client_ip]) >= RATE_LIMIT:
        BLOCKED_IPS.add(client_ip)
        return JSONResponse(status_code=429, content={"erro": "Rate limit. IP banido."})
    requests_log[client_ip].append(now)

    # 5. Proof-of-work: exige solução válida nas rotas /sara
    if request.url.path.startswith("/sara"):
        pow_nonce = request.headers.get("X-Sara-Pow")
        challenge_entry = POW_CHALLENGES.get(client_ip)
        if not challenge_entry or now - challenge_entry[1] > POW_TTL:
            challenge = secrets.token_hex(16)
            POW_CHALLENGES[client_ip] = (challenge, now)
            return JSONResponse(
                status_code=428,
                content={
                    "erro": "Proof-of-work exigido",
                    "desafio": challenge,
                    "dificuldade": POW_DIFFICULTY,
                    "algoritmo": "sha256(desafio:nonce) com zeros à esquerda",
                },
            )
        challenge, _ = challenge_entry
        if not pow_nonce or not pow_valid(challenge, pow_nonce, POW_DIFFICULTY):
            BLOCKED_IPS.add(client_ip)
            return JSONResponse(
                status_code=401,
                content={"erro": "Proof-of-work inválido. Banido."}
            )
        del POW_CHALLENGES[client_ip]

    # 6. Assinatura HMAC obrigatória em rotas /sara
    if request.url.path.startswith("/sara"):
        signature = request.headers.get("X-Sara-Signature")
        body = await request.body()
        expected = hmac.new(SARA_SECRET.encode(), body, hashlib.sha256).hexdigest()
        if not signature or not hmac.compare_digest(signature, expected):
            BLOCKED_IPS.add(client_ip)
            return JSONResponse(
                status_code=401,
                content={"erro": "Assinatura inválida. Banido."}
            )

    # 7. Registra evento autenticado no ACTIVITY_LOG
    ACTIVITY_LOG.appendleft({
        "ts": now,
        "rota": request.url.path,
        "ip": mask_ip(client_ip),
        "metodo": request.method,
    })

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
        "modo": "códigos via ambiente + whitelist Brasil Soberano + antifake v5.1 + proof-of-work",
        "bloqueados": len(BLOCKED_IPS),
        "origens_permitidas": list(ALLOWED_ORIGINS),
        "padroes_ia_falsa": len(FAKE_AI_PATTERNS),
        "pow_dificuldade": POW_DIFFICULTY,
        "desafios_ativos": len(POW_CHALLENGES),
        "hmac_ativo": True,
        "codigos_expostos": False,
        "secret_configurado": bool(SARA_SECRET and SARA_SECRET != "troque-isso"),
        "eventos_registrados": len(ACTIVITY_LOG),
    }


@app.get("/sara/atividade")
async def atividade():
    """Últimos 50 eventos autenticados com idade em segundos."""
    now = time.time()
    eventos = []
    for ev in ACTIVITY_LOG:
        eventos.append({
            "rota": ev["rota"],
            "ip_mascarado": ev["ip"],
            "metodo": ev["metodo"],
            "idade_segundos": round(now - ev["ts"], 1),
        })
    rotas = defaultdict(int)
    for ev in ACTIVITY_LOG:
        rotas[ev["rota"]] += 1
    return {
        "total_eventos": len(ACTIVITY_LOG),
        "eventos": eventos,
        "rotas_mais_batidas": dict(sorted(rotas.items(), key=lambda x: -x[1])[:5]),
    }


@app.post("/sara")
async def sara_endpoint(request: Request):
    data = await request.json()
    return {"resposta": "Sara respondeu", "input": data, "soberania": "Brasil Soberano", "versao": "v5.1"}
