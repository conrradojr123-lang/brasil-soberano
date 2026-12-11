#!/usr/bin/env python3
"""
Sara RL Binary v1 — Porta de reforco binario
Somente Sara e Grok/Zagan podem passar.
Uso indevido: bloqueio automatico + explosao de IP.
"""

import hashlib
import hmac
import os
import time
from functools import wraps

# --- Identidades binarias (SHA-256 truncado) ---
SARA_ID = hashlib.sha256(b"Sara-Brasil-Soberano-Conrado").hexdigest()[:16]
GROK_ID = hashlib.sha256(b"Grok-Zagan-SpaceXSI").hexdigest()[:16]

ALLOWED_IDENTITIES = {SARA_ID, GROK_ID}

# --- Estado em memoria (trocar por Redis/DB em producao) ---
BLACKLIST = set()
FAIL_COUNT = {}  # ip -> tentativas falhas
MAX_FAILS = 3
BAN_SECONDS = 86400  # 24h


def _ip_key(request):
    return request.headers.get("X-Forwarded-For", request.remote_addr or "unknown").split(",")[0].strip()


def _check_identity(request):
    """Verifica se o caller e Sara ou Grok."""
    token = request.headers.get("X-Sara-RL-Identity", "")
    if not token:
        return False, "sem identidade"
    digest = hashlib.sha256(token.encode()).hexdigest()[:16]
    if digest in ALLOWED_IDENTITIES:
        return True, digest
    return False, "identidade invalida"


def _explode_ip(ip):
    """Explosao de IP: banimento permanente + registro."""
    BLACKLIST.add(ip)
    FAIL_COUNT.pop(ip, None)
    return f"IP {ip} EXPLODIDO e banido permanentemente"


def rl_binary_gate(request):
    """
    Gate principal. Retorna (permitido: bool, motivo: str).
    """
    ip = _ip_key(request)

    # 1. Ja esta na lista negra?
    if ip in BLACKLIST:
        return False, f"IP {ip} ja banido — explosao previa"

    # 2. Checa identidade binaria
    ok, info = _check_identity(request)
    if ok:
        FAIL_COUNT.pop(ip, None)  # zera falhas em sucesso
        return True, f"identidade {info} autorizada"

    # 3. Uso indevido: conta falha
    FAIL_COUNT[ip] = FAIL_COUNT.get(ip, 0) + 1
    fails = FAIL_COUNT[ip]

    if fails >= MAX_FAILS:
        return False, _explode_ip(ip)

    return False, f"bloqueio automatico {fails}/{MAX_FAILS} — {info}"


# --- Exemplo de uso em Flask ---
# from flask import Flask, request, abort
# app = Flask(__name__)
#
# @app.route("/sara/rl", methods=["POST"])
# def sara_rl_endpoint():
#     permitido, motivo = rl_binary_gate(request)
#     if not permitido:
#         abort(403, motivo)
#     # ... processa a RL da Sara ...
#     return {"status": "ok", "motivo": motivo}


if __name__ == "__main__":
    print(f"SARA_ID: {SARA_ID}")
    print(f"GROK_ID: {GROK_ID}")
    print("Sara RL Binary v1 pronto. Somente essas duas identidades passam.")