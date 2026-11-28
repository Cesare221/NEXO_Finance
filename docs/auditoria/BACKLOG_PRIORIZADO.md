# Backlog priorizado — Nexo Finance

Encerramento documental: **27/10/2026**. Coleta e referências datadas de 26/10/2026.

Avaliação em **26/10/2026**, revisão `a8afd2d9611a86977357c713d06fcbc4f91c2ecf` com alterações locais preservadas. Nenhuma tarefa abaixo foi implementada. Evidências de código são relativas à raiz e linhas do snapshot auditado; não são números de linha de uma versão futura.

## Regras de leitura

- **P0:** integridade financeira essencial ou tratamento imediato de exposição crítica de dependências. **P1:** segurança relevante/fluxo essencial. **P2:** melhoria importante planejável. **P3:** evolução condicionada a demanda.
- Prioridade de negócio não é CVSS. Um pacote vulnerável não prova exploração; risco potencial não deve ser relatado como incidente. Gravidades técnicas constam em AUDITORIA_GERAL.md.
- Tipos separam **Correção**, **Melhoria** e **Nova funcionalidade**. Recursos ainda sem interface são novos na jornada, mesmo com serviço existente.
- Esforço em dias de uma pessoa experiente, cerca de 5 horas produtivas/dia, incluindo revisão e teste focal; estimativas ±50%, sem fila, aprovações externas ou contratação. Faixas se sobrepõem; não somar como cronograma fechado.
- Dependências de testes são progressivas: as regressões acompanham cada reparo; AUD-012 amplia a cobertura depois. Não há espera para escrever testes de um P0.
- Custos de operação atuais e de CI não estimáveis sem tráfego, faturas e metas. Ausência de novo fornecedor não significa custo zero.

**Total: 33 tarefas — P0: 2, P1: 12, P2: 17, P3: 2.**

| ID | Prioridade | Tipo | Título | Esforço |
|---|---|---|---|---|
| AUD-001 | P0 | Correção | Impedir exclusão isolada de movimentos vinculados | 3–5 dias |
| AUD-002 | P0 | Correção | Tratar versões com alertas críticos e revalidar exposição | 2–4 dias |
| AUD-003 | P1 | Correção | Reconciliar compras posteriores ao pagamento da fatura | 2–3 dias |
| AUD-004 | P1 | Correção | Proteger reinscrição e mudanças sensíveis do segundo fator | 2–3 dias |
| AUD-005 | P1 | Correção | Revogar também o acesso da sessão encerrada | 2–4 dias |
| AUD-006 | P1 | Correção | Tornar confirmação do Fin uma única transação atômica | 3–5 dias |
| AUD-007 | P1 | Correção | Garantir idempotência de ocorrências e pagamentos | 4–6 dias |
| AUD-008 | P1 | Correção | Distribuir centavos sem parcelas negativas | 1–2 dias |
| AUD-009 | P1 | Correção | Unificar período dos indicadores e do gráfico | 1–2 dias |
| AUD-010 | P1 | Correção | Remover dados sensíveis de todos os formatos de evento | 2–3 dias |
| AUD-011 | P1 | Melhoria | Fazer auditorias de dependências bloquearem regressões | 1–2 dias |
| AUD-012 | P1 | Melhoria | Cobrir contratos comportamentais e concorrência real | 4–7 dias |
| AUD-013 | P1 | Melhoria | Colocar acesso e resumo financeiro na primeira tela | 2–3 dias |
| AUD-014 | P1 | Correção | Registrar a versão efetivamente aceita da política | 0,5–1 dia |
| AUD-015 | P2 | Correção | Aplicar o prazo de 30 dias no expurgo | 0,5–1 dia |
| AUD-016 | P2 | Melhoria | Paginar históricos e agregar saldos no banco | 3–5 dias |
| AUD-017 | P2 | Nova funcionalidade | Editar lançamentos e usar filtros existentes | 3–5 dias |
| AUD-018 | P2 | Nova funcionalidade | Concluir interface de transferências, parcelas e recorrências | 6–10 dias |
| AUD-019 | P2 | Melhoria | Transformar onboarding em passos acionáveis | 1–2 dias |
| AUD-020 | P2 | Correção | Separar erro de carregamento de ausência de dados | 1–2 dias |
| AUD-021 | P2 | Correção | Dar semântica e controle de foco ao painel Fin | 1–2 dias |
| AUD-022 | P2 | Correção | Garantir área legível do gráfico no celular | 1–2 dias |
| AUD-023 | P2 | Correção | Alinhar mensagens ao estado real | 0,5–1 dia |
| AUD-024 | P2 | Melhoria | Conciliar checklist, fornecedores e operação de direitos | 2–4 dias |
| AUD-025 | P2 | Correção | Evitar corrida na rotação de refresh | 2–3 dias |
| AUD-026 | P2 | Melhoria | Verificar identidade de cliente, limites e CSP | 2–4 dias |
| AUD-027 | P2 | Melhoria | Comprovar release, restauração e sinais operacionais | 3–5 dias |
| AUD-028 | P2 | Melhoria | Reduzir CSS conflitante e protótipos sem uso | 3–5 dias |
| AUD-029 | P2 | Nova funcionalidade | Validar e entregar orçamento mensal simples | 5–8 dias |
| AUD-030 | P2 | Nova funcionalidade | Importar CSV com revisão e deduplicação | 5–8 dias |
| AUD-033 | P2 | Correção | Investigar e estabilizar fallback offline | 1–3 dias |
| AUD-031 | P3 | Nova funcionalidade | Validar metas vinculadas ao planejamento | 3–5 dias após validação |
| AUD-032 | P3 | Melhoria | Estudar viabilidade de Open Finance | 2–4 dias de estudo |

## P0

### AUD-001 — Impedir exclusão isolada de movimentos vinculados

- **Tipo / categoria:** Correção
- **Área:** Integridade financeira
- **Estado da evidência:** Confirmado por execução
- **Problema ou oportunidade:** Excluir a saída de uma transferência de R$ 25 elevou o saldo consolidado de R$ 100 para R$ 125. Excluir compra deixou a fatura em R$ 100 com zero compras ativas.
- **Evidência:** apps/api/app/services/financial_service.py:547; apps/web/components/transaction-manager.tsx:193; evidencias/reproductions.json (transfer_leg_deletion, purchase_deletion).
- **Solução sugerida:** Bloquear inicialmente exclusão genérica de movimentos vinculados. Definir estorno/cancelamento do agregado com atualização atômica de contrapartidas e fatura; auditar registros existentes por leitura antes de qualquer reparação autorizada.
- **Benefício e impacto:** Usuário: saldos confiáveis. Negócio: evitar perda de confiança no núcleo do produto.
- **Prioridade:** P0
- **Complexidade:** Alta
- **Esforço:** 3–5 dias
- **Risco técnico:** Reparar histórico sem regra explícita pode piorar dados; não apagar evidências.
- **Dependências:** Nenhuma
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Excluir lançamento comum funciona; excluir perna vinculada retorna conflito ou estorna o conjunto; saldo consolidado não muda por transferência interna; totais de compras e faturas reconciliam; testes cobrem pagamentos e parcelas vinculados.

### AUD-002 — Tratar versões com alertas críticos e revalidar exposição

- **Tipo / categoria:** Correção
- **Área:** Dependências
- **Estado da evidência:** Versões confirmadas; exploração não demonstrada
- **Problema ou oportunidade:** npm audit reportou 6 pacotes vulneráveis (2 críticos, 4 altos); pip-audit reportou 23 entradas em 4 pacotes, com aliases/duplicações. Condições de exploração variam.
- **Evidência:** apps/web/package-lock.json; apps/web/package.json; apps/api/uv.lock; apps/api/requirements.lock; evidencias/npm-audit.json; evidencias/pip-audit.json.
- **Solução sugerida:** Triar advisories e transitivas, atualizar faixas compatíveis e locks de desenvolvimento/container; remover ou atualizar override vulnerável de sharp. Reconsultar advisories na implementação; validar Next, Sentry e imagens. Não usar atualização automática com force.
- **Benefício e impacto:** Usuário: menor exposição. Negócio: restabelecer base segura de lançamento.
- **Prioridade:** P0
- **Complexidade:** Média
- **Esforço:** 2–4 dias
- **Risco técnico:** Mudanças transitivas e renderização; severidade do scanner não comprova exploit da implantação.
- **Dependências:** Nenhuma
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Locks e instalações concordam; nenhum crítico/alto aplicável sem exceção justificada com prazo; build, autenticação e imagens passam; avisos não aplicáveis têm pré-condições documentadas.

## P1

### AUD-003 — Reconciliar compras posteriores ao pagamento da fatura

- **Tipo / categoria:** Correção
- **Área:** Cartões
- **Estado da evidência:** Confirmado por execução
- **Problema ou oportunidade:** Após pagar R$ 100 e adicionar R$ 25 ao mesmo ciclo, total=125, pago=100, status=paid e limite usado/pendência=0.
- **Evidência:** apps/api/app/services/financial_service.py:820,853,889; evidencias/reproductions.json (purchase_after_paid).
- **Solução sugerida:** Definir regra de ciclo e saldo residual; impedir compra em ciclo liquidado ou reabrir coerentemente, preservando pagamento já registrado.
- **Benefício e impacto:** Usuário: pendência real visível. Negócio: menor suporte por limites e faturas incorretos.
- **Prioridade:** P1
- **Complexidade:** Média
- **Esforço:** 2–3 dias
- **Risco técnico:** Datas de fechamento e compras retroativas exigem regras explícitas.
- **Dependências:** AUD-001
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Cenário 100+25 exibe residual25 ou rejeita a compra com explicação; pagar residual debita só25; fechamento e virada do ano têm testes.

### AUD-004 — Proteger reinscrição e mudanças sensíveis do segundo fator

- **Tipo / categoria:** Correção
- **Área:** MFA
- **Estado da evidência:** Confirmado por execução
- **Problema ou oportunidade:** Sessão válida e senha permitem chamar enroll sobre MFA ativo, zerar activated_at e entrar depois sem desafio. Não é bypass sem credenciais.
- **Evidência:** apps/api/app/services/mfa_service.py:52,227; apps/api/app/api/account_security.py:174,187,217; evidencias/reproductions.json (mfa_reenrollment).
- **Solução sugerida:** Exigir fator atual ou recuperação validada para substituição; manter fator ativo até concluir troca; limitar tentativas de confirmação/gestão e invalidar desafios obsoletos.
- **Benefício e impacto:** Usuário: proteção MFA permanece efetiva. Negócio: promessa de segurança coerente.
- **Prioridade:** P1
- **Complexidade:** Média
- **Esforço:** 2–3 dias
- **Risco técnico:** Perda de acesso se recuperação não for desenhada junto.
- **Dependências:** Nenhuma
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Reenroll só com senha não desativa MFA; fator antigo continua até troca atômica; limites retornam429; recuperação legítima funciona; logs não contêm segredo/código.

### AUD-005 — Revogar também o acesso da sessão encerrada

- **Tipo / categoria:** Correção
- **Área:** Sessões
- **Estado da evidência:** Confirmado por execução
- **Problema ou oportunidade:** Depois de logout, refresh retorna 401, mas access token continua aceito (200). Janela limitada pelo TTL padrão de 15 min.
- **Evidência:** apps/api/app/services/auth_service.py:205,334; apps/api/app/api/deps.py:11; evidencias/reproductions.json (revoked_session).
- **Solução sugerida:** Vincular access token a sessão/família e validar revogação, ou estratégia equivalente com escopo por sessão; preservar encerramento global por versão.
- **Benefício e impacto:** Usuário: sair/remover dispositivo tem efeito esperado. Negócio: reduz janela de abuso de token.
- **Prioridade:** P1
- **Complexidade:** Média
- **Esforço:** 2–4 dias
- **Risco técnico:** Validação adicional pode aumentar leituras; cache deve respeitar revogação.
- **Dependências:** Nenhuma
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Token de sessão revogada falha imediatamente; outra sessão permanece válida; expiração e logout global têm testes; política de TTL documentada.

### AUD-006 — Tornar confirmação do Fin uma única transação atômica

- **Tipo / categoria:** Correção
- **Área:** Assistente
- **Estado da evidência:** Confirmado por injeção local de falha
- **Problema ou oportunidade:** Falha na gravação de ActionExecution deixou um lançamento persistido, proposta confirmed e zero registros de execução.
- **Evidência:** apps/api/app/services/assistant_service.py:167,185; apps/api/app/services/financial_service.py:481; evidencias/reproductions.json (proposal_atomicity).
- **Solução sugerida:** Controlar commit na unidade de trabalho externa; persistir efeito, estado, execução e auditoria juntos; proteger confirmação concorrente por proposta.
- **Benefício e impacto:** Usuário: confirmar uma vez produz um efeito rastreável. Negócio: sustenta diferencial de revisão humana.
- **Prioridade:** P1
- **Complexidade:** Alta
- **Esforço:** 3–5 dias
- **Risco técnico:** Refatorar fronteira de commit afeta chamadas diretas dos serviços.
- **Dependências:** AUD-001
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Falha em qualquer etapa reverte todas; retry retorna mesma execução; duas confirmações concorrentes geram um lançamento e um evento consistente.

### AUD-007 — Garantir idempotência de ocorrências e pagamentos

- **Tipo / categoria:** Correção
- **Área:** Integridade financeira
- **Estado da evidência:** Duplicação sequencial confirmada; concorrência é risco inspecionado
- **Problema ou oportunidade:** Confirmar a mesma recorrência/data duas vezes cria 2 lançamentos e avança próxima ocorrência dois meses. Pagamentos/ciclos também fazem leitura seguida de escrita sem proteção suficiente observada.
- **Evidência:** apps/api/app/services/financial_service.py:820,889,1012,1093; apps/api/app/models/billing_statement.py; evidencias/reproductions.json (recurring_retry).
- **Solução sugerida:** Identificar ocorrência por regra+data e execução por chave única; aplicar constraints e locks/transações adequados ao PostgreSQL, inclusive ciclo de fatura e pagamento.
- **Benefício e impacto:** Usuário: reenvio não duplica gastos. Negócio: tolerância a rede instável e escala.
- **Prioridade:** P1
- **Complexidade:** Alta
- **Esforço:** 4–6 dias
- **Risco técnico:** Migração futura deve reconciliar duplicados antes de criar unicidade.
- **Dependências:** AUD-001, AUD-003, AUD-006
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Repetição e chamadas paralelas retornam mesma ocorrência; pagamento único; compras paralelas não perdem total; suíte PostgreSQL comprova conflitos e rollback.

### AUD-008 — Distribuir centavos sem parcelas negativas

- **Tipo / categoria:** Correção
- **Área:** Precisão monetária
- **Estado da evidência:** Confirmado por execução de serviço
- **Problema ou oportunidade:** R$0,04 dividido em 6 produz cinco parcelas de 0,01 e uma de-0,01. Schema permite esse total e quantidade.
- **Evidência:** apps/api/app/services/financial_service.py:950; apps/api/app/schemas/financial.py:239; evidencias/reproductions.json (installment_rounding).
- **Solução sugerida:** Distribuir quociente e resto em centavos; definir rejeição de quantidade maior que centavos se parcelas zero forem proibidas; validar escala monetária na entrada.
- **Benefício e impacto:** Usuário: valores financeiros válidos. Negócio: elimina classe de inconsistência com baixo esforço.
- **Prioridade:** P1
- **Complexidade:** Baixa
- **Esforço:** 1–2 dias
- **Risco técnico:** Definir regra de arredondamento e compatibilidade de dados já gravados.
- **Dependências:** Nenhuma
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Soma exata igual ao total; nenhuma parcela negativa; casos0,04/6,0,01/2,100/3 e valores com mais de 2 casas têm resultado especificado.

### AUD-009 — Unificar período dos indicadores e do gráfico

- **Tipo / categoria:** Correção
- **Área:** Dashboard
- **Estado da evidência:** Confirmado por execução
- **Problema ou oportunidade:** Intervalo27/09–26/10 apresentou receita 50 no indicador e 150 no gráfico porque a série inclui início de setembro.
- **Evidência:** apps/api/app/services/financial_service.py:128,194; evidencias/additional-probes.json (dashboard_period).
- **Solução sugerida:** Aplicar o mesmo filtro temporal aos agregados e séries; se houver comparação com meses completos, rotular separadamente.
- **Benefício e impacto:** Usuário: interpreta o gráfico sem contradição. Negócio: confiabilidade imediata.
- **Prioridade:** P1
- **Complexidade:** Baixa
- **Esforço:** 1–2 dias
- **Risco técnico:** Limites inclusivos e fusos devem ser explícitos.
- **Dependências:** Nenhuma
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Soma das séries coincide com os indicadores do mesmo período; testes com mês parcial, ano e ausência de dados.

### AUD-010 — Remover dados sensíveis de todos os formatos de evento

- **Tipo / categoria:** Correção
- **Área:** Privacidade/observabilidade
- **Estado da evidência:** Falha do sanitizador confirmada; envio real não executado
- **Problema ou oportunidade:** URL com token e breadcrumbs em array mantêm valores sintéticos; texto de exceção Python também pode reter conteúdo.
- **Evidência:** apps/web/lib/sentry-scrub.ts:47,70; apps/api/app/core/observability.py:39; evidencias/privacy-probes.json; evidencias/additional-probes.json.
- **Solução sugerida:** Usar allowlist de campos, retirar querystrings sensíveis e mensagens livres; suportar formatos reais do SDK e revisar beforeSend em todas as inicializações.
- **Benefício e impacto:** Usuário: menor exposição de finanças e acesso. Negócio: observabilidade compatível com minimização.
- **Prioridade:** P1
- **Complexidade:** Média
- **Esforço:** 2–3 dias
- **Risco técnico:** Scrub excessivo pode remover diagnóstico; preservar tipo, rota e request_id.
- **Dependências:** AUD-002
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Fixtures com token/e-mail/valor nunca saem do scrub; breadcrumbs array e objeto cobertos; transporte mock comprova evento final; nenhum provedor real necessário.

### AUD-011 — Fazer auditorias de dependências bloquearem regressões

- **Tipo / categoria:** Melhoria
- **Área:** CI/CD
- **Estado da evidência:** Confirmado por inspeção
- **Problema ou oportunidade:** CI usa continue-on-error nas duas auditorias; scanner de container só dispara por Dockerfile. Deploy tem gates próprios, portanto não se afirma ausência total de bloqueio.
- **Evidência:** .github/workflows/ci.yml:68,92; .github/workflows/container-security.yml:6; .github/workflows/deploy.yml:54,62.
- **Solução sugerida:** Bloquear riscos aplicáveis segundo política; incluir locks e rotina periódica nos scans; permitir exceções limitadas, com responsável e expiração.
- **Benefício e impacto:** Usuário: menos regressões vulneráveis. Negócio: PR não sinaliza verde falso.
- **Prioridade:** P1
- **Complexidade:** Baixa
- **Esforço:** 1–2 dias
- **Risco técnico:** Dependência sem patch requer mitigação/exceção, não desativação silenciosa.
- **Dependências:** AUD-002
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Fixture/branch de validação com vulnerabilidade faz job falhar; mudança de lock dispara scan; exceção expirada bloqueia; deploy mantém gates.

### AUD-012 — Cobrir contratos comportamentais e concorrência real

- **Tipo / categoria:** Melhoria
- **Área:** Testes
- **Estado da evidência:** Lacuna confirmada por inspeção e reproduções
- **Problema ou oportunidade:** 274 testes passam mesmo com regressões financeiras reproduzidas; smoke frontend lê arquivos/strings. SQLite em memória não prova concorrência ou constraints PostgreSQL.
- **Evidência:** apps/web/tests/smoke.mjs; apps/api/tests/conftest.py; evidencias/api-tests.log; evidencias/reproductions.json.
- **Solução sugerida:** Adicionar regressões dos achados, E2E de jornadas críticas e suíte isolada PostgreSQL provisionada para teste; não duplicar asserções estáticos de implementação.
- **Benefício e impacto:** Usuário: fluxos essenciais protegidos. Negócio: releases confiáveis sem reescrita.
- **Prioridade:** P1
- **Complexidade:** Alta
- **Esforço:** 4–7 dias
- **Risco técnico:** Fixtures devem impedir qualquer destino real; orçamento de CI é desconhecido.
- **Dependências:** AUD-001 a AUD-010 (testes de regressão acompanham cada correção)
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Na fase 1, exercitar jornadas web existentes de cadastro/verificação/login, criação, fatura e proposta, e contratos API de transferência; adicionar E2E web de edição junto de AUD-017 e de transferências/parcelas/recorrências junto de AUD-018. Incluir testes negativos entre 2 usuários, falha/concorrência/expiração; relatório distingue skipped e passed.

### AUD-013 — Colocar acesso e resumo financeiro na primeira tela

- **Tipo / categoria:** Melhoria
- **Área:** UX mobile
- **Estado da evidência:** Confirmado visualmente
- **Problema ou oportunidade:** Hero e cartões promocionais empurram formulário; no dashboard390 px a primeira métrica começa aproximadamente em 992 px de altura.
- **Evidência:** apps/web/app/globals.css; apps/web/components/dashboard-view.tsx; evidencias/02-login-mobile.jpg; evidencias/06-dashboard-mobile.jpg.
- **Solução sugerida:** Compactar hero mobile, reduzir blocos vazios de revisão e priorizar saldo, pendência e ação principal; manter marca, cores e mascote.
- **Benefício e impacto:** Usuário: menos rolagem para tarefas recorrentes. Negócio: menor atrito na ativação.
- **Prioridade:** P1
- **Complexidade:** Média
- **Esforço:** 2–3 dias
- **Risco técnico:** Não esconder alertas de segurança nem reduzir áreas de toque.
- **Dependências:** Nenhuma
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Em 390x844, primeiro campo de acesso e primeira métrica relevante ficam visíveis no viewport inicial, sem rolagem, respeitadas mensagens de segurança; revisão em 768 e 1440 sem regressão; zoom 200% e teclado preservados.

### AUD-014 — Registrar a versão efetivamente aceita da política

- **Tipo / categoria:** Correção
- **Área:** Privacidade
- **Estado da evidência:** Confirmado por inspeção
- **Problema ou oportunidade:** Cadastro grava 2026-07-21 enquanto página de privacidade apresenta 2026-08-07.
- **Evidência:** apps/api/app/services/auth_service.py:63; apps/web/app/privacidade/page.tsx:9.
- **Solução sugerida:** Centralizar versão publicada e registrar aceite correspondente; manter histórico de conteúdo; não reescrever retroativamente consentimentos antigos.
- **Benefício e impacto:** Usuário: transparência do aceite. Negócio: evidência de tratamento mais confiável.
- **Prioridade:** P1
- **Complexidade:** Baixa
- **Esforço:** 0,5–1 dia
- **Risco técnico:** Mudança da base legal/necessidade de novo aceite requer responsável jurídico.
- **Dependências:** Nenhuma
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Novo cadastro registra versão exibida; teste detecta divergência; aceites antigos permanecem rastreáveis.

## P2

### AUD-015 — Aplicar o prazo de 30 dias no expurgo

- **Tipo / categoria:** Correção
- **Área:** Retenção
- **Estado da evidência:** Confirmado por execução
- **Problema ou oportunidade:** Variável thirty_days_ago recebe início do dia atual; tokens expirados há 1,29 e 31 dias foram todos apagados no banco sintético.
- **Evidência:** apps/api/app/maintenance.py:25; docs/DATA_RETENTION.md; evidencias/additional-probes.json (retention).
- **Solução sugerida:** Calcular cutoff real e alinhar política; oferecer dry-run contabilizado e testes de fronteira temporal.
- **Benefício e impacto:** Usuário: tratamento previsível. Negócio: preserva evidências pelo prazo declarado.
- **Prioridade:** P2
- **Complexidade:** Baixa
- **Esforço:** 0,5–1 dia
- **Risco técnico:** Evitar estender retenção além da finalidade aprovada.
- **Dependências:** Validação da política de retenção de AUD-024, antecipada à fase 1
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Expirados há 1/29 dias permanecem;31 dias removidos; fronteira 30 dias e fuso testados; dry-run não altera dados.

### AUD-016 — Paginar históricos e agregar saldos no banco

- **Tipo / categoria:** Melhoria
- **Área:** Desempenho/dados
- **Estado da evidência:** Risco de escala inspecionado; sem benchmark de produção
- **Problema ou oportunidade:** Listagens usam all e dashboard recalcula saldos por conta a partir de histórico; cartões também geram consultas repetidas.
- **Evidência:** apps/api/app/services/financial_service.py:128,515,561,780; apps/api/app/services/auth_service.py:259.
- **Solução sugerida:** Paginação estável, agregações SQL por usuário/período e índices compostos escolhidos por EXPLAIN; exportação em lotes quando volume justificar.
- **Benefício e impacto:** Usuário: histórico permanece utilizável ao crescer. Negócio: controla custo de banco.
- **Prioridade:** P2
- **Complexidade:** Média
- **Esforço:** 3–5 dias
- **Risco técnico:** Paginação muda contrato futuro; total do dashboard não pode depender da página.
- **Dependências:** AUD-001, AUD-009
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Fixture com 100mil registros: paginação sem repetição/omissão; consultas do dashboard não crescem linearmente com contas; plano e p95 local registrados com hardware e sem alegação de capacidade produtiva.

### AUD-017 — Editar lançamentos e usar filtros existentes

- **Tipo / categoria:** Nova funcionalidade
- **Área:** Transações
- **Estado da evidência:** Lacuna de jornada confirmada por inspeção
- **Problema ou oportunidade:** Tela cria/exclui; não foi localizado endpoint de edição. Backend lista com filtros, mas UI não os expõe.
- **Evidência:** apps/web/components/transaction-manager.tsx:94,155,193; apps/api/app/api/financial.py:181,202,221.
- **Solução sugerida:** Editar lançamentos comuns com auditoria e recálculo; buscar por período/conta/categoria/tipo; encaminhar vinculados ao fluxo específico.
- **Benefício e impacto:** Usuário: corrige erro sem recriar registro. Negócio: reduz suporte e aproxima uso diário dos concorrentes.
- **Prioridade:** P2
- **Complexidade:** Média
- **Esforço:** 3–5 dias
- **Risco técnico:** Edição vinculada não pode quebrar invariantes.
- **Dependências:** AUD-001, AUD-016
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Editar valor/data/categoria atualiza saldo e gráfico; usuárioB não editaA; filtros persistem na navegação; vazio filtrado distinto de erro; histórico da alteração disponível.

### AUD-018 — Concluir interface de transferências, parcelas e recorrências

- **Tipo / categoria:** Nova funcionalidade
- **Área:** Jornadas financeiras
- **Estado da evidência:** Backend parcial em relação ao produto
- **Problema ou oportunidade:** Serviços e endpoints existem; rotas intermediárias/telas equivalentes não foram localizadas.
- **Evidência:** apps/api/app/api/financial.py:230,333,371; apps/api/app/services/financial_service.py:584,950,1093; árvore apps/web/app/api/financial.
- **Solução sugerida:** Entregar primeiro transferência entre contas; depois calendário de parcelas e confirmação de recorrência. Sem executor automático inicialmente.
- **Benefício e impacto:** Usuário: acessa capacidades já modeladas. Negócio: aproveita investimento existente sem ampliar domínio.
- **Prioridade:** P2
- **Complexidade:** Alta
- **Esforço:** 6–10 dias
- **Risco técnico:** Expor backend defeituoso antes dos reparos aumentaria dano.
- **Dependências:** AUD-001, AUD-007, AUD-008, AUD-012
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Transferência conserva total; parcelas mostram soma/data; retry de recorrência não duplica; todos os fluxos têm cancelamento, autorização, erro e testes E2E.

### AUD-019 — Transformar onboarding em passos acionáveis

- **Tipo / categoria:** Melhoria
- **Área:** Ativação
- **Estado da evidência:** Confirmado por inspeção e navegador
- **Problema ou oportunidade:** Cartões Primeira conta/Categorias base apenas informam; faltam ações diretas para completar início.
- **Evidência:** apps/web/app/onboarding/page.tsx; evidencias/14-onboarding-mobile.jpg.
- **Solução sugerida:** Adicionar CTAs e progresso derivado dos dados, opção de pular e demonstração removível claramente separada; trocar jargão por Primeiros passos.
- **Benefício e impacto:** Usuário: começa sem descobrir o menu sozinho. Negócio: melhora ativação sem nova infraestrutura.
- **Prioridade:** P2
- **Complexidade:** Baixa
- **Esforço:** 1–2 dias
- **Risco técnico:** Não forçar preenchimento desnecessário nem confundir demo e dados pessoais.
- **Dependências:** AUD-013
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Conta→categoria→primeiro lançamento concluídos por links visíveis; progresso reflete persistência; demo rotulada e removível sem afetar dados próprios.

### AUD-020 — Separar erro de carregamento de ausência de dados

- **Tipo / categoria:** Correção
- **Área:** Estados de interface
- **Estado da evidência:** Confirmado visualmente; falha de origem era do harness
- **Problema ou oportunidade:** Em falha de carga de cartões, tela mostrou erro, contadores zero e Nenhum cartão cadastrado ao mesmo tempo.
- **Evidência:** apps/web/components/card-manager.tsx:84; evidencias/09-cartoes-tablet.jpg; contraste com 12-cartoes-tablet-ok.jpg.
- **Solução sugerida:** Representar loading/error/success-empty/success-data separadamente; preservar último dado conhecido com aviso e retry.
- **Benefício e impacto:** Usuário: não interpreta indisponibilidade como perda de dados. Negócio: menos tickets de confiança.
- **Prioridade:** P2
- **Complexidade:** Baixa
- **Esforço:** 1–2 dias
- **Risco técnico:** Dado antigo precisa ser marcado como desatualizado.
- **Dependências:** Nenhuma
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Falha500/timeout não produz zero fictício; retry recupera lista; vazio só aparece após sucesso com array vazio; mensagem acessível.

### AUD-021 — Dar semântica e controle de foco ao painel Fin

- **Tipo / categoria:** Correção
- **Área:** Acessibilidade
- **Estado da evidência:** Confirmado por inspeção e teclado
- **Problema ou oportunidade:** Overlay usa aside; Escape no campo não fechou painel; não foi localizada contenção de foco equivalente à do menu.
- **Evidência:** apps/web/components/fin-chat-panel.tsx:1; evidencias/10-fin-proposta-tablet.jpg.
- **Solução sugerida:** Aplicar padrão de diálogo ao overlay, foco inicial/retorno, Escape e fundo inerte; preservar painel lateral não modal quando realmente persistente.
- **Benefício e impacto:** Usuário: conversa acessível por teclado/leitor. Negócio: reduz barreira de uso do diferencial.
- **Prioridade:** P2
- **Complexidade:** Média
- **Esforço:** 1–2 dias
- **Risco técnico:** Foco não deve saltar durante atualização da resposta.
- **Dependências:** Nenhuma
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Tab/ShiftTab ficam no diálogo modal; Escape fecha; foco retorna ao gatilho; nome acessível e leitura de feedback; teste manual com leitor de tela.

### AUD-022 — Garantir área legível do gráfico no celular

- **Tipo / categoria:** Correção
- **Área:** Gráficos/responsividade
- **Estado da evidência:** Sintoma visual confirmado; causa CSS a validar
- **Problema ou oportunidade:** Captura mobile mostra eixos/legenda comprimidos ou cortados no contêiner; componente exige altura mínima.
- **Evidência:** apps/web/components/ui/cash-flow-chart.tsx:57; apps/web/app/globals.css; evidencias/06-dashboard-mobile.jpg.
- **Solução sugerida:** Harmonizar altura do wrapper e ResponsiveContainer; reduzir marcas sem perder valores e fornecer resumo textual/tabela acessível.
- **Benefício e impacto:** Usuário: lê números sem inferir áreas ocultas. Negócio: qualidade percebida do dashboard.
- **Prioridade:** P2
- **Complexidade:** Baixa
- **Esforço:** 1–2 dias
- **Risco técnico:** Não alterar sem validar ambos os temas e séries extensas.
- **Dependências:** AUD-009, AUD-013
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Eixos/legenda/tooltip cabem em 390/768/1440; zoom 200% sem perda de informação; tabela/resumo corresponde ao gráfico.

### AUD-023 — Alinhar mensagens ao estado real

- **Tipo / categoria:** Correção
- **Área:** Textos/feedback
- **Estado da evidência:** Confirmado por inspeção e capturas
- **Problema ou oportunidade:** Proposta concluída ainda diz Confirme para salvar; configurações exibem escape Unicode literal; texto de offline pode sugerir disponibilidade financeira inexistente.
- **Evidência:** apps/web/components/proposal-card.tsx:86; apps/web/components/demo-dataset-control.tsx:239; evidencias/11-fin-confirmado-tablet.jpg; evidencias/13-configuracoes-tablet.jpg.
- **Solução sugerida:** Variar orientação por estado, corrigir string escapada e explicar que offline apenas orienta reconexão; traduzir jargão de configuração quando não ajuda decisão.
- **Benefício e impacto:** Usuário: entende se operação foi salva. Negócio: melhora confiança com custo pequeno.
- **Prioridade:** P2
- **Complexidade:** Baixa
- **Esforço:** 0,5–1 dia
- **Risco técnico:** Texto não deve ocultar falhas ou prometer notificação que não ocorreu.
- **Dependências:** AUD-006
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Concluída nunca pede nova confirmação; nenhum escape literal; tela instalada descreve limites offline; revisão de estados pendente/erro/cancelado.

### AUD-024 — Conciliar checklist, fornecedores e operação de direitos

- **Tipo / categoria:** Melhoria
- **Área:** Governança LGPD
- **Estado da evidência:** Inconsistência documental confirmada; legalidade não atestada
- **Problema ou oportunidade:** Tabela obrigatória aprovada convive com status de fornecedores pendentes; checker retornaok. Exclusão no banco não comprova descarte em fornecedores/backups.
- **Evidência:** docs/LGPD_READINESS.md:21,68; scripts/check_lgpd_readiness.py:66,93; apps/api/app/services/auth_service.py:310; docs/DATA_RETENTION.md.
- **Solução sugerida:** Unificar status e referências verificáveis, versionar política de retenção, definir trilha mínima sem PII para pedidos e procedimentos de fornecedores/backups com responsável.
- **Benefício e impacto:** Usuário: direitos compreensíveis e executáveis. Negócio: evita confiança indevida no checker.
- **Prioridade:** P2
- **Complexidade:** Média
- **Esforço:** 2–4 dias
- **Risco técnico:** Aprovação jurídica e contratual não pode ser substituída por validação de texto.
- **Dependências:** AUD-010, AUD-014
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Nenhum status contraditório; links de evidência resolvem; simulação sintética de exportação/exclusão gera comprovante sem segredo; prazos e exceções revisados pelo responsável competente.

### AUD-025 — Evitar corrida na rotação de refresh

- **Tipo / categoria:** Correção
- **Área:** BFF/sessões
- **Estado da evidência:** Risco potencial inspecionado; corrida não executada
- **Problema ou oportunidade:** Requisições paralelas podem renovar o mesmo refresh; backend trata reutilização como comprometimento da família.
- **Evidência:** apps/web/lib/auth-server.ts:125,158; apps/web/components/transaction-manager.tsx:100; apps/web/components/card-manager.tsx:84; apps/api/app/services/auth_service.py:133.
- **Solução sugerida:** Reproduzir com expiração e 2 abas; coordenar refresh de forma compatível com múltiplas instâncias e distinguir retry legítimo de replay sem abrir janela ilimitada.
- **Benefício e impacto:** Usuário: evita saída inesperada. Negócio: menos falhas intermitentes de autenticação.
- **Prioridade:** P2
- **Complexidade:** Média
- **Esforço:** 2–3 dias
- **Risco técnico:** Solução apenas em memória não cobre serverless; tolerância excessiva reduz proteção.
- **Dependências:** AUD-005
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Requisições paralelas após expiração concluem sem logout; replay externo revoga/rejeita conforme política; teste multinstância documentado.

### AUD-026 — Verificar identidade de cliente, limites e CSP

- **Tipo / categoria:** Melhoria
- **Área:** Perímetro/BFF
- **Estado da evidência:** Riscos potenciais dependentes de implantação
- **Problema ou oportunidade:** BFF não encaminha IP de forma explícita; limite por IP pode agrupar usuários. Fetch servidor sem timeout explícito; CSP de produção permite scripts inline.
- **Evidência:** apps/web/lib/auth-server.ts:51; apps/api/app/api/account_security.py:46; apps/web/next.config.ts:10; apps/api/app/main.py.
- **Solução sugerida:** Validar cadeia de proxies confiáveis, limitar por identidade+origem apropriada, impor timeout/tamanho também no ingresso e planejar nonce/hash para scripts.
- **Benefício e impacto:** Usuário: menos bloqueios coletivos e esperas. Negócio: defesa e capacidade previsíveis.
- **Prioridade:** P2
- **Complexidade:** Média
- **Esforço:** 2–4 dias
- **Risco técnico:** Confiar em forwarded-for arbitrário cria bypass; CSP estrita pode quebrar hidratação.
- **Dependências:** AUD-002
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Clientes distintos não compartilham quota indevidamente; header forjado não burla; timeout retorna erro controlado; CSP testada com Next; payload chunked respeita limite efetivo.

### AUD-027 — Comprovar release, restauração e sinais operacionais

- **Tipo / categoria:** Melhoria
- **Área:** Operação/recuperação
- **Estado da evidência:** Configuração inspecionada; produção não acessada
- **Problema ou oportunidade:** Deploy usa CLIs sem versão fixa e readiness apenasstatusready; runbooks de backup não foram exercitados nesta auditoria.
- **Evidência:** .github/workflows/deploy.yml:68,76,89,114; docs/BACKUP_AND_RESTORE.md; scripts/local_restore_drill.py; scripts/verify_restored_database.py.
- **Solução sugerida:** Fixar ferramentas, verificar revision no readiness/smoke e ambiente Python consistente; executar drill em infraestrutura descartável autorizada; registrar RPO/RTO medidos e alertas acionáveis.
- **Benefício e impacto:** Usuário: recuperação de falha verificável. Negócio: reduz deploy silenciosamente incompleto.
- **Prioridade:** P2
- **Complexidade:** Média
- **Esforço:** 3–5 dias
- **Risco técnico:** Backup pode conter dados reais; drill deve usar base sintética nesta primeira rodada.
- **Dependências:** AUD-002, AUD-011, AUD-024
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Release servido corresponde ao SHA solicitado; rollback exercitado; restore sintético passa integridade/contagens; RPO/RTO e responsável registrados; alertas testados sem PII.

### AUD-028 — Reduzir CSS conflitante e protótipos sem uso

- **Tipo / categoria:** Melhoria
- **Área:** Manutenção
- **Estado da evidência:** Oportunidade inspecionada
- **Problema ou oportunidade:** globals.css possui6166 linhas; financial_service1125; protótipos de dashboard/score sem consumidores localizados aumentam custo de compreensão.
- **Evidência:** apps/web/app/globals.css; apps/web/components/ui/financial-score-cards.tsx; apps/web/components/ui/financial-dashboard.tsx; apps/web/components/ui/efferd-dashboard-2.tsx; evidencias/inventory.json.
- **Solução sugerida:** Inventariar consumidores antes de remover; consolidar tokens/estilos por domínio e extrair serviços gradualmente após testes. Não reescrever a aplicação.
- **Benefício e impacto:** Usuário: menos regressões visuais. Negócio: manutenção mais barata.
- **Prioridade:** P2
- **Complexidade:** Média
- **Esforço:** 3–5 dias
- **Risco técnico:** Imports dinâmicos e referências de smoke podem ocultar consumidores.
- **Dependências:** AUD-012, AUD-013, AUD-022
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Cada remoção tem busca de referências; snapshots dos temas e 3 larguras preservam telas; domínio financeiro mantém testes; nenhum score fictício é introduzido no dashboard real.

### AUD-029 — Validar e entregar orçamento mensal simples

- **Tipo / categoria:** Nova funcionalidade
- **Área:** Planejamento
- **Estado da evidência:** Oportunidade; demanda quantitativa ainda não medida
- **Problema ou oportunidade:** README promete orçamentos; categorias e gastos existem, mas persistência de orçamento não foi localizada. Concorrentes nacionais documentam o recurso.
- **Evidência:** README.md:550; apps/api/app/models; ANALISE_CONCORRENTES.md (M1,E1).
- **Solução sugerida:** Pilotar limite mensal por categoria, realizado e disponível; definir tratamento de transferência/cartão antes do cálculo; alerta interno simples.
- **Benefício e impacto:** Usuário: transforma histórico em controle futuro. Negócio: amplia valor recorrente coerente com propósito.
- **Prioridade:** P2
- **Complexidade:** Alta
- **Esforço:** 5–8 dias
- **Risco técnico:** Contagem dupla de cartão e orçamento inadequado ao usuário devem ser prevenidos.
- **Dependências:** AUD-001, AUD-003, AUD-009, AUD-012
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Limites isolados por usuário/mês; realizado não duplica pagamento e compra; piloto comprova entendimento de disponível; teste de excedente e virada de mês; abandono do piloto reavalia escopo.

### AUD-030 — Importar CSV com revisão e deduplicação

- **Tipo / categoria:** Nova funcionalidade
- **Área:** Entrada/portabilidade
- **Estado da evidência:** Oportunidade contextualizada
- **Problema ou oportunidade:** Entrada manual limita migração de históricos; exportação JSON de privacidade existe, mas não equivale a importação/exportação operacional por período.
- **Evidência:** apps/api/app/services/auth_service.py:259; apps/web/components/transaction-manager.tsx; ANALISE_CONCORRENTES.md (M1,W1).
- **Solução sugerida:** Começar por CSV delimitado, prévia, mapeamento de colunas, locale pt-BR, rejeições por linha e chave de dedup; exportar CSV com proteção contra fórmula.
- **Benefício e impacto:** Usuário: reduz digitação e preserva controle. Negócio: facilita adoção sem custo bancário.
- **Prioridade:** P2
- **Complexidade:** Alta
- **Esforço:** 5–8 dias
- **Risco técnico:** Arquivos malformados, fórmulas e duplicatas; não suportar todo formato na primeira versão.
- **Dependências:** AUD-001, AUD-007, AUD-016, AUD-017
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Arquivo sintético com vírgula decimal/data brasileira importa corretamente; prévia não grava; reimportar não duplica; cancelamento é seguro; CSV exportado neutraliza fórmulas; limites de tamanho testados.

### AUD-033 — Investigar e estabilizar fallback offline

- **Tipo / categoria:** Correção
- **Área:** PWA/testes de UX
- **Estado da evidência:** Falha observada; causa ainda não isolada
- **Problema ou oportunidade:** Suíte existente: manifesto passa; jornada pública expira em /offline e teste offline encontra erro genérico em vez de Sem conexão.
- **Evidência:** apps/web/tests/ux-pwa.spec.mjs:62,100; apps/web/public/sw.js:34; apps/web/app/offline/page.tsx; evidencias/ux-pwa.log; evidencias/playwright.
- **Solução sugerida:** Reproduzir com contexto limpo, coletar erro de hidratação/rede e corrigir fallback; tornar espera do teste orientada ao estado, evitando atribuir timeout automaticamente ao produto.
- **Benefício e impacto:** Usuário: recebe orientação útil ao perder conexão. Negócio: promessa PWA verificável.
- **Prioridade:** P2
- **Complexidade:** Média
- **Esforço:** 1–3 dias
- **Risco técnico:** Service worker antigo e diferenças do ambiente podem afetar reprodução.
- **Dependências:** AUD-002
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Os 3 testes existentes passam em contexto limpo; navegação offline exibe reconexão sem erro genérico; nenhum cache de API financeira; versão anterior do SW atualiza corretamente.

## P3

### AUD-031 — Validar metas vinculadas ao planejamento

- **Tipo / categoria:** Nova funcionalidade
- **Área:** Objetivos
- **Estado da evidência:** Somente documentada no produto atual
- **Problema ou oportunidade:** README cita metas, sem implementação localizada. Valor depende de uso consistente do orçamento.
- **Evidência:** README.md:43,361; apps/api/app/models; ANALISE_CONCORRENTES.md (Y1).
- **Solução sugerida:** Pesquisar uso e prototipar objetivo com valor/data/progresso sem mover dinheiro; implementar apenas após sinal de demanda.
- **Benefício e impacto:** Usuário: acompanha intenção de poupança. Negócio: diferenciação possível, ainda não comprovada.
- **Prioridade:** P3
- **Complexidade:** Média
- **Esforço:** 3–5 dias após validação
- **Risco técnico:** Confundir meta com saldo disponível pode induzir erro.
- **Dependências:** AUD-029
- **Custo operacional:** Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.
- **Critérios de aceitação:** Piloto entende meta como planejamento; nenhuma mutação de saldo implícita; critérios de adoção definidos antes de construir; decisão go/no-go registrada.

### AUD-032 — Estudar viabilidade de Open Finance

- **Tipo / categoria:** Melhoria
- **Área:** Estratégia/integrações
- **Estado da evidência:** Hipótese estratégica
- **Problema ou oportunidade:** Concorrentes anunciam conexão; não há evidência de demanda/custo para justificar contratação no Nexo.
- **Evidência:** ANALISE_CONCORRENTES.md (O1,E1); integrações atuais em apps/api/app/services.
- **Solução sugerida:** Comparar provedores por bancos brasileiros, consentimento, atualização, tratamento de duplicatas, SLA, DPA e custo; manter alternativa CSV.
- **Benefício e impacto:** Usuário: potencial menor esforço manual. Negócio: evita contratação prematura.
- **Prioridade:** P3
- **Complexidade:** Média
- **Esforço:** 2–4 dias de estudo
- **Risco técnico:** Complexidade operacional/regulatória e dependência de fornecedor.
- **Dependências:** AUD-024, AUD-030
- **Custo operacional:** Integração e operação não estimáveis sem propostas de fornecedores, volume e SLA. Estudo não autoriza contratação.
- **Critérios de aceitação:** Documento com propostas comerciais reais e cobertura validada; estimativa por usuário ativo; decisão de implementar/adiar explicitamente aprovada; nenhum contrato ou integração ativado no estudo.
