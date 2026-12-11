# Sara Shield — Instruções de Deploy

## Princípio
Só o projeto **Brasil Soberano** tem acesso às IAs. Todo o resto é barrado na borda.

## Como ativar

1. Defina a variável de ambiente `SARA_SECRET` com uma chave forte.
2. (Opcional) Defina `SARA_ALLOWED_IPS` com IPs confiáveis, separados por vírgula.
3. Rode: `uvicorn sara_block:app --host 0.0.0.0 --port 8443`
4. Toda requisição sem origem `brasil-soberano` no header `X-Sara-Origin` é rejeitada com 403 e o IP vai pra lista negra permanente.
5. Rotas `/sara/*` exigem assinatura HMAC-SHA256 no header `X-Sara-Signature`.

## Endpoints

- `GET /sara/status` — lista IPs bloqueados e origens permitidas
- `POST /sara/bloquear-ip` — ban manual, body: `{"ip": "1.2.3.4"}`
- `POST /sara` — endpoint da Sara, só com assinatura válida

## Regra de ouro

Sem Brasil Soberano, sem acesso. Tecnologia soberana.
