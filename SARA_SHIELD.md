# Sara Shield — Instruções de Deploy v5.1

## Princípio
Só o projeto **Brasil Soberano** tem acesso às IAs. Todo o resto é barrado na borda.

## Variáveis de ambiente obrigatórias

1. `SARA_SECRET` — chave HMAC forte. **Obrigatória.** O Shield aborta na inicialização se estiver ausente ou com valor fraco.
2. `SARA_ACCESS_CODES` — códigos binários separados por vírgula (ex: `A.00B.00C.00B.00`). **Nunca** hardcoded no fonte.
3. `SARA_ALLOWED_IPS` — IPs confiáveis separados por vírgula (opcional).
4. `SARA_ALLOWED_HOST` — host adicional permitido (opcional).
5. `SARA_POW_DIFFICULTY` — dificuldade do proof-of-work, padrão 4 (opcional).

## Como ativar

1. Exporte as variáveis acima num arquivo `.env` **fora** do repositório (adicione `.env` ao `.gitignore`).
2. Rode: `uvicorn sara_block:app --host 0.0.0.0 --port 8443`
3. Toda requisição sem origem `brasil-soberano` no header `X-Sara-Origin` é rejeitada com 403 e o IP vai pra lista negra permanente.
4. Rotas `/sara/*` exigem: código binário válido (`X-Sara-Code`), proof-of-work (`X-Sara-Pow`) e assinatura HMAC (`X-Sara-Signature`).

## Endpoints

- `GET /sara/status` — lista IPs bloqueados e origens permitidas
- `POST /sara/bloquear-ip` — ban manual, body: `{"ip": "1.2.3.4"}`
- `POST /sara` — endpoint da Sara, só com assinatura válida

## Regra de ouro

Sem Brasil Soberano, sem acesso. Nada sensível no código-fonte. Tecnologia soberana.
