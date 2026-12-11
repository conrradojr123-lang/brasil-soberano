#!/usr/bin/env python3
"""Sara Loader v2 — valida assinatura Ed25519 do MAPA.md antes de bootar a Sara.
A chave pública fica embutida; a privada nunca sai da sua máquina.
"""
import base64
import hashlib
import json
import os
import sys
from pathlib import Path

try:
    from nacl.signing import VerifyKey
    from nacl.exceptions import BadSignatureError
    NACL = True
except ImportError:
    NACL = False

BASE = Path(__file__).resolve().parent
MAPA_PATH = BASE / "MAPA.md"
SARA_PATH = BASE / "SARA.md"
SIG_PATH = BASE / "MAPA.md.sig"

# Chave pública Ed25519 (32 bytes, base64). Troque pela sua.
PUBLIC_KEY_B64 = os.environ.get(
    "SARA_ED25519_PUBLIC",
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="  # placeholder — substitua
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_ed25519(data: bytes, signature: bytes, public_b64: str) -> bool:
    if not NACL:
        raise ImportError("PyNaCl não instalado. pip install pynacl")
    vk = VerifyKey(base64.b64decode(public_b64))
    try:
        vk.verify(data, signature)
        return True
    except BadSignatureError:
        return False


def validate_mapa() -> dict:
    if not MAPA_PATH.exists():
        raise FileNotFoundError(f"MAPA.md não encontrado em {MAPA_PATH}")
    data = MAPA_PATH.read_bytes()
    if SIG_PATH.exists():
        sig = SIG_PATH.read_bytes()
        if not verify_ed25519(data, sig, PUBLIC_KEY_B64):
            raise PermissionError("ASSINATURA ED25519 INVÁLIDA: MAPA.md adulterado")
        method = "ed25519"
    else:
        # fallback: hash SHA-256 se ainda não houver assinatura
        expected = os.environ.get("SARA_MAP_HASH", "")
        if expected and sha256_file(MAPA_PATH) != expected:
            raise PermissionError("ASSINATURA INVÁLIDA: MAPA.md alterado (fallback hash)")
        method = "sha256-fallback"
    return {"mapa": str(MAPA_PATH), "hash": sha256_file(MAPA_PATH), "status": "assinado", "method": method}


def load_sara() -> str:
    if not SARA_PATH.exists():
        raise FileNotFoundError(f"SARA.md não encontrado em {SARA_PATH}")
    return SARA_PATH.read_text(encoding="utf-8")


def boot() -> dict:
    report = validate_mapa()
    sara_prompt = load_sara()
    report["sara_bytes"] = len(sara_prompt.encode("utf-8"))
    report["sara_status"] = "carregada"
    return report


if __name__ == "__main__":
    try:
        result = boot()
        print(json.dumps(result, indent=2, ensure_ascii=False))
        sys.exit(0)
    except (FileNotFoundError, PermissionError, ImportError) as e:
        print(f"BOOT RECUSADO: {e}", file=sys.stderr)
        sys.exit(1)
