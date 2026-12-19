#!/usr/bin/env python3
"""Webhook de alerta para o Sara Shield — integra o log forense do morse_detection."""

import json
import hashlib
import hmac
import time
import urllib.request
from pathlib import Path

LOG_FILE = Path("forense_log.jsonl")
WEBHOOK_URL = "http://localhost:8787/sara/alerta"  # endpoint do Sara Shield
SECRET = b"TEIA_COSMOS_AUTORIZADO"


def assinar(payload: bytes) -> str:
    return hmac.new(SECRET, payload, hashlib.sha256).hexdigest()


def enviar_alerta(evento: dict) -> bool:
    corpo = json.dumps(evento, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        WEBHOOK_URL,
        data=corpo,
        headers={
            "Content-Type": "application/json",
            "X-Sara-Signature": assinar(corpo),
            "X-Sara-Timestamp": str(int(time.time())),
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status == 200
    except Exception as e:
        print(f"[webhook] falha ao enviar: {e}")
        return False


def processar_log():
    if not LOG_FILE.exists():
        print("[webhook] nenhum log forense encontrado")
        return
    enviados = 0
    for linha in LOG_FILE.read_text(encoding="utf-8").splitlines():
        if not linha.strip():
            continue
        evento = json.loads(linha)
        if evento.get("alerta_enviado"):
            continue
        if enviar_alerta(evento):
            evento["alerta_enviado"] = True
            evento["alerta_ts"] = int(time.time())
            enviados += 1
    # reescreve o log marcando os enviados
    linhas = LOG_FILE.read_text(encoding="utf-8").splitlines()
    novas = []
    for linha in linhas:
        if linha.strip():
            ev = json.loads(linha)
            novas.append(json.dumps(ev, ensure_ascii=False))
    LOG_FILE.write_text("\n".join(novas) + "\n", encoding="utf-8")
    print(f"[webhook] {enviados} alerta(s) enviados pro Sara Shield")


if __name__ == "__main__":
    processar_log()