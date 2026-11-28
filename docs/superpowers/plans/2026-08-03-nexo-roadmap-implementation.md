# Nexo Roadmap Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Transformar o roadmap do Nexo Finance em uma sequência de entregas diárias, priorizando o núcleo financeiro, depois planejamento, automações, IA e evolução SaaS.

**Architecture:** O projeto segue monorepo com frontend Next.js em `apps/web` e API FastAPI em `apps/api`. Novas funcionalidades devem nascer primeiro no domínio/API com modelos, schemas, services, endpoints e testes, depois ganhar BFF/rotas Next e interface. Itens grandes, como automações externas, IA avançada e billing SaaS, devem ser tratados como planos técnicos separados antes da execução.

**Tech Stack:** Next.js 15, React 19, TypeScript, FastAPI, SQLAlchemy, Alembic, PostgreSQL, pytest, smoke tests em Node, Sentry.

## Global Constraints

- Preservar autenticação por usuário em todas as operações financeiras.
- Não alterar saldos sem teste cobrindo o impacto financeiro.
- Operações criadas pelo Fin devem passar por proposta, confirmação explícita, idempotência e auditoria.
- Não registrar dados sensíveis em logs, Sentry ou eventos de auditoria.
- Preferir entregas pequenas, verificáveis e com commit ao final de cada bloco.
- Manter o app utilizável ao fim de cada dia de trabalho.

---

## Current Baseline

Já implementado no código:

- Auth, sessões, recuperação de senha, verificação de email e MFA.
- Dashboard financeiro com saldo, receitas, despesas, fluxo de caixa, faturas abertas e vencimentos.
- CRUD de contas e categorias.
- Cadastro/listagem/exclusão de receitas e despesas.
- Backend de transferências.
- Backend de cartões, compras no cartão, faturas e pagamento de fatura.
- Backend de parcelas e recorrências.
- Fin básico com chat, propostas, confirmação, cancelamento, idempotência e auditoria.
- PWA, tela offline, service worker e botão de instalação.
- Observabilidade/logging com Sentry e scrubbing.

Principais lacunas atuais:

- UI de transferências, recorrências e parcelas.
- Filtros/pesquisa completos em transações.
- Relatórios financeiros mais profundos.
- Orçamentos, metas, alertas e projeção de saldo.
- Automações externas: WhatsApp, Telegram, CSV, Google Sheets e notificações.
- IA avançada: categorização automática, resumo mensal, anomalias, sugestões e hábitos.
- SaaS: planos, assinaturas, pagamentos, admin, roles e gestão de usuários.
- Integrações financeiras autorizadas.

---

## File Map

Backend financeiro:

- `apps/api/app/models/`: modelos SQLAlchemy.
- `apps/api/app/schemas/financial.py`: contratos de entrada/saída financeiros.
- `apps/api/app/services/financial_service.py`: regras de negócio financeiras.
- `apps/api/app/api/financial.py`: endpoints financeiros.
- `apps/api/alembic/versions/`: migrations.
- `apps/api/tests/test_financial.py`: testes de domínio financeiro.

Backend Fin/IA:

- `apps/api/app/models/action_proposal.py`
- `apps/api/app/models/action_execution.py`
- `apps/api/app/models/audit_event.py`
- `apps/api/app/schemas/assistant.py`
- `apps/api/app/services/assistant_service.py`
- `apps/api/app/services/assistant_provider.py`
- `apps/api/app/api/assistant.py`
- `apps/api/tests/test_assistant.py`

Frontend financeiro:

- `apps/web/app/dashboard/page.tsx`
- `apps/web/app/transacoes/page.tsx`
- `apps/web/app/contas/page.tsx`
- `apps/web/app/categorias/page.tsx`
- `apps/web/app/cartoes/page.tsx`
- `apps/web/app/fin/page.tsx`
- `apps/web/components/dashboard-view.tsx`
- `apps/web/components/transaction-manager.tsx`
- `apps/web/components/account-manager.tsx`
- `apps/web/components/category-manager.tsx`
- `apps/web/components/card-manager.tsx`
- `apps/web/components/fin-conversation.tsx`
- `apps/web/lib/financial-types.ts`
- `apps/web/app/api/financial/**/route.ts`
- `apps/web/app/api/assistant/**/route.ts`
- `apps/web/tests/smoke.mjs`

Frontend SaaS/admin futuro:

- `apps/web/app/configuracoes/page.tsx`
- `apps/web/components/navigation-drawer.tsx`
- Criar futuras páginas em `apps/web/app/admin`, `apps/web/app/planos` e `apps/web/app/assinatura`.

---

## Daily Implementation Sequence

### Dia 1: Fechar MVP De Transações

**Objetivo:** deixar a tela de transações com filtros, busca e transferências.

**Files:**
- Modify: `apps/api/app/api/financial.py`
- Modify: `apps/api/app/services/financial_service.py`
- Modify: `apps/api/app/schemas/financial.py`
- Modify: `apps/api/tests/test_financial.py`
- Modify: `apps/web/components/transaction-manager.tsx`
- Modify: `apps/web/lib/financial-types.ts`
- Create or modify: `apps/web/app/api/financial/transfers/route.ts`
- Modify: `apps/web/tests/smoke.mjs`

**Tasks:**

- [ ] Confirmar que `GET /financial/transactions` aceita `type`, `account_id`, `category_id`, `start_date`, `end_date`.
- [ ] Adicionar busca textual por descrição no backend com parâmetro `q`.
- [ ] Testar busca textual, combinação de filtros e isolamento por usuário.
- [ ] Criar BFF de transferências em `apps/web/app/api/financial/transfers/route.ts`.
- [ ] Adicionar modo `transfer` na tela de transações.
- [ ] Adicionar filtros visuais por tipo, conta, categoria, período e texto.
- [ ] Garantir que transferências aparecem como saída/entrada sem entrar em receita/despesa.
- [ ] Rodar `pytest apps/api/tests/test_financial.py -q`.
- [ ] Rodar `node apps/web/tests/smoke.mjs`.
- [ ] Commit: `feat: complete transaction filters and transfers`.

**Done When:**

- Usuário registra receita, despesa e transferência pela UI.
- Usuário filtra transações por texto, tipo, conta, categoria e período.
- Testes backend e smoke frontend passam.

---

### Dia 2: Tela De Recorrências E Parcelas

**Objetivo:** expor na UI o que já existe no backend para recorrências e parcelas.

**Files:**
- Modify: `apps/web/lib/financial-types.ts`
- Create: `apps/web/app/recorrencias/page.tsx`
- Create: `apps/web/components/recurring-manager.tsx`
- Create: `apps/web/components/installment-manager.tsx`
- Create: `apps/web/app/api/financial/recurring-rules/route.ts`
- Create: `apps/web/app/api/financial/recurring-rules/[ruleId]/confirm/route.ts`
- Create: `apps/web/app/api/financial/installment-plans/route.ts`
- Create: `apps/web/app/api/financial/installments/[installmentId]/confirm/route.ts`
- Modify: `apps/web/components/navigation-drawer.tsx`
- Modify: `apps/web/tests/smoke.mjs`

**Tasks:**

- [ ] Mapear tipos `RecurringRule`, `InstallmentPlan` e `Installment`.
- [ ] Criar proxies BFF autenticados para recorrências e parcelas.
- [ ] Criar página `Recorrências` no app shell.
- [ ] Implementar formulário de recorrência mensal.
- [ ] Implementar confirmação de recorrência prevista.
- [ ] Implementar formulário de parcelamento.
- [ ] Implementar confirmação de parcela pendente.
- [ ] Exibir estados vazios, loading, erro e sucesso.
- [ ] Adicionar navegação para `Recorrências`.
- [ ] Rodar `node apps/web/tests/smoke.mjs`.
- [ ] Commit: `feat: add recurring and installment UI`.

**Done When:**

- Usuário cria recorrência mensal pela UI.
- Usuário confirma uma recorrência e uma parcela pela UI.
- A confirmação cria lançamento financeiro real.

---

### Dia 3: Relatórios Básicos

**Objetivo:** adicionar visão analítica simples por categoria, conta e período.

**Files:**
- Modify: `apps/api/app/schemas/financial.py`
- Modify: `apps/api/app/services/financial_service.py`
- Modify: `apps/api/app/api/financial.py`
- Modify: `apps/api/tests/test_financial.py`
- Create: `apps/web/app/relatorios/page.tsx`
- Create: `apps/web/components/report-view.tsx`
- Create: `apps/web/app/api/financial/reports/route.ts`
- Modify: `apps/web/components/navigation-drawer.tsx`
- Modify: `apps/web/tests/smoke.mjs`

**Tasks:**

- [ ] Criar contrato `FinancialReportResponse` com totais por categoria, conta e tipo.
- [ ] Implementar `GET /financial/reports`.
- [ ] Testar que transferências e pagamento de fatura não duplicam receitas/despesas.
- [ ] Criar BFF `/api/financial/reports`.
- [ ] Criar tela `Relatórios` com período selecionável.
- [ ] Exibir ranking de despesas por categoria.
- [ ] Exibir receitas por categoria.
- [ ] Exibir movimentação por conta.
- [ ] Rodar `pytest apps/api/tests/test_financial.py -q`.
- [ ] Rodar `node apps/web/tests/smoke.mjs`.
- [ ] Commit: `feat: add basic financial reports`.

**Done When:**

- Usuário entende onde gastou, de onde veio receita e quais contas concentraram movimentações.

---

### Dia 4: Orçamentos Por Categoria

**Objetivo:** permitir definir limite mensal por categoria e comparar gasto real contra orçamento.

**Files:**
- Create: `apps/api/app/models/budget.py`
- Create: `apps/api/alembic/versions/<revision>_create_budgets.py`
- Modify: `apps/api/app/models/__init__.py`
- Modify: `apps/api/app/schemas/financial.py`
- Modify: `apps/api/app/services/financial_service.py`
- Modify: `apps/api/app/api/financial.py`
- Modify: `apps/api/tests/test_financial.py`
- Create: `apps/web/app/orcamentos/page.tsx`
- Create: `apps/web/components/budget-manager.tsx`
- Create: `apps/web/app/api/financial/budgets/route.ts`
- Create: `apps/web/app/api/financial/budgets/[budgetId]/route.ts`
- Modify: `apps/web/components/navigation-drawer.tsx`

**Tasks:**

- [ ] Criar modelo `Budget` com `user_id`, `category_id`, `month`, `amount`, `created_at`, `updated_at`.
- [ ] Criar migration com índice único por `user_id`, `category_id`, `month`.
- [ ] Criar schemas `BudgetCreate`, `BudgetUpdate`, `BudgetResponse`.
- [ ] Implementar CRUD de orçamento.
- [ ] Implementar cálculo `spent_amount`, `remaining_amount`, `usage_percent`.
- [ ] Testar criação, atualização, exclusão e escopo por usuário.
- [ ] Criar tela de orçamentos.
- [ ] Exibir barra de uso por categoria.
- [ ] Destacar orçamento estourado.
- [ ] Commit: `feat: add category budgets`.

**Done When:**

- Usuário define orçamento mensal por categoria e vê consumo real do mês.

---

### Dia 5: Alertas De Limite

**Objetivo:** alertar quando orçamento, cartão ou saldo passar de limites configurados.

**Files:**
- Create: `apps/api/app/models/financial_alert.py`
- Create: `apps/api/alembic/versions/<revision>_create_financial_alerts.py`
- Modify: `apps/api/app/schemas/financial.py`
- Modify: `apps/api/app/services/financial_service.py`
- Modify: `apps/api/app/api/financial.py`
- Modify: `apps/api/tests/test_financial.py`
- Create: `apps/web/components/financial-alerts-panel.tsx`
- Modify: `apps/web/components/dashboard-view.tsx`
- Modify: `apps/web/components/budget-manager.tsx`

**Tasks:**

- [ ] Criar modelo `FinancialAlert` com tipo, severidade, entidade relacionada, mensagem e status.
- [ ] Gerar alertas de orçamento quando uso for maior ou igual a 80% e 100%.
- [ ] Gerar alerta de cartão quando uso de limite for maior ou igual a 80%.
- [ ] Gerar alerta de saldo baixo quando saldo total ficar negativo.
- [ ] Adicionar endpoint `GET /financial/alerts`.
- [ ] Adicionar endpoint para marcar alerta como lido.
- [ ] Testar geração e deduplicação de alertas.
- [ ] Exibir alertas no dashboard.
- [ ] Commit: `feat: add financial limit alerts`.

**Done When:**

- Usuário recebe alertas dentro do app antes ou depois de estourar limites relevantes.

---

### Dia 6: Metas Financeiras

**Objetivo:** criar metas de economia ou quitação com progresso financeiro.

**Files:**
- Create: `apps/api/app/models/financial_goal.py`
- Create: `apps/api/alembic/versions/<revision>_create_financial_goals.py`
- Modify: `apps/api/app/schemas/financial.py`
- Modify: `apps/api/app/services/financial_service.py`
- Modify: `apps/api/app/api/financial.py`
- Modify: `apps/api/tests/test_financial.py`
- Create: `apps/web/app/metas/page.tsx`
- Create: `apps/web/components/goal-manager.tsx`
- Create: `apps/web/app/api/financial/goals/route.ts`
- Create: `apps/web/app/api/financial/goals/[goalId]/route.ts`
- Modify: `apps/web/components/navigation-drawer.tsx`

**Tasks:**

- [ ] Criar modelo `FinancialGoal` com nome, tipo, valor alvo, valor atual, data alvo e status.
- [ ] Criar CRUD de metas.
- [ ] Implementar ação de aporte manual.
- [ ] Testar progresso, conclusão e escopo por usuário.
- [ ] Criar tela `Metas`.
- [ ] Exibir progresso, prazo e próximo valor sugerido simples.
- [ ] Commit: `feat: add financial goals`.

**Done When:**

- Usuário cria uma meta, registra progresso e vê percentual concluído.

---

### Dia 7: Projeção De Saldo E Comparativo Mensal

**Objetivo:** prever saldo futuro com base em saldo atual, recorrências, parcelas e faturas abertas.

**Files:**
- Modify: `apps/api/app/schemas/financial.py`
- Modify: `apps/api/app/services/financial_service.py`
- Modify: `apps/api/app/api/financial.py`
- Modify: `apps/api/tests/test_financial.py`
- Modify: `apps/web/components/dashboard-view.tsx`
- Create: `apps/web/components/balance-projection-panel.tsx`

**Tasks:**

- [ ] Criar contrato `BalanceProjectionResponse`.
- [ ] Implementar `GET /financial/projection?months=6`.
- [ ] Considerar recorrências futuras ativas.
- [ ] Considerar parcelas pendentes.
- [ ] Considerar faturas abertas.
- [ ] Excluir transferências do cálculo de resultado.
- [ ] Testar projeção em cenário com receita, despesa, fatura, parcela e recorrência.
- [ ] Exibir gráfico/tabela de saldo projetado.
- [ ] Exibir comparativo mês atual versus mês anterior no dashboard.
- [ ] Commit: `feat: add balance projection and monthly comparison`.

**Done When:**

- Usuário vê tendência de saldo futuro e comparação mensal simples.

---

### Dia 8: Importação CSV

**Objetivo:** importar extratos CSV como propostas revisáveis antes de alterar o financeiro.

**Files:**
- Create: `apps/api/app/services/import_service.py`
- Modify: `apps/api/app/schemas/assistant.py`
- Modify: `apps/api/app/api/assistant.py`
- Modify: `apps/api/tests/test_assistant.py`
- Create: `apps/web/app/importacoes/page.tsx`
- Create: `apps/web/components/csv-importer.tsx`
- Create: `apps/web/app/api/assistant/import-csv/route.ts`
- Modify: `apps/web/components/navigation-drawer.tsx`

**Tasks:**

- [ ] Criar parser CSV com colunas aceitas: `date`, `description`, `amount`, `type`.
- [ ] Rejeitar arquivos sem cabeçalho válido.
- [ ] Criar propostas `ActionProposal` para cada linha válida.
- [ ] Não executar nenhuma linha sem confirmação.
- [ ] Testar CSV válido, inválido, duplicado e isolamento por usuário.
- [ ] Criar tela de upload.
- [ ] Mostrar resumo de linhas válidas e rejeitadas.
- [ ] Direcionar propostas para a central de revisão.
- [ ] Commit: `feat: add csv import proposals`.

**Done When:**

- Usuário importa CSV e revisa lançamentos antes de aplicar.

---

### Dia 9: Notificações Dentro Do App

**Objetivo:** consolidar alertas, propostas e vencimentos em uma central de notificações interna.

**Files:**
- Create: `apps/api/app/models/app_notification.py`
- Create: `apps/api/alembic/versions/<revision>_create_app_notifications.py`
- Modify: `apps/api/app/api/financial.py`
- Modify: `apps/api/app/api/assistant.py`
- Modify: `apps/api/tests/test_financial.py`
- Modify: `apps/api/tests/test_assistant.py`
- Create: `apps/web/components/notification-center.tsx`
- Modify: `apps/web/components/app-shell.tsx`
- Modify: `apps/web/components/navigation-drawer.tsx`

**Tasks:**

- [ ] Criar modelo `AppNotification`.
- [ ] Criar notificações para proposta pendente, alerta financeiro e vencimento de fatura.
- [ ] Criar endpoint `GET /notifications`.
- [ ] Criar endpoint para marcar como lida.
- [ ] Testar deduplicação e escopo por usuário.
- [ ] Criar central no app shell.
- [ ] Exibir contador de pendências.
- [ ] Commit: `feat: add in-app notification center`.

**Done When:**

- Usuário tem um único lugar para revisar propostas, alertas e vencimentos.

---

### Dia 10: Fin Inteligente V1

**Objetivo:** melhorar o Fin para categorizar melhor e responder com base em relatórios, orçamentos e metas.

**Files:**
- Modify: `apps/api/app/services/assistant_service.py`
- Modify: `apps/api/app/services/assistant_provider.py`
- Modify: `apps/api/app/schemas/assistant.py`
- Modify: `apps/api/tests/test_assistant.py`
- Modify: `apps/web/components/fin-conversation.tsx`

**Tasks:**

- [ ] Criar função de sugestão de categoria baseada em palavras-chave e histórico do usuário.
- [ ] Adicionar contexto de orçamento, metas e relatórios nas respostas somente leitura.
- [ ] Adicionar respostas para perguntas sobre orçamento, meta, maior gasto e fatura próxima.
- [ ] Garantir que respostas não executam escrita diretamente.
- [ ] Testar categorização por histórico.
- [ ] Testar perguntas somente leitura.
- [ ] Exibir confiança/sugestão de categoria na proposta.
- [ ] Commit: `feat: improve Fin categorization and answers`.

**Done When:**

- Fin sugere categoria com melhor precisão e responde perguntas financeiras mais úteis.

---

### Dia 11: Resumo Mensal Inteligente

**Objetivo:** gerar leitura mensal com principais receitas, despesas, variações e alertas.

**Files:**
- Create: `apps/api/app/services/monthly_insight_service.py`
- Modify: `apps/api/app/schemas/financial.py`
- Modify: `apps/api/app/api/financial.py`
- Modify: `apps/api/tests/test_financial.py`
- Create: `apps/web/app/resumo-mensal/page.tsx`
- Create: `apps/web/components/monthly-insight-view.tsx`
- Create: `apps/web/app/api/financial/monthly-insight/route.ts`

**Tasks:**

- [ ] Criar contrato `MonthlyInsightResponse`.
- [ ] Calcular receita, despesa, resultado, top categorias e variação contra mês anterior.
- [ ] Gerar texto determinístico inicial sem depender de IA externa.
- [ ] Testar mês sem dados, mês com dados e comparação mensal.
- [ ] Criar tela de resumo mensal.
- [ ] Adicionar CTA no dashboard.
- [ ] Commit: `feat: add monthly financial insights`.

**Done When:**

- Usuário recebe um resumo mensal claro e verificável.

---

### Dia 12: Detecção De Gastos Incomuns E Hábitos

**Objetivo:** identificar padrões simples e gastos fora do normal.

**Files:**
- Create: `apps/api/app/services/habit_analysis_service.py`
- Modify: `apps/api/app/schemas/financial.py`
- Modify: `apps/api/app/api/financial.py`
- Modify: `apps/api/tests/test_financial.py`
- Modify: `apps/web/components/monthly-insight-view.tsx`
- Modify: `apps/web/components/dashboard-view.tsx`

**Tasks:**

- [ ] Detectar gasto incomum por categoria acima de 150% da média dos últimos 3 meses.
- [ ] Detectar aumento mensal de despesa total acima de 25%.
- [ ] Detectar categoria recorrente com tendência de alta por 3 meses.
- [ ] Testar cálculos com fixtures controladas.
- [ ] Exibir insights em resumo mensal e dashboard.
- [ ] Commit: `feat: add unusual spending and habit analysis`.

**Done When:**

- Usuário enxerga gastos incomuns e hábitos financeiros relevantes.

---

### Dia 13: Integrações Externas - Preparação

**Objetivo:** criar infraestrutura segura para futuras integrações WhatsApp, Telegram e Google Sheets.

**Files:**
- Create: `apps/api/app/models/integration_connection.py`
- Create: `apps/api/alembic/versions/<revision>_create_integration_connections.py`
- Create: `apps/api/app/services/integration_service.py`
- Modify: `apps/api/app/api/account_security.py`
- Modify: `apps/api/tests/test_account_security.py`
- Create: `apps/web/app/integracoes/page.tsx`
- Create: `apps/web/components/integration-manager.tsx`
- Modify: `apps/web/components/navigation-drawer.tsx`

**Tasks:**

- [ ] Criar modelo para conexão externa com provedor, status, escopos e metadados sanitizados.
- [ ] Não armazenar tokens reais em claro.
- [ ] Criar endpoints para listar, conectar em modo manual/sandbox e desconectar.
- [ ] Testar que metadados sensíveis não aparecem nas respostas.
- [ ] Criar tela `Integrações`.
- [ ] Mostrar cards para WhatsApp, Telegram, Google Sheets e CSV.
- [ ] Marcar WhatsApp, Telegram e Sheets como indisponíveis até credenciais reais serem configuradas.
- [ ] Commit: `feat: add integration connection foundation`.

**Done When:**

- Produto tem base segura e tela para conectar integrações sem ativar provedores incompletos.

---

### Dia 14: WhatsApp E Telegram MVP

**Objetivo:** receber mensagens externas em webhook e criar propostas financeiras pendentes.

**Files:**
- Create: `apps/api/app/api/webhooks.py`
- Create: `apps/api/app/services/message_ingestion_service.py`
- Modify: `apps/api/app/main.py`
- Modify: `apps/api/tests/test_assistant.py`
- Modify: `apps/api/tests/test_config.py`
- Modify: `docs/DEPLOYMENT.md`

**Tasks:**

- [ ] Criar endpoint assinado para webhook de mensagem.
- [ ] Validar assinatura ou segredo do provedor.
- [ ] Normalizar payload em `provider`, `external_user_id`, `message`, `received_at`.
- [ ] Vincular remetente a usuário conectado.
- [ ] Reutilizar parser do Fin para criar proposta.
- [ ] Registrar auditoria sanitizada.
- [ ] Testar assinatura inválida, usuário não vinculado, mensagem válida e idempotência.
- [ ] Documentar variáveis de ambiente.
- [ ] Commit: `feat: add messaging webhook ingestion`.

**Done When:**

- Mensagem externa válida vira proposta pendente sem alterar saldo automaticamente.

---

### Dia 15: Google Sheets MVP

**Objetivo:** exportar dados financeiros para uma planilha conectada.

**Files:**
- Create: `apps/api/app/services/google_sheets_service.py`
- Modify: `apps/api/app/services/integration_service.py`
- Modify: `apps/api/app/api/financial.py`
- Modify: `apps/api/tests/test_financial.py`
- Modify: `apps/web/components/integration-manager.tsx`
- Modify: `docs/DEPLOYMENT.md`

**Tasks:**

- [ ] Criar interface de exportação com período e escopo.
- [ ] Exportar transações normalizadas.
- [ ] Exportar resumo mensal.
- [ ] Criar endpoint `POST /financial/exports/google-sheets`.
- [ ] Testar geração de payload sem chamar API externa em teste unitário.
- [ ] Adicionar ação na tela de integrações.
- [ ] Commit: `feat: add google sheets export foundation`.

**Done When:**

- Usuário conectado consegue iniciar exportação para Sheets quando credenciais estiverem configuradas.

---

### Dia 16: SaaS Foundation

**Objetivo:** preparar o produto para planos, roles e administração sem ainda cobrar pagamentos.

**Files:**
- Create: `apps/api/app/models/subscription_plan.py`
- Create: `apps/api/app/models/user_subscription.py`
- Create: `apps/api/alembic/versions/<revision>_create_subscription_foundation.py`
- Modify: `apps/api/app/models/user.py`
- Modify: `apps/api/app/schemas/auth.py`
- Modify: `apps/api/app/api/auth.py`
- Modify: `apps/api/tests/test_auth.py`
- Create: `apps/web/app/planos/page.tsx`
- Create: `apps/web/components/plan-selector.tsx`

**Tasks:**

- [ ] Criar planos `free`, `pro` e `business`.
- [ ] Criar assinatura atual do usuário com status `active`, `trialing`, `past_due` ou `cancelled`.
- [ ] Criar campo de role do usuário com `user` e `admin`.
- [ ] Expor plano atual no endpoint de perfil.
- [ ] Testar plano default no cadastro.
- [ ] Criar tela de planos sem checkout real.
- [ ] Commit: `feat: add SaaS plan foundation`.

**Done When:**

- Cada usuário possui plano e role, e a UI mostra opções de plano.

---

### Dia 17: Billing E Pagamentos

**Objetivo:** integrar checkout e webhooks de pagamento.

**Files:**
- Create: `apps/api/app/services/billing_service.py`
- Create: `apps/api/app/api/billing.py`
- Modify: `apps/api/app/main.py`
- Modify: `apps/api/tests/test_auth.py`
- Modify: `apps/api/tests/test_config.py`
- Create: `apps/web/app/assinatura/page.tsx`
- Create: `apps/web/app/api/billing/checkout/route.ts`
- Create: `apps/web/components/subscription-manager.tsx`
- Modify: `docs/DEPLOYMENT.md`

**Tasks:**

- [ ] Definir provedor de pagamento antes da implementação.
- [ ] Criar checkout autenticado para upgrade.
- [ ] Criar webhook assinado para atualização de assinatura.
- [ ] Testar assinatura inválida, evento duplicado e atualização de status.
- [ ] Criar tela de assinatura atual.
- [ ] Commit: `feat: add subscription billing`.

**Done When:**

- Usuário consegue iniciar checkout e webhook atualiza a assinatura.

---

### Dia 18: Painel Administrativo

**Objetivo:** permitir gestão operacional segura de usuários, planos e auditoria.

**Files:**
- Create: `apps/api/app/api/admin.py`
- Create: `apps/api/app/services/admin_service.py`
- Modify: `apps/api/app/main.py`
- Modify: `apps/api/tests/test_account_security.py`
- Create: `apps/web/app/admin/page.tsx`
- Create: `apps/web/components/admin-dashboard.tsx`
- Modify: `apps/web/components/navigation-drawer.tsx`

**Tasks:**

- [ ] Criar dependência backend que exige role `admin`.
- [ ] Criar listagem paginada de usuários.
- [ ] Criar visão de assinatura por usuário.
- [ ] Criar visão de eventos de auditoria sanitizados.
- [ ] Testar bloqueio para usuário comum.
- [ ] Criar tela admin visível apenas para admin.
- [ ] Commit: `feat: add admin dashboard`.

**Done When:**

- Admin gerencia usuários e auditoria sem expor dados sensíveis.

---

### Dia 19: Integrações Financeiras Autorizadas

**Objetivo:** preparar Open Finance/agregadores de contas com consentimento explícito.

**Files:**
- Create: `apps/api/app/models/financial_integration_account.py`
- Create: `apps/api/app/services/financial_integration_service.py`
- Create: `apps/api/app/api/financial_integrations.py`
- Modify: `apps/api/app/main.py`
- Modify: `apps/api/tests/test_financial.py`
- Modify: `apps/web/app/integracoes/page.tsx`
- Modify: `apps/web/components/integration-manager.tsx`

**Tasks:**

- [ ] Criar modelo de conta externa autorizada.
- [ ] Criar fluxo de consentimento em modo mock.
- [ ] Criar importação mock de saldo e transações como propostas.
- [ ] Garantir que nenhuma transação externa muda saldo sem confirmação.
- [ ] Testar revogação de consentimento.
- [ ] Commit: `feat: add authorized financial integration foundation`.

**Done When:**

- O produto está pronto para conectar um provedor real sem redesenhar o domínio.

---

### Dia 20: Hardening, QA E Release Candidate

**Objetivo:** estabilizar o conjunto implementado e preparar release.

**Files:**
- Modify: `README.md`
- Modify: `docs/DEPLOYMENT.md`
- Modify: `docs/LAUNCH_CHECKLIST.md`
- Modify: `docs/SECURITY_AND_LGPD.md`
- Modify: `apps/api/tests/*.py`
- Modify: `apps/web/tests/smoke.mjs`

**Tasks:**

- [ ] Rodar suíte completa da API.
- [ ] Rodar smoke completo da web.
- [ ] Validar migrations em banco limpo.
- [ ] Validar build do frontend.
- [ ] Validar fluxo manual: cadastro, login, conta, categoria, receita, despesa, transferência, cartão, fatura, recorrência, orçamento, meta, Fin.
- [ ] Revisar logs/Sentry para dados sensíveis.
- [ ] Atualizar README com comandos reais.
- [ ] Atualizar checklist de lançamento.
- [ ] Commit: `chore: prepare roadmap release candidate`.

**Done When:**

- Existe um release candidate com MVP financeiro, planejamento financeiro, IA inicial, automações base e SaaS foundation validados.

---

## Suggested Calendar

Ritmo conservador:

- Semana 1: Dias 1 a 5. Fechar MVP financeiro e planejamento inicial.
- Semana 2: Dias 6 a 10. Metas, projeções, CSV, notificações e Fin V1.
- Semana 3: Dias 11 a 15. Resumo inteligente, hábitos e integrações externas.
- Semana 4: Dias 16 a 20. SaaS, admin, integrações financeiras e release candidate.

Ritmo acelerado:

- Agrupar Dias 1 e 2.
- Agrupar Dias 4 e 5.
- Agrupar Dias 11 e 12.
- Executar Dias 16 a 18 em paralelo com revisão forte entre branches.

---

## Execution Rule

Antes de iniciar cada dia:

- [ ] Criar ou atualizar branch `codex/<nome-da-entrega>`.
- [ ] Ler os arquivos listados no bloco do dia.
- [ ] Rodar testes relevantes antes de alterar código.
- [ ] Implementar backend antes da UI quando houver novo domínio.
- [ ] Rodar testes relevantes depois da implementação.
- [ ] Atualizar docs quando houver nova variável, rota ou fluxo operacional.
- [ ] Fazer commit pequeno com mensagem clara.

Depois de cada dia:

- [ ] Registrar o que foi concluído.
- [ ] Registrar o que ficou bloqueado.
- [ ] Atualizar este plano marcando checkboxes concluídos.
- [ ] Definir o próximo bloco de trabalho.

---

## Self-Review

- Spec coverage: todos os itens pendentes do roadmap original foram mapeados para ao menos um dia de implementação.
- Placeholder scan: não há itens deixados como "implementar depois"; quando há dependência externa, o plano cria foundation/mock seguro antes da integração real.
- Type consistency: nomes de entidades seguem padrão do projeto: `FinancialAccount`, `Category`, `Transaction`, `ActionProposal`, `AuditEvent`, `RecurringRule`, `InstallmentPlan`, `BillingStatement`.
