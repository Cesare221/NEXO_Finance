# Integração Apple Pay (Atalhos do iPhone)

Documentação técnica da integração do Nexo Finance para importação automática de compras por aproximação via Atalhos do iOS.

> **Status de validação:** A implementação de API, migração, proxy Next.js, interface web e suítes automatizadas foi validada em ambiente local (SQLite, PostgreSQL e navegador). A **homologação real no iPhone** (compra por aproximação e inspeção dos campos exatos entregues pelo gatilho do iOS) permanece pendente.

---

## 1. Arquitetura

```text
iPhone (Atalhos / Wallet)
   │  HTTPS + Bearer nexo_ap_...
   ▼
Next.js Proxy (/api/integrations/apple-pay/[[...path]])
   │  - Limite de corpo: 16 KiB
   │  - Encaminha Authorization sem substituir pela sessão do navegador
   │  - Rotas administrativas exigem cookie de sessão + validação de Origin
   ▼
FastAPI (/integrations/apple-pay)
   │  - integration_auth: valida HTTPS (em produção), prefixo/hash SHA-256,
   │    revogação, expiração, usuário verificado e rate limit
   │  - Bloqueio de linha (FOR UPDATE) na integração e no cartão/fatura
   │  - Savepoint por evento para registrar falhas sem lançar despesa parcial
   ▼
PostgreSQL
   - apple_pay_integrations, apple_pay_mappings, apple_pay_category_rules, apple_pay_events
   - transactions (origin='APPLE_PAY', integration_event_id, merchant_original, occurred_at, currency)
```

### Regras financeiras e de idempotência

- **Moeda:** Apenas `BRL` é aceita nesta versão; outras moedas são rejeitadas com `422`.
- **Idempotência:** Restrição única `(integration_id, external_id)` em `apple_pay_events`. O mesmo `eventId` com payload idêntico retorna `200` sem duplicar lançamento; o mesmo `eventId` com payload diferente retorna `409`. Compras legítimas iguais com `eventId` diferentes são preservadas.
- **Débito vs. Crédito:** Contas de débito reduzem o saldo via `create_transaction`; cartões de crédito lançam em fatura aberta via `create_card_purchase` sem reduzir o saldo da conta antes do pagamento da fatura.
- **Fatura fechada/paga (`statement_closed`):** Compras atrasadas que cairiam em fatura já paga ou parcialmente paga são rejeitadas atomicamente, registradas como `failed` (`errorCode: "statement_closed"`) e retornam HTTP `409` com orientação para ajuste financeiro manual.
- **Pendências (`202`):** Se faltar vínculo ou categoria padrão, o evento é salvo como `pending` com seu payload original e pode ser reprocessado após a configuração.

---

## 2. Persistência e Migração

Revisão Alembic: `a701e4c9d210` (filha de `e3b7a12c9d40`).

- `apple_pay_integrations`: proprietário (`user_id`), `enabled`, `token_hash` (SHA-256), `expires_at`, `revoked_at`, `last_used_at`, `last_sync_at`, `default_category_id`, `default_reference`.
- `apple_pay_mappings`: `external_reference` único por integração, apontando para exatamente uma conta (`account_id`) ou cartão (`card_id`).
- `apple_pay_category_rules`: mapeamento de estabelecimento normalizado para `category_id`.
- `apple_pay_events`: `external_id` (UUID), payload validado, hash canônico, status (`created`, `pending`, `failed`), `transaction_id`, `review_required`, `error_code`.
- `transactions`: colunas opcionais `integration_event_id`, `merchant_original`, `occurred_at`, `currency` (preservam todos os registros anteriores).
- **LGPD:** A exportação `/auth/me/export` inclui os dados da integração e eventos sem expor `token_hash`. A exclusão de conta remove em cascata todas as tabelas da integração.

---

## 3. Endpoints

Prefixo no backend: `/integrations/apple-pay` (exposto no frontend via `/api/integrations/apple-pay`).

| Método e rota | Autenticação | Função |
| --- | --- | --- |
| `GET /` | Sessão verificada | Estado, contadores, vínculos e padrões |
| `POST /token` | Sessão verificada | Gerar/rotacionar token (`expiresInDays`); exibido uma única vez (`201`) |
| `DELETE /token` | Sessão verificada | Revogar credencial e desativar integração |
| `PUT /settings` | Sessão verificada | Ativar/desativar, categoria padrão e referência padrão |
| `PUT /mappings/{reference}` | Sessão verificada | Vincular referência externa a conta ou cartão ativo |
| `DELETE /mappings/{reference}` | Sessão verificada | Remover vínculo |
| `GET /events` | Sessão verificada | Histórico paginado e filtrado (`status`, `cardReference`, `startDate`, `endDate`) |
| `POST /events/{event_id}/retry` | Sessão verificada | Reprocessar evento `pending` ou `failed` |
| `PATCH /transactions/{transaction_id}` | Sessão verificada | Editar lançamento importado e opcionalmente salvar regra por estabelecimento |
| `POST /test` | Bearer `nexo_ap_...` | Validar credencial, vínculo e categoria sem criar despesa |
| `POST /transactions` | Bearer `nexo_ap_...` | Receber compra (`201` criada, `200` duplicada, `202` pendente, `409` conflito/fatura fechada, `422` inválida, `429` limite, `503` falha) |

---

## 4. Segurança, HTTPS e Proxy em Produção

- **HTTPS obrigatório em produção:** Quando `ENVIRONMENT=production`, `integration_auth` rejeita requisições não HTTPS (`400`).
- **Proxies reversos (Railway / Nginx / Cloudflare):** Se o TLS termina antes do Uvicorn, configure `TRUSTED_PROXY_IPS` com os IPs do proxy confiável (ou `--proxy-headers` / `--forwarded-allow-ips` no Uvicorn). Cabeçalhos `X-Forwarded-Proto` de clientes não listados em `TRUSTED_PROXY_IPS` são ignorados.
- **Variável `API_URL` no frontend:** Em produção, `API_URL` deve apontar para a URL HTTPS interna/pública da API.
- **Credenciais e observabilidade:** Apenas o hash SHA-256 do token é persistido. O Sentry usa `include_local_variables=False` e remove `vars` de stacktraces antes do envio.
- **Rate limiting:** Credenciais inválidas compartilham bucket por IP (`apple-pay-invalid`, 120/min) para evitar que um proxy compartilhado bloqueie usuários válidos; credenciais válidas têm bucket independente por `integration_id` (`apple-pay-integration`, 60/min).

---

## 5. Exemplos fictícios de requisição

> Os valores abaixo são fictícios e servem apenas para referência de contrato.

### Teste de conectividade (`POST /api/integrations/apple-pay/test`)

```json
{
  "cardReference": "cartao-principal"
}
```

### Ingestão de compra (`POST /api/integrations/apple-pay/transactions`)

```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440000",
  "amount": "85.90",
  "currency": "BRL",
  "merchant": "Padaria Exemplo",
  "occurredAt": "2026-11-28T14:30:00-03:00",
  "cardReference": "cartao-principal",
  "source": "apple_pay"
}
```

---

## 6. Limites verificados do iOS / Atalhos (homologação pendente)

- A documentação oficial da Apple para gatilhos de transação do Wallet/Atalhos confirma o disparo por cartão/aproximação e a ação HTTP (*Obter Conteúdo do URL*), mas **não garante em contrato público** os nomes exatos ou a disponibilidade de todos os campos de entrada (valor, moeda, estabelecimento, horário, identificador de cartão e ID de evento) em todas as versões do iOS.
- O guia na tela de Configurações orienta inspecionar os dados reais recebidos pelo gatilho no iPhone do usuário, usar referência manual estável por cartão, gerar/preservar um UUID por evento em reenvios e não enviar valores presumidos.
- **Fora de escopo:** Pix, cartões físicos fora do Apple Pay, notificações bancárias, Apple Watch isolado e fila offline automática com garantia de entrega em segundo plano.

---

## 7. Checklist de aceite no iPhone (pendente de execução física)

- [ ] Endpoint HTTPS de produção configurado e acessível.
- [ ] Token gerado de forma privada e validado com `POST /test` sem gerar despesa.
- [ ] Campos reais do gatilho no iPhone inspecionados (valor, moeda, estabelecimento, horário, referência, UUID).
- [ ] Compra real por aproximação importada uma única vez, conferindo saldo/fatura, categoria e dashboard.
- [ ] Reenvio com o mesmo `eventId` sem duplicar; compra igual com outro `eventId` preservada.
- [ ] Revogação do token bloqueando novos envios (`401`); ausência de internet não impedindo o pagamento físico no terminal.
