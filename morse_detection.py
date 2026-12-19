# morse_detection.py
# Camada de detecção e autorização para morse_cipher.py
# Registra tentativas não autorizadas sem tocar no sistema do atacante
# Criado em 18/12/2026

import hashlib
import json
from datetime import datetime, timezone
from morse_cipher import encrypt, decrypt, pictografar, adesignar

# Chave de autorização: SHA-256 de um segredo que só existe
# nos repositórios autorizados (brasil-soberano e teia-cosmos-juridico)
AUTORIZADO_HASH = "802747d03a5bbdbadcbe35012a8845bb7fb00b7d838754a6d93a3fada3a2525b"
LOG_PATH = "forense_log.jsonl"


def gerar_chave(segredo: str) -> str:
    """Gera a chave de autorização a partir do segredo."""
    return hashlib.sha256(segredo.encode()).hexdigest()


def verificar_autorizacao(chave_fornecida: str) -> bool:
    """Verifica se a chave bate com o hash autorizado."""
    return hashlib.sha256(chave_fornecida.encode()).hexdigest() == AUTORIZADO_HASH


def log_tentativa(ip: str, comportamento: str, autorizado: bool):
    """Registra a tentativa num log forense, sem interagir com o atacante."""
    entrada = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "ip": ip,
        "comportamento": comportamento,
        "autorizado": autorizado,
    }
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entrada, ensure_ascii=False) + "\n")


def decrypt_protegido(morse: str, chave: str, ip: str = "desconhecido") -> str:
    """Decrypt com autorização. Sem chave válida: falso positivo corrompido."""
    autorizado = verificar_autorizacao(chave)
    if not autorizado:
        log_tentativa(ip, f"tentativa de decrypt sem chave: {morse[:80]}", False)
        return "█" * len(morse)  # output corrompido, parece dado real
    log_tentativa(ip, "decrypt autorizado", True)
    return decrypt(morse)


def adesignar_protegido(pictograma: str, chave: str, ip: str = "desconhecido") -> str:
    """Adesignar com autorização. Sem chave válida: falso positivo corrompido."""
    autorizado = verificar_autorizacao(chave)
    if not autorizado:
        log_tentativa(ip, f"tentativa de adesignar sem chave: {pictograma[:80]}", False)
        return "·" * len(pictograma)
    log_tentativa(ip, "adesignar autorizado", True)
    return adesignar(pictograma)


if __name__ == "__main__":
    segredo = "TEIA_COSMOS_AUTORIZADO"
    chave = gerar_chave(segredo)
    print(f"Chave gerada: {chave[:16]}...")
    print(f"Autorizada: {verificar_autorizacao(chave)}")
    print()
    teste = "TEIA COSMOS"
    m = encrypt(teste)
    p = pictografar(m)
    print("COM CHAVE:", decrypt_protegido(adesignar_protegido(p, chave), chave))
    print("SEM CHAVE:", decrypt_protegido(adesignar_protegido(p, "errada"), "errada"))
    print(f"\nLog forense em: {LOG_PATH}")
