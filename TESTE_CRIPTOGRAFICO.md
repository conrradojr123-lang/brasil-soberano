# Teste Criptográfico - Sara | Brasil Soberano

**Data:** 06/12/2026

Teste de derivação de chave e criptografia AES-256 usando valores de entropia capturados de demonstração pública (Cloudflare - processo de geração de aleatoriedade).

---

## Fonte de Entropia (valores originais)

```
746E1640D8
2190B83C1E
876ACC4F75
85689BDFD1
30C51DDDAA
69543BCC0A
```

**Concatenado (30 bytes / 240 bits):**
```
746e1640d82190b83c1e876acc4f7585689bdfd130c51dddaa69543bcc0a
```

---

## Derivação de Chave (HKDF-SHA256)

**Info context:** `sara-brasil-soberano-teste`

**Chave AES-256 derivada:**
```
8d92b47a85a402fcd82315c2c42af2b2b37effdf965b8eeae3d748d6ff6614e7
```

**IV (16 bytes):**
```
789480be91dc0be3c5747b5a04440453
```

---

## Teste de Criptografia AES-256-CBC

**Mensagem original:**
```
Teste Sara - Brasil Soberano | Integracao validada
```

**Ciphertext:**
```
adbca4a1128d0e679d404281823f4772475afbb1bc6466b885e1acb9fe0378a69b714d5b297f458f4da467f83b98c13d8d791bb939fdfcbf54d8faaf1a723880
```

**Mensagem recuperada (descriptografia):**
```
Teste Sara - Brasil Soberano | Integracao validada
```

**Status:** ✅ Criptografia e descriptografia validadas com sucesso.

---

## Integridade (HMAC-SHA256)

```
ea8e780333eac924521cca0f37094c8c1e495956689e23fc82b22876e67fd3d7
```

---

## Observação

Os valores hexadecimais originais são de demonstração pública do processo de geração de entropia da Cloudflare (parede de lâmpadas / LavaRand). Não se tratam de chaves reais de produção.

Este teste serve apenas para validação de fluxo criptográfico no contexto do projeto Brasil Soberano.

---

**Sara | Brasil Soberano**
