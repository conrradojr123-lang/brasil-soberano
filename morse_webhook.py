#!/usr/bin/env python3
"""Camada de alerta: pluga o log forense do morse_detection num webhook.

Lê forense_log.jsonl, e pra cada entrada nova dispara um POST JSON
pro endpoint configurado (Sara Shield, e-mail gateway, Discord, etc).
Sem tocar em sistema de terceiros — só notifica.
"""

import hashlib
import hmac
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

LOG_FILE = Path(__file__).parent / "forense_log.jsonl"
STATE_FILE = Path(__file__).parent / ".webhook_state"

WEBHOOK_URL = os.environ.get("SARA_SHIELD_WEBHOOK", "")
WEBHOOK_SECRET = os.environ.get("SARA_SHIELD_SECRET", "TEIA_COSMOS_AUTORIZADO")


def _assinatura(payload: bytes) -> str:
    return hmac.new(
        WEBHOOK_SECRET.encode(), payload, hashlib.sha256
    ).hexdigest()


def _carregar_estado() -> set:
    if STATE_FILE.exists():
        return set(STATE_FILE.read_text().splitlines())
    return set()


def _salvar_estado(processados: set):
    STATE_FILE.write_text("\n".join(sorted(processados)))


def _disparar(entrada: dict) -> bool:
    if not WEBHOOK_URL:
        print("[webhook] SARA_SHIELD_WEBHOOK nao definido, so logando.")
        return False
    payload = json.dumps(entrada, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        WEBHOOK_URL,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "X-Teia-Signature": _assinatura(payload),
            "User-Agent": "morse-webhook/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return 200 <= resp.status < 300
    except Exception as e:
        print(f"[webhook] falha: {e}")
        return False


def processar():
    if not LOG_FILE.exists():
        print("[webhook] forense_log.jsonl ainda nao existe.")
        return
    processados = _carregar_estado()
    novas = 0
    for linha in LOG_FILE.read_text().splitlines():
        linha = linha.strip()
        if not linha or linha in processados:
            continue
        try:
            entrada = json.loads(linha)
        except json.JSONDecodeError:
            continue
        ok = _disparar(entrada)
        processados.add(linha)
        novas += 1
        status = "ok" if ok else "pendente"
        print(f"[webhook] tentativa {entrada.get('ts', '?')} -> {status}")
    _salvar_estado(processados)
    print(f"[webhook] {novas} entradas novas processadas.")


if __name__ == "__main__":
    processar()
