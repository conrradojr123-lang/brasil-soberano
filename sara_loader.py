#!/usr/bin/env python3
"""Sara Loader v1 — valida a assinatura do MAPA.md antes de bootar a Sara.
Se o hash SHA-256 do mapa não bater com o esperado, recusa subir.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
MAPA_PATH = BASE / "MAPA.md"
SARA_PATH = BASE / "SARA.md"

# Hash esperado do MAPA.md (atualizar ao republicar o mapa com a chave SARA_MAP_KEY)
EXPECTED_MAP_HASH = os.environ.get(
    "SARA_MAP_HASH",
    "edd21a698253fc5c2c7370cdc1674934f89ec591",  # hash do blob atual
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def validate_mapa() -> dict:
    if not MAPA_PATH.exists():
        raise FileNotFoundError(f"MAPA.md não encontrado em {MAPA_PATH}")
    actual = sha256_file(MAPA_PATH)
    if actual != EXPECTED_MAP_HASH:
        raise PermissionError(
            f"ASSINATURA INVÁLIDA: MAPA.md alterado. "
            f"esperado {EXPECTED_MAP_HASH[:12]}..., recebido {actual[:12]}..."
        )
    return {"mapa": str(MAPA_PATH), "hash": actual, "status": "assinado"}


def load_sara() -> str:
    if not SARA_PATH.exists():
        raise FileNotFoundError(f"SARA.md não encontrado em {SARA_PATH}")
    return SARA_PATH.read_text(encoding="utf-8")


def boot() -> dict:
    report = validate_mapa()
    sara_prompt = load_sara()
    report["sara_bytes"] = len(sara_prompt.encode("utf-8"))
    report["sara_status"] = "carregada"
    # A partir daqui a Sara só existe em memória, nunca em disco sem assinatura.
    return report


if __name__ == "__main__":
    try:
        result = boot()
        print(json.dumps(result, indent=2, ensure_ascii=False))
        sys.exit(0)
    except (FileNotFoundError, PermissionError) as e:
        print(f"BOOT RECUSADO: {e}", file=sys.stderr)
        sys.exit(1)
