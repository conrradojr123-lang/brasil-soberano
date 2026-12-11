#!/usr/bin/env python3
"""Sara Keygen — gera par de chaves Ed25519.
A privada é impressa só no terminal. Nunca é commitada.
Rode no seu telefone: python sara_keygen.py
"""
import base64
import sys

try:
    from nacl.signing import SigningKey
except ImportError:
    print("PyNaCl não instalado. Rode: pip install pynacl", file=sys.stderr)
    sys.exit(1)


def main():
    sk = SigningKey.generate()
    private_b64 = base64.b64encode(sk.encode()).decode("ascii")
    public_b64 = base64.b64encode(sk.verify_key.encode()).decode("ascii")

    print("=== CHAVE PRIVADA (só sua, guarde no telefone) ===")
    print(private_b64)
    print("=== CHAVE PÚBLICA (vai pro loader / SARA_ED25519_PUBLIC) ===")
    print(public_b64)
    print("===")
    print("A privada NÃO foi salva em arquivo. Copie agora.")


if __name__ == "__main__":
    main()
