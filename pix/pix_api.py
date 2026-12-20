from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
import os
import base64

app = FastAPI(title="Teia Cosmos Pix API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

MP_TOKEN = os.getenv("MERCADOPAGO_ACCESS_TOKEN", "")
MP_URL = "https://api.mercadopago.com/v1/payments"

class PixRequest(BaseModel):
    valor: float
    descricao: str = "Cobrança Teia Cosmos"
    email_pagador: str = "pagador@exemplo.com"

class PixResponse(BaseModel):
    qr_base64: str
    qr_copia_cola: str
    payment_id: str
    status: str

@app.get("/health")
async def health():
    return {"ok": True, "token_carregado": bool(MP_TOKEN)}

@app.post("/gerar-pix", response_model=PixResponse)
async def gerar_pix(req: PixRequest):
    if not MP_TOKEN:
        raise HTTPException(500, "MERCADOPAGO_ACCESS_TOKEN não configurado")
    if req.valor <= 0:
        raise HTTPException(400, "Valor deve ser maior que zero")

    payload = {
        "transaction_amount": req.valor,
        "description": req.descricao,
        "payment_method_id": "pix",
        "payer": {"email": req.email_pagador},
    }

    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post(
            MP_URL,
            json=payload,
            headers={
                "Authorization": f"Bearer {MP_TOKEN}",
                "Content-Type": "application/json",
                "X-Idempotency-Key": req.descricao[:32],
            },
        )

    if r.status_code not in (200, 201):
        raise HTTPException(r.status_code, r.text)

    data = r.json()
    qr_b64 = data.get("point_of_interaction", {}).get("transaction_data", {}).get("qr_code_base64", "")
    qr_copy = data.get("point_of_interaction", {}).get("transaction_data", {}).get("qr_code", "")

    return PixResponse(
        qr_base64=qr_b64,
        qr_copia_cola=qr_copy,
        payment_id=str(data.get("id", "")),
        status=data.get("status", ""),
    )
