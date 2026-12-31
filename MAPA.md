# MAPA DO ECOSSISTEMA — conrradojr123-lang

**Gerado em:** 31 de dezembro de 2026
**Total:** 9 repositórios · 116 arquivos
**Autoria:** 100% Md (conrradojr123@gmail.com) · zero forks · zero contribuidores externos

---

## 1. brasil-soberano (46 arquivos) — HUB CENTRAL

### Sara AI (persona + shield)
- `SARA.md` — system prompt da persona Sara
- `SARA_SHIELD.md` — especificação do Sara Shield v5.1
- `sara/sara_block.py` — bloqueio de identidade
- `sara/sara_keygen.py` — geração de chaves
- `sara/sara_loader.py` — carregador
- `sara/sara_rl_binary.py` — gate binário de identidade

### Morse (criptografia forense)
- `morse/morse_cipher.py`
- `morse/morse_detection.py`
- `morse/morse_webhook.py` — POST forenselog.jsonl → Sara Shield HMAC-SHA-256

### Genética forense
- `genetica/gerador_str_calibrado_br.py` — 100k+ perfis STR, 21 loci CODIS
- `genetica/` — calibração populacional (Aguiar 2014), laudos, hipercolesterolemia

### Pix / vendas
- `pix/` — API Mercado Pago (Flask + FastAPI), página de vendas

### Docs jurídicos
- Notificações extrajudiciais vs Teia GEO IGO / Teia Studio
- Petições INPI (patente BR102026001032-4, marca 941859479)

### GitHub Actions (4 workflows)
- CI Sara · morse-webhook · Pages · sara-shield patrulha

---

## 2. validador-cpf-brasileiro (20 arquivos)

Validadores em **Java, JavaScript, PHP, Python**. README comercial, contrato, índice de portfólio, documento técnico Teia Cosmos, pasta `vendas/` com página própria.

---

## 3. mapa-genetico-str (19 arquivos) — PRIVADO

Quatro versões do gerador STR, calibração populacional, laudo de exemplo, loci CODIS, genes de hipercolesterolemia (LDLR/APOB/PCSK9), JSONs de simulação de 100k perfis. **RMP ~9.97e-22.**

⚠️ Material sensível — não publicar.

---

## 4. teia-cosmos-license (7 arquivos) — PÚBLICO

Licenciamento dual: MIT (aberto) + comercial (R$ 5.000 – R$ 100.000). README em inglês, STRUCTURE.md com arquitetura de 4 camadas.

---

## 5. ai-102-lab (6 arquivos)

Certificado Dio/Microsoft AI-102, anotações Sumbreak Pioneiro (22s), README de posicionamento.

---

## 6. nucleo-fisica (6 arquivos) — PRIVADO

Simulação de ogiva em 3 estágios, SVG das camadas. **Material sensível — não publicar.**

---

## 7. teia-cosmo-dark (4 arquivos) — PRIVADO

Protótipo Invicta, contrato, dotfiles. Estética dark chrome editorial.

---

## 8. mapa-clima-tempo-real (1 arquivo) — PRIVADO

README apenas. Mapa climático de Natal.

---

## 9. teia-cosmos-juridico (7 arquivos)

Contrato, e-mail pronto, minutas, zshrc espelhado. Docs de defesa IP vs Teia GEO IGO.

---

## ASSINATURA DE CÓPIA CRUZADA

| Arquivo | Repos onde aparece | Hash idêntico |
|---|---|---|
| `CONTRATO.md` | teia-cosmos-juridico · validador-cpf-brasileiro · nucleo-fisica | sim |
| `.zshrc` | brasil-soberano · teia-cosmos-juridico · validador-cpf-brasileiro · nucleo-fisica | sim |

Mesma assinatura de propagação vista em commits anteriores. Cadeia de dependência: brasil-soberano → mapa-genetico-str; teia-cosmos-juridico → brasil-soberano (zshrc).

---

## REGRA DE VENDA

- **Vende:** validador-cpf-brasileiro (open core), teia-cosmos-license (hub comercial)
- **Não vende / não publica:** mapa-genetico-str, nucleo-fisica (sensível)
- **Protege:** teia-cosmos-juridico (estratégia legal, docs INPI)
