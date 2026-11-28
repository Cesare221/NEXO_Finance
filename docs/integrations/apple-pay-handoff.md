# Nexo Finance integração Apple Pay passagem para conclusão

Data: 28/11/2026. Repositório: `C:\Users\Usuario\Desktop\PROJETOS\NEXO_finance`.
Branch atual: `codex/apple-pay-integration`.

A implementação está parcialmente concluída. A API, a migração e a interface foram criadas, mas há uma falha de teste conhecida e a validação final ainda não foi encerrada. O usuário interrompeu a execução para solicitar este relatório. Continue a partir dos arquivos existentes; não recrie a integração.

## 1. Regras para o próximo agente

- Preserve todas as alterações locais. O repositório já estava bastante modificado antes desta tarefa, inclusive `financial_service.py` e `transaction-manager.tsx`. Não use `git reset`, `git restore` ou limpeza indiscriminada para obter uma árvore limpa.
- Não houve commit, push, publicação ou deploy nesta tarefa. Não publique alterações remotas nem faça deploy de produção sem autorização.
- Não use dados, tokens ou cartões reais nos testes. Não imprima credenciais, nem as inclua em screenshots.
- Respeite as instruções AGENTS atuais sobre `distill`. O executável `distill` não foi encontrado nesta sessão; para saídas extensas, foi usada a alternativa local da skill `distill-cli`, com logs completos em `tmp/`, filtro explícito e código original do comando preservado.
- Não altere a stack nem introduza automação externa paga.
- A compra real por aproximação no iPhone continua pendente. Testes de API ou uma simulação local não encerram essa validação.

O pedido original completo está em `C:\Users\Usuario\.codex\attachments\8dee1531-3968-4215-9ecc-0e2a55b68606\Texto colado.txt`.
O plano criado nesta tarefa está em `docs/superpowers/plans/2026-11-28-apple-pay.md`; suas caixas ainda não foram atualizadas para refletir a execução parcial.

## 2. Arquitetura encontrada e utilizada

- Frontend: Next.js 15, React 19 e TypeScript; componentes e classes CSS existentes foram reutilizados.
- Backend: FastAPI, Pydantic, SQLAlchemy e Alembic; Python no ambiente `apps/api/.venv`.
- Dados: PostgreSQL no ambiente real; pytest também utiliza SQLite em memória. O PostgreSQL local estava disponível e foi utilizado em bases descartáveis de teste.
- Autenticação de usuários: access/refresh tokens e cookies HttpOnly no frontend; operações financeiras exigem usuário com e-mail verificado.
- Rate limiting existente: Redis em produção e memória em desenvolvimento.
- Infraestrutura já existente: configurações de Railway, frontend e Docker Compose. Não foram publicadas modificações de infraestrutura.
- O motor financeiro distingue despesas em conta de `card_purchase`. Compras no crédito entram em fatura sem reduzir o saldo da conta; o saldo é reduzido no pagamento da fatura.

O endpoint público no Next encaminha o bearer da integração, sem substituí-lo pela sessão do navegador. A administração usa a sessão existente, proteção de origem e autorização do usuário.

## 3. O que já foi implementado

### Persistência

Quatro modelos/tabelas foram adicionados:

- `apple_pay_integrations`: proprietário, ativação, hash SHA-256 do token, expiração, revogação, última utilização/sincronização e padrões de categoria/destino.
- `apple_pay_mappings`: referência externa para exatamente uma conta ou cartão, com restrição de unicidade por integração/referência.
- `apple_pay_category_rules`: regra de estabelecimento normalizado para categoria existente.
- `apple_pay_events`: UUID externo, payload validado, hash canônico, status, horários, referência financeira, indicação de revisão e erro sanitizado.

A restrição única `(integration_id, external_id)` protege eventos. O lançamento também tem uma referência única ao evento.

Foram acrescentados à transação `integration_event_id`, `merchant_original`, `occurred_at` e `currency`, todos opcionais para preservar registros anteriores. A origem de uma importação é `APPLE_PAY`; tipos financeiros existentes são mantidos.

### API e processamento

- Token aleatório de alta entropia; somente o hash fica no banco. O valor completo é retornado na geração e não é consultável depois.
- Rotação, revogação, desativação e expiração; autorização separada dos tokens de usuário.
- Validação de valor positivo com até duas casas, UUID, data com fuso, origem, referência e moeda.
- Apenas BRL nesta versão, porque o livro financeiro atual não possui conversão ou contabilização multimoeda. Outras moedas são rejeitadas.
- Nenhuma despesa com valor ausente. Estabelecimento ausente recebe identificação de ausência e revisão.
- Bloqueio de linha da integração no PostgreSQL, idempotência por UUID e rejeição do mesmo UUID com outro conteúdo.
- Compras iguais com UUIDs diferentes são preservadas. Semelhanças próximas são sinalizadas, não descartadas.
- Evento sem vínculo/categoria fica pendente; depois da configuração pode ser reprocessado com o mesmo UUID.
- Serviços financeiros existentes receberam a opção `commit=False`, mantendo o comportamento anterior por padrão. Evento e lançamento financeiro participam da mesma transação, com savepoint para registrar falha sem despesa parcial.
- Categorização por regra do usuário, histórico, regra determinística e categoria padrão para revisão.
- Edição de descrição, valor, data e categoria de importações, com ajuste de fatura aberta e opção de salvar regra por estabelecimento. Conta/cartão de um lançamento já importado não são trocados por esse editor.
- Teste de conectividade verifica credencial, vínculo e categoria sem criar despesa.
- Histórico com filtros, paginação, detalhes e reprocessamento.
- Exportação de privacidade foi estendida para incluir os dados da integração sem `token_hash`; essa ampliação revelou a falha de serialização descrita abaixo.

### Interface

- Seção Apple Pay em Configurações, com status, contadores, última sincronização/utilização e validade.
- Ativar/desativar, gerar/copiar/ocultar token, copiar endpoint, regenerar e revogar.
- Confirmação para regeneração de credencial existente, revogação e remoção de vínculo.
- Vínculos para conta de débito ou cartão de crédito, destino padrão opcional e categoria padrão.
- Histórico, filtros, paginação, reprocessamento e link para o lançamento.
- Guia do iPhone integrado à tela, com limitações e exemplos fictícios.
- Identificador Apple Pay, metadados, filtro por origem e edição nas transações.
- Demonstração não gera credenciais nem chama a integração real.

## 4. Bloqueio conhecido a corrigir primeiro

O último teste focado terminou com **31 aprovados e 1 falhando**:

`tests/test_apple_pay.py::test_privacy_export_includes_events_without_credential_hash`

Erro real:

```text
TypeError: Object of type date is not JSON serializable
when serializing dict item 'occurred_on'
```

Causa identificada: `_export_value`, em `apps/api/app/services/auth_service.py`, converte `datetime` e `Decimal`, mas não `datetime.date`. O novo histórico inclui `occurred_on`, e as transações existentes também possuem datas desse tipo. O endpoint verdadeiro é `GET /auth/me/export`.

Próxima ação: corrigir a conversão de datas no helper compartilhado, preservando a representação ISO e os comportamentos de `datetime`/`Decimal`. Acrescentar teste pequeno para `date`, `datetime` e `Decimal`, executar o teste de exportação e confirmar que o resultado contém eventos e não contém o hash da credencial. Não desabilite o teste.

O teste inicialmente usou uma URL incorreta; ela já foi corrigida no arquivo. A falha mais recente é a serialização acima, não uma rota ausente.

## 5. Pendências de implementação e revisão

### Prioridade alta

- [ ] Corrigir a exportação de datas e validar a exportação completa com dados importados.
- [ ] Concluir a documentação técnica solicitada em `docs/integrations/apple-pay.md`. Esse arquivo ainda não existe; este handoff não o substitui.
- [ ] Validar o fluxo HTTP real pelo proxy Next → FastAPI → PostgreSQL. Os testes de navegador existentes interceptam respostas da API; não provam esse encadeamento.
- [ ] Conferir a exigência HTTPS de ponta a ponta. `integration_auth` rejeita `request.url.scheme != https` em produção. Verificar `API_URL`, terminação TLS e configuração de proxies confiáveis do Uvicorn sem confiar em cabeçalhos arbitrários enviados pelo cliente.
- [ ] Revisar o resultado do pagamento de fatura concorrente com importações/edições. Foi adicionado bloqueio na ordem cartão → fatura em `pay_statement`, além do teste concorrente em PostgreSQL. O teste focado posterior passou nessa parte, mas falta a regressão global após essas últimas mudanças.

### Comportamentos que precisam de decisão ou refinamento antes de declarar tudo encerrado

- [ ] Revisar a resposta para compra atrasada pertencente a fatura paga/parcialmente paga. Atualmente a escrita é rejeitada, o evento fica `failed`, código `statement_closed`, HTTP 503 e orientação de revisão/ajuste manual. Isso evita dívida escondida, mas o status HTTP e o fluxo de resolução merecem acabamento: não é uma indisponibilidade transitória normal.
- [ ] Definir se será oferecida uma ação explícita de resolver/arquivar esse tipo de falha no histórico. Hoje reprocessar sem corrigir a condição financeira volta a falhar; não há edição de payload de evento pendente nem remanejamento de lançamento já importado para outra conta/cartão. Documentar o limite caso não se implemente uma ação segura.
- [ ] Conferir a atualização de dashboards já abertos em outra aba após importação externa. Os serviços passam a contabilizar os lançamentos; o frontend despacha o evento existente após edição/reprocessamento local. Não foi implementado um novo mecanismo de atualização remota entre abas/dispositivos. Não afirmar atualização instantânea sem testar o comportamento atual.
- [ ] Revisar testes de limites indisponíveis do Redis, vínculo arquivado, categoria removida, mudança de ciclo ao editar data, proteção de fatura parcialmente paga e erro de banco no commit externo. Parte desses casos está protegida em código, mas não há cobertura específica completa para todos.
- [ ] Rever limites de corpo de requisição. FastAPI e proxy Next rejeitam corpos acima de 16 KiB depois da leitura; ainda existe buffering antes da rejeição. Conferir limites do servidor/proxy para requisições sem Content-Length.
- [ ] Conferir corridas entre mudança rápida de filtros e respostas antigas do histórico; a tela não possui cancelamento de todas essas requisições.
- [ ] Conferir a exportação/exclusão de conta com tabelas novas no PostgreSQL, inclusive cascatas e ausência de credenciais em logs/telemetria.

### Qualidade e entrega

- [ ] Rodar novamente TypeScript e os testes de navegador após as últimas mudanças em `transaction-manager.tsx` e tipos financeiros.
- [ ] Rodar build de produção do frontend. Ainda não foi executado nesta tarefa.
- [ ] Rodar smoke e testes de demonstração existentes. O smoke passou antes das últimas alterações; a demonstração não foi revalidada integralmente.
- [ ] Rodar toda a suíte do backend após corrigir a falha conhecida.
- [ ] Revisar o diff final e separar mudanças desta tarefa de trabalho anterior. Não incluir arquivos anteriores em commits por acidente.
- [ ] Atualizar o plano, documentar os resultados reais e apresentar o relatório final com critérios ainda dependentes do iPhone.

## 6. Revisão independente e correções aplicadas

Um revisor independente leu a implementação. Os quatro problemas apontados foram tratados, mas a validação global após os últimos ajustes ainda está pendente:

1. Compra atrasada aumentava uma fatura já paga sem reabrir dívida: agora `create_card_purchase` rejeita fatura paga/parcialmente paga; importação registra `statement_closed`. `pay_statement` também recebeu bloqueios para serializar com compras.
2. Sentry poderia capturar o token em variáveis locais de exceções: `include_local_variables=False` e remoção defensiva de `exception.stacktrace.frames[].vars` foram adicionados. Há teste específico.
3. O IP do Next seria compartilhado por todos os iPhones: o bucket por IP agora conta somente credenciais inválidas; credenciais válidas têm limite independente por integração. Há teste com bucket de inválidos esgotado.
4. Categoria padrão ainda não revisada virava histórico confiável: eventos não revisados foram excluídos desse histórico; classificação explícita do usuário marca revisão realizada. Há teste específico.

O revisor não editou arquivos. Não houve revisão independente final das correções aplicadas depois da devolutiva.

## 7. Testes e evidências reais

| Verificação | Resultado observado | Limite |
| --- | --- | --- |
| Primeiro teste da API, antes das rotas | Falhou com 404, como esperado | Ciclo inicial de teste |
| Primeira suíte focada | 21 aprovados | Antes dos cenários adicionais |
| Suíte com migração e concorrência PostgreSQL | 27 aprovados | Sem skips nessa execução |
| Suíte completa do backend | 325 aprovados, 1 aviso | Antes de últimas mudanças em exportação, histórico e locks de pagamento |
| Última suíte focada | 31 aprovados, 1 falha | Falha de serialização da exportação |
| Testes de navegador Apple Pay | 2 aprovados | APIs interceptadas; antes das últimas mudanças em tipos e listagem de cartões |
| TypeScript `tsc --noEmit` | Código de saída 0 | Antes das últimas mudanças de frontend |
| Smoke do frontend | Aprovado | Execução anterior às últimas mudanças |
| Build de produção | Não executado | Pendente |
| Compra real Apple Pay | Não executada | Exige iPhone/cartão do usuário |

O aviso do backend é a depreciação do uso de `httpx` no TestClient do Starlette. Nenhum teste foi desativado para obter aprovação.

Os testes PostgreSQL criam bancos `identity_migration_<uuid>` com a fixture já existente e os removem ao final. Foram verificados upgrade/downgrade/reupgrade mantendo lançamento anterior, seis requisições simultâneas do mesmo UUID gerando uma despesa e UUIDs diferentes preservando compras iguais. O teste também passou a exercitar pagamento de fatura concorrente.

Logs locais completos, ignorados pelo Git, em `tmp/`:

- `apple-pay-full-backend.log`: 325 aprovados na execução global anterior.
- `apple-pay-final-focused.log`: estado mais recente, 31 aprovados e 1 falha.
- `apple-pay-ui-tests.log`: 2 testes de navegador aprovados na última execução.
- `apple-pay-types.log`, `web-baseline.log`, `apple-pay-web.log`.
- `apple-pay-postgres-tests.log`, `apple-pay-red.log`, `apple-pay-ui-red.log`, `apple-pay-export-red.log`.

O servidor Next de desenvolvimento iniciado nesta tarefa na porta 3012 foi interrompido durante a geração deste handoff. Não foi deixado um servidor FastAPI criado por esta tarefa. O serviço PostgreSQL local preexistente não foi encerrado.

## 8. Arquivos desta implementação

Novos arquivos:

```text
apps/api/alembic/versions/a701e4c9d210_add_apple_pay_integration.py
apps/api/app/api/apple_pay.py
apps/api/app/models/integration.py
apps/api/app/schemas/apple_pay.py
apps/api/app/services/apple_pay_service.py
apps/api/tests/test_apple_pay.py
apps/api/tests/test_apple_pay_postgresql.py
apps/web/app/api/integrations/apple-pay/[[...path]]/route.ts
apps/web/components/apple-pay-guide.tsx
apps/web/components/apple-pay-settings.tsx
apps/web/components/apple-pay.css
apps/web/tests/apple-pay.spec.mjs
docs/superpowers/plans/2026-11-28-apple-pay.md
docs/integrations/apple-pay-handoff.md
```

Arquivos modificados por esta tarefa, alguns também com mudanças anteriores do usuário:

```text
apps/api/app/api/financial.py
apps/api/app/core/observability.py
apps/api/app/main.py
apps/api/app/models/__init__.py
apps/api/app/models/transaction.py
apps/api/app/schemas/financial.py
apps/api/app/services/auth_service.py
apps/api/app/services/financial_service.py
apps/web/app/api/financial/transactions/route.ts
apps/web/app/configuracoes/page.tsx
apps/web/components/transaction-manager.tsx
apps/web/lib/financial-types.ts
```

`apps/web/test-results/` também foi gerado pelos testes desta tarefa. Não confundir com arquivos preexistentes de demonstração, auditoria, LGPD, infraestrutura ou dependências. Esta implementação não adicionou dependências.

## 9. Endpoints existentes no código

Backend, prefixo `/integrations/apple-pay`:

| Método e caminho | Autenticação | Função |
| --- | --- | --- |
| GET prefixo | Sessão de usuário verificado | Estado, contadores e vínculos |
| POST `/token` | Sessão | Gerar/rotacionar credencial; `expiresInDays` |
| DELETE `/token` | Sessão | Revogar e desativar |
| PUT `/settings` | Sessão | Ativação, categoria e referência padrão |
| PUT/DELETE `/mappings/{reference}` | Sessão | Vínculos financeiros |
| GET `/events` | Sessão | Histórico filtrado/paginado |
| POST `/events/{event_id}/retry` | Sessão | Reprocessar evento existente |
| PATCH `/transactions/{transaction_id}` | Sessão | Corrigir importação e opcionalmente salvar regra |
| POST `/transactions` | Bearer de integração | Receber evento real |
| POST `/test` | Bearer de integração | Testar sem movimento financeiro |

O frontend expõe essas operações via `/api/integrations/apple-pay` usando uma lista de rotas permitidas. A listagem financeira existente aceita `origin=APPLE_PAY`.

Respostas de ingestão: 201 criada, 200 duplicada, 202 pendente, 401 credencial inválida/desativada/revogada/expirada, 409 UUID reutilizado com dados diferentes, 422 payload inválido, 429 limite excedido e 503 processamento falhou.

## 10. Ambiente e comandos para retomada

Nenhuma variável nova foi adicionada. Continuam relevantes `DATABASE_URL`, `ENVIRONMENT`, `REDIS_URL`, configuração de autenticação/hosts e `API_URL` no frontend. Para produção, conferir `API_URL` com HTTPS e o tratamento de TLS/proxies mencionado acima.

Exemplos de comandos a partir das pastas indicadas; aplique o filtro de saída exigido pelo AGENTS:

```powershell
# Em apps/api
.\.venv\Scripts\python.exe -m pytest tests/test_apple_pay.py tests/test_apple_pay_postgresql.py -q --tb=short -rs
.\.venv\Scripts\python.exe -m pytest -q --tb=short -rs

# Em apps/web
npx tsc --noEmit
npm test
node tests/demo.mjs
npm run dev -- -p 3012
# Em outro terminal, com o servidor local pronto
npx playwright test tests/apple-pay.spec.mjs --workers=1 --reporter=line
```

O build deve ser feito sem disputar a mesma pasta `.next` com um servidor dev ativo. Não aplique `alembic upgrade head` contra uma base real só para validar a migration: os testes já oferecem banco descartável. A revisão nova é `a701e4c9d210`, filha de `e3b7a12c9d40`.

## 11. Limites verificados da Apple e instalação pendente

Fontes primárias consultadas:

- [Gatilho de transação](https://support.apple.com/en-ie/guide/shortcuts/apd65c67538a/ios): cartão selecionado e aproximação.
- [Automações e execução sem interação](https://support.apple.com/en-om/guide/shortcuts/apdfbdbd7123/10.0/ios/27): comportamento e permissões variam por versão.
- [Requisição HTTP com corpo JSON](https://support.apple.com/en-lamr/guide/shortcuts/apd58d46713f/ios): ação Get Contents of URL/Obter Conteúdo do URL.

A documentação consultada não forneceu um contrato garantido dos campos de entrada do gatilho: valor, moeda, estabelecimento, horário, identificador estável de cartão e ID de evento não foram confirmados no aparelho. Não transformar relatos de terceiros em garantia nem inventar nomes de propriedades.

O guia atual é deliberadamente condicional. Ele pede conferir a entrada real, usar a referência manual do cartão, preservar UUID/corpo em reenvios e não enviar valores presumidos. Ainda falta homologar e escrever o passo a passo exato da versão do iOS usada pelo usuário, com os nomes efetivamente encontrados. A geração do UUID é um requisito do fluxo, mas o nome exato de uma ação nativa para isso não foi verificado neste iPhone.

Não foram criados um arquivo `.shortcut` assinável, link de instalação ou fila local. A fila foi avaliada como dependente de armazenamento de dados financeiros e validação de execução em segundo plano; não existe promessa de recuperação offline automática. A configuração da automação é manual. Não há captura de Pix, cartões físicos, notificações bancárias ou Apple Watch.

## 12. Checklist final de aceite

- [ ] Exportação e demais testes aprovados no estado final.
- [ ] TypeScript, smoke, demonstração, navegador e build aprovados no estado final.
- [ ] HTTP real de teste e importação funcionando pelo endpoint público, com banco isolado.
- [ ] Revisão de segurança final e conferência de alterações anteriores preservadas.
- [ ] Documentação técnica `docs/integrations/apple-pay.md` concluída.
- [ ] Endpoint HTTPS real identificado, sem deploy não autorizado.
- [ ] Token configurado de forma privada e vínculo correto testado sem despesa.
- [ ] Propriedades de entrada, moeda e UUID/reenvio validados no iPhone.
- [ ] Compra real por aproximação importada uma vez, com valor, conta/cartão, categoria, fatura/saldo e dashboard conferidos.
- [ ] Mesmo UUID reenviado sem duplicar; compra legítima igual com outro UUID preservada.
- [ ] Revogação impede novos envios; ausência de internet não interfere no pagamento.
- [ ] Relatório de conclusão distingue aprovação técnica de homologação real no iPhone.
