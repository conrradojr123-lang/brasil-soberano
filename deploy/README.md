# Sara Shield v5.1 — Deploy Pack

## Quick start (local)

```bash
cp deploy/.env.example deploy/.env
# Edit deploy/.env with strong SARA_SECRET and SARA_ACCESS_CODES
docker build -f deploy/Dockerfile -t sara-shield .
docker run -p 8000:8000 --env-file deploy/.env sara-shield
```

## Endpoints

- `GET /sara/status` — system status (no auth)
- `GET /sara/atividade` — last 50 authenticated events (requires code + PoW + HMAC)
- `POST /sara` — main endpoint (requires code + PoW + HMAC)
- `POST /sara/bloquear-ip` — manually block an IP

## Security layers

1. Fake AI / bot detection (21 patterns) — instant permanent ban
2. IP ban list
3. Binary access codes via environment (never hardcoded)
4. Whitelist: Brasil Soberano origin or allowed IP
5. Rate limit: 5 requests/minute, then ban
6. Proof-of-work SHA-256 (4 leading zeros, 5 min TTL)
7. HMAC-SHA-256 signature on /sara routes

## Production deploy

1. Push this repo — GitHub Actions builds the image to ghcr.io
2. Create a Render or Fly.io service from the image
3. Set env vars from deploy/.env.example in the platform dashboard
4. Point DNS and test /sara/status

## Generate secrets

```bash
openssl rand -hex 32   # SARA_SECRET
openssl rand -hex 8    # each SARA_ACCESS_CODE
```
