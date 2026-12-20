"""
Endpoint Flask para gerar cobrança Pix via API Mercado Pago.

Uso:
    POST /gerar-pix
    {
        "valor": 50.00,
        "descricao": "Pagamento Sara AI - plano mensal",
        "email_pagador": "cliente@email.com",
        "expiracao_minutos": 30
    }

Requer variável de ambiente MERCADOPAGO_ACCESS_TOKEN.
"""

import os
import requests
from datetime import datetime, timedelta, timezone
from flask import Flask, request, jsonify

app = Flask(__name__)

MP_API = "https://api.mercadopago.com/v1/payments"
ACCESS_TOKEN = os.environ.get("MERCADOPAGO_ACCESS_TOKEN", "")


def criar_cobranca_pix(valor: float, descricao: str, email_pagador: str,
                      expiracao_minutos: int = 30) -> dict:
    """Cria uma cobrança Pix e devolve QR code + código copia-e-cola."""
    if not ACCESS_TOKEN:
        raise ValueError("MERCADOPAGO_ACCESS_TOKEN não configurado")

    agora = datetime.now(timezone(timedelta(hours=-3)))
    expiracao = agora + timedelta(minutes=expiracao_minutos)

    payload = {
        "transaction_amount": round(valor, 2),
        "description": descricao,
        "payment_method_id": "pix",
        "payer": {"email": email_pagador},
        "date_of_expiration": expiracao.strftime("%Y-%m-%dT%H:%M:%S.000-03:00"),
    }

    resp = requests.post(
        MP_API,
        json=payload,
        headers={
            "Authorization": f"Bearer {ACCESS_TOKEN}",
            "Content-Type": "application/json",
        },
        timeout=20,
    )
    resp.raise_for_status()
    data = resp.json()

    tx = data.get("point_of_interaction", {}).get("transaction_data", {})
    return {
        "payment_id": data.get("id"),
        "status": data.get("status"),
        "qr_code_base64": tx.get("qr_code_base64"),
        "qr_code_copia_cola": tx.get("qr_code"),
        "ticket_url": tx.get("ticket_url"),
        "expiracao": expiracao.isoformat(),
    }


@app.route("/gerar-pix", methods=["POST"])
def gerar_pix():
    body = request.get_json(force=True, silent=True) or {}
    valor = body.get("valor")
    descricao = body.get("descricao", "Cobrança Pix")
    email_pagador = body.get("email_pagador", "pagador@example.com")
    expiracao_minutos = int(body.get("expiracao_minutos", 30))

    if not valor or float(valor) <= 0:
        return jsonify({"erro": "valor deve ser maior que zero"}), 400

    try:
        resultado = criar_cobranca_pix(
            valor=float(valor),
            descricao=descricao,
            email_pagador=email_pagador,
            expiracao_minutos=expiracao_minutos,
        )
        return jsonify(resultado), 201
    except requests.HTTPError as e:
        return jsonify({"erro": "Mercado Pago recusou", "detalhe": str(e)}), 502
    except Exception as e:
        return jsonbify_erro(e)


def jsonbify_erro(e):
    return jsonify({"erro": type(e).__name__, "detalhe": str(e)}), 500


@app.route("/health")
def health():
    return jsonify({"ok": True, "token_configurado": bool(ACCESS_TOKEN)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
