# MAPA — Sara Shield v5 + Teia Cosmos
Gerado em 2026-12-11. Arquitetura completa de defesa da Sara.

## 1. Camadas do Sara Shield (sara_block.py)

```
Request → [0] Antifake AI → [1] IP banido? → [2] Código binário → [3] Whitelist → [4] Rate limit → [5] Proof-of-work → [6] HMAC → Sara
```

| Camada | Função | Falha = |
|---|---|---|
| 0. Antifake | 20 padrões de UA + headers de API | Ban permanente |
| 1. Blacklist | IP já banido | 403 imediato |
| 2. Código binário | Header X-Sara-Code = A.00B.00C.00B.00 | Ban permanente |
| 3. Whitelist | Origin brasil-soberano OU IP em SARA_ALLOWED_IPS | Ban permanente |
| 4. Rate limit | 5 req/min por IP | Ban + 429 |
| 5. Proof-of-work | SHA-256 com 4 zeros, TTL 5 min | Ban + 401 |
| 6. HMAC | Assinatura no body com SARA_SECRET | Ban + 401 |

## 2. Códigos binários (NÃO expostos via API)

- Código mestre: A.00B.00C.00B.00
- Enviado só no header X-Sara-Code
- Rotação: editar ACCESS_CODES no sara_block.py e republicar
- Status endpoint confirma apenas: codigos_expostos: false

## 3. Variáveis de ambiente

- SARA_SECRET — segredo HMAC
- SARA_ALLOWED_IPS — IPs liberados (vírgula)
- SARA_ALLOWED_HOST — host liberado
- SARA_POW_DIFFICULTY — zeros do proof-of-work (default 4)

## 4. Teia Cosmos (4 camadas, doc em TESTE_CRIPTOGRAFICO.md)

1. Atração: Conpot, Cowrie, Dionaea
2. Isolamento: VLAN sem saída
3. Observação: Suricata + MITRE TTPs
4. Destruição: bloqueio permanente + range /24

## 5. Arquivos do repo brasil-soberano

- README.md — apresentação
- SARA.md — system prompt da Sara (2066 bytes)
- SARA_SHIELD.md — doc de deploy do escudo
- TESTE_CRIPTOGRAFICO.md — doc da Teia Cosmos
- sara_block.py — escudo v5.1 (7196 bytes)
- MAPA.md — este arquivo

## 6. Fluxo de ameaça

IA falsa → ban na camada 0, nem chega no código.
Bot sem código → ban na camada 2.
Humano legítimo do Brasil Soberano → código + origin + PoW + HMAC → passa.
