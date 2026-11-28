# Auditoria geral — Nexo Finance

Encerramento documental: **27/10/2026**. Coleta e referências datadas de 26/10/2026.

**Data:** 26/10/2026 (America/Sao_Paulo). **Revisão:** `a8afd2d9611a86977357c713d06fcbc4f91c2ecf`, acrescida das alterações locais preexistentes. **Público:** pessoas físicas no Brasil. **Escopo:** análise, pesquisa, testes locais seguros e planejamento; nenhuma correção de código, instalação, migração ou operação de produção.

## 1. Parecer executivo

O Nexo tem uma base funcional relevante, identidade visual própria e arquitetura adequada ao estágio atual. Contas, categorias, lançamentos, cartões, faturas, dashboard e Fin têm implementação real. Há boas decisões de segurança: senhas com Argon2, refresh armazenado por fingerprint, MFA com segredo cifrado, confirmação humana de propostas, autorização por usuário e consentimento para IA externa.

**A prontidão para ampliar operação com dados reais ainda é insuficiente.** Foram reproduzidas inconsistências de saldo/fatura, reinscrição de MFA que remove proteção, acesso residual após revogação e persistência parcial na confirmação do Fin. Dependências instaladas também têm alertas críticos. Isso não comprova incidente ou exploração em produção; demonstra trabalho necessário antes de uma liberação mais ampla.

Os 274 testes seguros selecionados da API passaram, assim como TypeScript e build. O smoke frontend é majoritariamente estático. A suíte UX/PWA teve 1 sucesso e 2 falhas. A interface é moderna e coerente, mas a hierarquia mobile posterga ações e métricas, e alguns estados confundem erro com ausência de dados.

**Backlog:** 33 tarefas — **P0:2, P1:12, P2:17, P3:2**. Os dois P0 são integridade de exclusão financeira e tratamento de versões com alertas críticos. Gravidade técnica e prioridade de implementação são dimensões separadas.

## 2. Escopo, método e preservação

O [baseline](evidencias/baseline.json) registra HEAD, estado Git e SHA-256 de 548 arquivos versionados ou não ignorados preexistentes. Havia mudanças locais em workflows, README, manifests/locks, privacidade, testes, scripts e documentos operacionais, incluindo arquivos novos. Elas fazem parte do estado auditado, não são resultado desta auditoria. A conferência final é registrada em `evidencias/preservacao-final.json`.

Foram inventariados frontend, backend, modelos,12 migrações, testes, scripts, infraestrutura e documentação. As buscas de implementação priorizaram caminho de entrada, autorização, serviço e persistência, não nomes de arquivos. [Inventário detalhado](evidencias/inventory.json) contém rotas, áreas e maiores fontes. Trata-se de revisão ampla baseada em risco; não é prova formal de cada linha nem pentest integral.

### Legenda

- **Confirmado:** comportamento reproduzido ou fato diretamente verificável no código, explicitando qual dos dois.
- **Risco potencial:** caminho plausível inspecionado, sem reprodução completa nas condições reais.
- **Oportunidade:** ausência de jornada ou melhoria de produto, não vulnerabilidade.
- **Implementação:** completa no escopo observado, parcial, demonstrativa, somente documentada ou não localizada. “Completa” não significa livre de defeitos.
- **Verificação:** inspecionada, executada com sucesso, executada com falha ou bloqueada. Êxito da suíte não prova todos os fluxos em navegador ou produção.

### Ambiente e restrições efetivas

Windows, dependências locais já instaladas. API de teste com SQLite em memória, usuários sintéticos e fixtures inspecionadas; conexões externas bloqueadas no harness, exceto socketpair interno necessário ao asyncio no Windows. Credenciais/provedores externos e Sentry desativados; integração de e-mail substituída/console e Fin em regras. Banco configurado originalmente para endereço loopback sem serviço, substituído pela fixture. `create_all` em memória não é migração de banco existente.

Preview visual: Next em build de produção local, API em 127.0.0.1:8017 e web em 127.0.0.1:3017. O primeiro preview sofreu disputa da conexão única SQLite; o harness foi serializado para a inspeção de UI. Esse defeito do ambiente **não foi atribuído ao produto** e impede tirar conclusões de capacidade/concorrência do preview. Os processos de auditoria são encerrados ao final; dados sintéticos residiam em memória.

O `distill` foi tentado, mas seu wrapper apontou para módulo ausente (`MODULE_NOT_FOUND`). Foi usado o fallback previsto no plano: saídas objetivas e evidências em arquivos. Nenhuma dependência foi instalada para contornar isso.

## 3. Produto e arquitetura

**Objetivo observado:** registrar e compreender finanças pessoais, com contas, categorias, lançamentos, cartões e um assistente que prepara ações sujeitas a revisão. A promessa central do Fin é adequada ao risco do domínio. O produto não movimenta dinheiro em instituições financeiras nos fluxos examinados; seus registros alteram o livro financeiro interno.

| Área | Tecnologia / organização | Avaliação |
|---|---|---|
| Web | Next.js 15.5.23, React 19, TypeScript 5.9.3, App Router, Recharts 3.9.2, Lucide, QRCode | Stack coerente; BFF centraliza cookies e contato com API |
| API | FastAPI, Pydantic, SQLAlchemy, Alembic, Python; separação api/schemas/services/models/core | Fronteiras úteis; serviços financeiros acumulam regras e commits |
| Persistência | PostgreSQL como alvo; Decimal/Numeric(18,2); FKs, índices por usuário/data e soft-delete em movimentos | Base adequada; falta garantir invariantes do agregado e concorrência |
| Identidade | JWT access/refresh, Argon2, sessões/famílias, verificação de e-mail, TOTP/Fernet e recuperação | Implementação extensa, com falhas específicas de ciclo de vida |
| Integrações | Groq opcional, Resend, Sentry; Redis para rate limit | Dependências externas configuráveis; execução real bloqueada nesta auditoria |
| Deploy | Docker, Vercel, Railway e GitHub Actions; health/ready, scripts de smoke e restore | Procedimentos existem, mas não demonstram implantação/recuperação real nesta avaliação |
| Documentação | README, segurança/LGPD, retenção, readiness, backup/restore, planejamento | Bom volume, mas versões/status/promessas nem sempre concordam com implementação |

Fluxo principal: navegador → rotas Next `/api/*` → API FastAPI → dependência `get_verified_user` → serviço escopado por `user_id` → SQLAlchemy/PostgreSQL. Middleware Next verifica presença de cookies para navegação; a API valida token/usuário, portanto o middleware não deve ser descrito como única barreira de segurança. `apps/api/app/api/financial.py` e `assistant.py` usam usuário verificado nos endpoints financeiros/assistente.

Inventário:53 arquivos/6803 linhas em `apps/api/app`;56/8188 em `apps/web/app`;36/5901 em componentes;7/522 em bibliotecas web;24/6479 em testes da API. Há59 declarações de rota no inventário. Quantidade de código não é métrica de qualidade. `globals.css` tem6166 linhas e `financial_service.py`1125, concentrando manutenção; não justificam reescrita por si sós.

## 4. Matriz funcional e rastreabilidade

Os caminhos abaixo são relativos à raiz. Modelos/serviços foram inspecionados; a coluna de verificação delimita o que foi de fato executado.

| Funcionalidade | Caminho de interface → API/serviço → persistência | Implementação | Verificação e ressalva |
|---|---|---|---|
| Cadastro/verificação | formulário e BFF auth → `api/auth.py`, `api/account_security.py` → `auth_service`, `account_token_service` → User/AccountActionToken | Completa no escopo local | Testes API com sucesso, mensagens de e-mail simuladas; cadastro visual inspecionado; entrega real bloqueada |
| Login e recuperação | login/reset → account_security/auth → tokens, User e UserSession | Completa com falhas de ciclo de sessão | Login real no preview sintético; testes reset/token único passam; nenhum e-mail real |
| MFA | `mfa-settings.tsx` → `/auth/mfa/*` → `mfa_service` → MfaMethod/Challenge/RecoveryCode | Parcial em segurança | Suíte MFA passa; reinscrição insegura reproduzida separadamente |
| Sessões/revogação | configurações → auth/sessions → `auth_service:325,334` → UserSession | Parcial | Refresh é revogado; access continua200 após logout até expiração |
| Onboarding | `/onboarding` → instruções e controle de demo | Parcial | Navegador390 px: primeiros passos sem CTAs diretos; demo tem serviço persistente |
| Demo removível | `demo-dataset-control` → financial demo endpoints → `demo_dataset_service` → DemoDataset e registros vinculados | Completa no escopo de demonstração | Testes locais passam; dataset visual sintético; operação em banco real não executada |
| Dashboard | `dashboard-view` → `/financial/dashboard` → `financial_service:128` → agregação de contas/movimentos/faturas | Parcial por inconsistência temporal | Desktop/mobile observados; divergência de período reproduzida |
| Contas | `account-manager` → accounts GET/POST/PUT/DELETE → `financial_service:48–244` → FinancialAccount | Completa no escopo observado | Testes locais; lista e tema claro observados no navegador |
| Categorias | `category-manager` → categories/tree → `financial_service:255–465` → Category, referências em movimentos/propostas | Completa no escopo observado | Inspeção e testes API; jornada completa de edição em três larguras não exercitada |
| Transações | `transaction-manager` → transactions GET/POST/DELETE → `financial_service:481–558` → Transaction | Parcial | Despesa sintética criada com feedback; exclusão vinculada falha; edição não localizada e filtros não expostos na UI |
| Transferências | Sem jornada web equivalente localizada → `/financial/transfers` → `financial_service:584` → Transfer e duas Transaction | Parcial no produto | Serviços/testes locais; conservação quebrada por delete genérico reproduzida |
| Cartões/compras | `card-manager` → credit-cards/purchases → `financial_service:753,853` → CreditCard/BillingStatement/Transaction | Parcial por defeitos | Tela tablet com dados; testes API; compra após pagamento e exclusão inconsistentes |
| Faturas/pagamento | `card-manager` → statements/pay → `financial_service:889` → BillingStatement e Transaction | Parcial | Testes API; ciclo pago com nova compra reproduzido; concorrência PostgreSQL bloqueada |
| Parcelas | Sem jornada web completa localizada → installment-plans/confirm → `financial_service:950,1012` → InstallmentPlan/Installment/Transaction | Parcial | Testes locais e caso de centavos negativos reproduzido; não confundir com fluxo completo de compra parcelada no cartão |
| Recorrência | Sem jornada web completa localizada → recurring-rules/confirm → `financial_service:1053,1093` → RecurringRule/Transaction | Parcial/manual | Retry sequencial duplica; não foi localizado agendador que execute lançamentos automaticamente |
| Fin e propostas | `fin-conversation`, `proposal-card` → assistant/messages/proposals → assistant_service/provider → ActionProposal/Execution/AuditEvent/Transaction | Parcial em confiabilidade | Mensagem→proposta→confirmação observadas no preview; falha transacional reproduzida; Groq real bloqueado |
| Exportação/exclusão | `privacy-settings` → auth export/delete → `auth_service:259,310` → dados do usuário | Completa no escopo de banco local, parcial na operação de direitos | Testes locais; não valida eliminação em fornecedor/backup nem entrega de comprovante operacional |
| Temas/PWA | theme controls, manifesto, SW e offline | Temas completos no escopo observado; PWA parcial na verificação | Claro/escuro observados; manifesto passou; fallback/jornada pública falharam |
| Metas/orçamentos | Promessas no README:43,361,550; sem modelo/endpoint correspondente localizado | Somente documentada | Busca/inspeção; não testada como funcionalidade existente |
| Scores/protótipos | `ui/financial-score-cards.tsx`, `financial-dashboard.tsx`, `efferd-dashboard-2.tsx` | Demonstrativa/sem consumidor ativo localizado | Valores fixos no protótipo; não encontrados no dashboard ativo. Não classificar como dado fictício exposto ao usuário |

## 5. Segurança e integridade financeira

### Achados prioritários

| ID | Estado / gravidade técnica | Evidência e efeito | Recomendação |
|---|---|---|---|
| AUD-001 | Confirmado executando; **crítica para integridade** | `financial_service.py:547`: exclusão isolada de saída de transferência25 muda total 100→125; compra excluída mantém fatura 100 | Bloquear delete genérico vinculado; estorno do agregado em transação única |
| AUD-002 | Versões confirmadas; advisories **críticos/altos**, explorabilidade condicional | npm6 pacotes; pip23 entradas/4 pacotes; locks e instalação | Triar, atualizar versões compatíveis e revalidar; não chamar descoberta de incidente |
| AUD-003 | Confirmado executando; **alta funcional** | `financial_service.py:853,889`: total 125/pago100/statuspaid e limite usado0 | Definir residual/reabertura ou rejeição coerente |
| AUD-004 | Confirmado executando; **alta segurança** | `mfa_service.py:52`: enroll com sessão+senha desativa MFA prévio | Step-up com fator existente/recuperação; manter fator até confirmar troca |
| AUD-005 | Confirmado executando; **alta segurança** | `auth_service.py:205,334`, `deps.py:11`: access200 e refresh401 depois de logout | Vincular access a sessão e verificar revogação; TTL padrão limita janela a 15 min |
| AUD-006 | Confirmado por falha injetada; **alta integridade** | `assistant_service.py:167,185` chama serviço que faz commit; falha em execução deixa lançamento/proposta confirmados sem execução | Commit externo único, rollback total e proteção concorrente |
| AUD-007 | Retry confirmado; concorrência potencial; **alta integridade** | `financial_service.py:1093`: mesma ocorrência/data gera 2 lançamentos e avança dois meses. Ciclo/pagamento não têm proteção suficiente observada | Chaves por ocorrência, constraints e locks no banco; ensaio PostgreSQL |
| AUD-008 | Confirmado em serviço; **média técnica/alta funcional** | `financial_service.py:950`, schema 239:0,04/6 resulta última parcela-0,01 | Operar em centavos, distribuir resto ou rejeitar combinação inválida |
| AUD-009 | Confirmado executando; **média funcional** | `financial_service.py:194`: período parcial receita 50, série 150 | Mesmo filtro temporal em todos os agregados |
| AUD-010 | Sanitizador falha em fixture; **alta confidencialidade potencial** | `sentry-scrub.ts:47,70` preserva query/token e breadcrumbs array; Python preserva texto/URL | Allowlist, formatos corretos do SDK e testes de transporte mock |

Resultados numéricos em [reproduções](evidencias/reproductions.json), [provas adicionais](evidencias/additional-probes.json) e [scrub frontend](evidencias/privacy-probes.json). Essas provas executam apenas dados descartáveis em memória. A confirmação de um erro local não prova frequência, alcance ou exploração no ambiente publicado.

### Controles positivos e limites

**Autorização:** consultas verificam `user_id`; teste adicional com dois usuários retornou404 ao tentar saldo/exclusão de outro. Endpoints financeiros exigem e-mail verificado. Isso é evidência favorável, não cobertura exaustiva de IDOR de todos os modelos.

**Credenciais:** Argon2 para senhas; fingerprints de refresh e tokens de ação; segredo TOTP cifrado por Fernet; códigos de recuperação hashed e fluxo de uso único testado. Rotação de chave operacional, armazenamento efetivo dos secrets no provedor e política de acesso da equipe não foram inspecionados em produção. O scanner local de segredos não encontrou padrões nos arquivos rastreados; não cobriu histórico Git ou todo dado não rastreado.

**Cookies/CSRF/CORS:** cookies de produção `__Host-`, HttpOnly/Secure/SameSite estrito; BFF valida origem para operações mutáveis; API usa bearer, configuração de origens e validações de produção. Middleware de presença de cookie melhora navegação, mas não autentica sozinho. Não foi demonstrado bypass CSRF/CORS. Fluxos multiaba, cookies em navegadores móveis reais e proxies de produção não foram homologados.

**Injeção e validação:** Pydantic impõe tipos/limites e SQLAlchemy usa consultas parametrizadas nos caminhos examinados; React escapa strings. Não foi localizada concatenação direta de entrada em SQL nos fluxos auditados nem XSS reproduzido. CSP ainda permite `unsafe-inline` em scripts de produção (`next.config.ts:10`), reduzindo defesa em profundidade. Isso é risco de configuração, não prova de XSS. Casos monetários mostram que validar positivo não basta para regras de domínio.

**Limites/integrações:** Redis permite rate limit compartilhado e configuração fail-closed; é preciso validar identidade de cliente atrás do BFF. Falta timeout explícito no fetch servidor (`auth-server.ts:51`); limite por Content-Length não prova limite de corpo chunked no ingresso. São riscos potenciais, sem teste de exaustão ou carga. Nenhuma varredura destrutiva foi executada.

### Dependências: resultado e aplicabilidade

Em 26/10/2026, `npm audit` identificou **next15.5.23 e @sentry/nextjs 10.68.0 como críticos**, além de sharp, brace-expansion, fast-uri e source-map-js como altos. São6 pacotes, não6 CVEs independentes. A sugestão do scanner para Next era15.5.28; a correção deve considerar todos os advisories, transitivas e compatibilidade, não apenas o primeiro alerta.

- O advisory [GHSA-p293-qw3h-jr36](https://github.com/advisories/GHSA-p293-qw3h-jr36) descreve risco crítico de Next em hospedagem Windows nas condições indicadas pelo fornecedor, com correção na linha15.5 a partir de 15.5.24. A máquina local é Windows; preview foi limitado a loopback. A condição Windows não foi constatada na implantação Docker/Linux/Vercel inspecionada. Não foi executado exploit.
- [GHSA-2xp9-vwfh-vxw4](https://github.com/advisories/GHSA-2xp9-vwfh-vxw4) envolve otimização de imagem AVIF/libheif. Não foi comprovado caminho para conteúdo AVIF controlado por atacante no Nexo; exige triagem do uso efetivo.
- [GHSA-mchm-gjx6-7h55](https://github.com/advisories/GHSA-mchm-gjx6-7h55) afeta versões Sentry anteriores a 10.75.2 sob combinação de tunnelRoute, webpack, rota e autorização em middleware. `next.config.ts` não configura tunnelRoute e a API tem autorização própria; não se demonstrou a condição completa. Atualizar continua recomendado por higiene da cadeia de dependências.

`pip-audit --local` produziu23 entradas em 4 pacotes, com duplicação/aliases; **não são23 vulnerabilidades únicas confirmadas**. Versões instaladas coincidem com `uv.lock`: certifi 2026.6.17, filelock 3.32.0, PyJWT 2.13.0 e urllib3 2.7.0. Filelock não aparece no lock de runtime do container; os demais aparecem. Os próprios resultados listam correções e um registro PyJWT sem versão corrigida. O scanner não calculou CVSS comparável para toda a lista; não atribuir criticidade universal a essas entradas. Reconsultar a fonte na implementação, identificar alcançabilidade e manter exceções temporárias justificadas quando necessário. [Evidência npm](evidencias/npm-audit.json), [evidência Python](evidencias/pip-audit.json).

### Assistente e dados externos

`assistant_service.py:300` condiciona Groq ao consentimento e à configuração. `assistant_provider.py:284` envia mensagem do usuário e, nas rodadas seguintes, resultados de ferramentas autorizadas: isso pode incluir nomes/valores financeiros; não é correto dizer que somente texto descontextualizado sai da aplicação. Ferramentas são restritas e criam rascunho que exige confirmação; limite de rodadas e timeout existem no provider. Não foram enviados dados reais nem chamadas Groq nesta auditoria.

O maior risco confirmado é transacional, após a confirmação. Prompt injection e fidelidade semântica do modelo real não foram avaliadas por benchmark/red teaming; precisam de testes específicos antes de ampliar ferramentas. Manter autorização por usuário e validação fora do modelo, e apresentar data/conta/categoria/valor de forma completa antes de salvar.

### Referências e cobertura de segurança

Usados [OWASP Top 10:2025](https://top10.owasp.org/2025/0x00_2025-Introduction/) e [ASVS 5.0.0](https://asvs.owasp.org/), consultados em 26/10/2026. O mapeamento abaixo é temático; não é certificação ASVS nem aprovação de todos os requisitos de um nível.

| Referência temática | Requisito aplicável ao Nexo | Evidência / limitação |
|---|---|---|
| A01; ASVS autorização | Autorizar objeto e operação para usuário corrente | Scoping inspecionado e controle negativo2 usuários; não todos os endpoints |
| A02; ASVS configuração | Cabeçalhos, origens, limites e erros seguros | Headers/origins inspecionados; CSP inline e proxy/timeout pendentes; ingresso real não testado |
| A03; ASVS dependências | Inventário, atualização e controle de cadeia de build | Scanners executados; CI tolera falhas; artefato produtivo não inspecionado |
| A04; ASVS criptografia | Proteger senhas/segredos, geração e rotação de chaves | Argon2/fingerprints/Fernet inspecionados e testes; custódia/rotação real não avaliadas |
| A05; ASVS validação/encoding | Validar entrada e impedir interpretação como código | Pydantic/ORM/React; sem fuzzing completo ou prova universal de ausência |
| A06/A08; ASVS lógica de negócio | Efeito financeiro íntegro, atômico e não repetível indevidamente | Falhas reproduzidas de exclusão, parcelas, recorrência e proposta |
| A07; ASVS autenticação/sessões | MFA, recuperação, expiração e revogação coerentes | Fluxos locais testados; reenroll e acesso pós-logout falham |
| A09; ASVS logging/proteção de dados | Diagnóstico sem credenciais/finanças e alerta acionável | Scrub falha em fixtures; entrega/atendimento de alerta real não exercitados |
| A10; ASVS tratamento de exceções | Falha não deixa efeito parcial nem divulga detalhes | Falha de execução do Fin deixa persistência parcial; UI pode simular vazio |

Não avaliados integralmente: TLS/DNS/infraestrutura publicados, permissões de operadores, cloud IAM, RLS efetivo de produção, dispositivos físicos, resistência a ataques distribuídos, cadeia de release completa, todos os controles ASVS e ciclo jurídico de incidentes. Não emitir declaração de conformidade integral.

## 6. Privacidade e LGPD

Exportação e exclusão no banco são capacidades reais; consentimento de IA e configuração de fornecedores estão presentes. A versão de aceite grava 2026-07-21 enquanto a página apresenta 2026-08-07 (AUD-014). O expurgo de tokens usa início do dia atual em vez de 30 dias; fixture de 1/29/31 dias apagou os três (AUD-015). Não significa que tokens válidos foram apagados: o problema é o prazo de retenção de expirados.

`docs/LGPD_READINESS.md` contém tabela de requisitos aprovada e tabela de subprocessadores com pendências. `check_lgpd_readiness.py` retornaok porque verifica a tabela de campos, não a validade contratual/evidência completa (AUD-024). Foram preservados os documentos e evitada a reprodução de nomes, contatos e identificadores reais nesta entrega.

A exclusão SQL não comprova expurgo de e-mail, observabilidade, backups ou tratamento de um pedido de titular. É necessário definir responsáveis, prazos, exceções justificadas, retenção residual e processo verificável de fornecedores. Contratos, base legal, transferência internacional e comunicações de incidentes dependem de análise competente e evidência operacional; não são certificados por existência de markdown ou teste unitário.

Como referência de boas práticas foram usados os temas de controle de acesso, segurança de armazenamento/comunicação, contratos e gestão de vulnerabilidades do [guia oficial da ANPD](https://www.gov.br/anpd/pt-br/centrais-de-conteudo/materiais-educativos-e-publicacoes/guia-vf.pdf/@@display-file/file), consultado em 26/10/2026. Não foi assumido enquadramento legal do Nexo como agente de pequeno porte nem dispensa de obrigações.

## 7. UX/UI, identidade e acessibilidade

### Evidência visual

Capturas locais revisadas, apenas dados sintéticos. Larguras manuais:1440,768 e 390 px; a suíte existente usa1366/390. A amostragem cobre telas-chave, **não uma matriz completa de todas as telas em todos os tamanhos**. Claro e escuro foram observados; não se deve considerar todas as combinações homologadas.

| Captura | Tela / etapa / condição | Observação |
|---|---|---|
| [01](evidencias/01-login-desktop.jpg), [02](evidencias/02-login-mobile.jpg) | Login desktop e 390 px, escuro | Marca/mascote consistentes; formulário mobile após longo bloco promocional |
| [03](evidencias/03-cadastro-mobile.jpg), [04](evidencias/04-cadastro-tablet.jpg) | Cadastro390/768 px | Hierarquia posterga formulário; envio/aceite real não realizado |
| [05](evidencias/05-dashboard-desktop.jpg), [06](evidencias/06-dashboard-mobile.jpg) | Dashboard1440/390 px, escuro | Hero e revisão ocupam área antes de métricas; gráfico mobile apertado |
| [07](evidencias/07-transacao-sucesso-mobile.jpg) | Criação de despesa sintética,390 px | Feedback de sucesso observado; não é transação bancária real |
| [08](evidencias/08-contas-claro-mobile.jpg) | Contas390 px, tema claro | Boa legibilidade e diferenciação dos saldos |
| [09](evidencias/09-cartoes-tablet.jpg) | Cartões768 px, erro de carga provocado pelo harness | Erro junto de zeros/vazio; causa técnica local não atribuída à aplicação |
| [10](evidencias/10-fin-proposta-tablet.jpg), [11](evidencias/11-fin-confirmado-tablet.jpg) | Fin768 px, proposta e resultado, tema claro | Confirmação funciona no caso feliz; orientação antiga persiste após concluir |
| [12](evidencias/12-cartoes-tablet-ok.jpg) | Cartões768 px, carga bem-sucedida, escuro | Lista/limite/fatura reais do dataset sintético |
| [13](evidencias/13-configuracoes-tablet.jpg) | Configurações768 px, escuro | Texto técnico e escape Unicode literal; sessões vazias após reset do preview não são bug atribuído |
| [14](evidencias/14-onboarding-mobile.jpg) | Primeiros passos390 px | Instruções sem CTAs diretos para conta/categoria |

### Diagnóstico visual e de fluxo

**Pontos fortes:** paleta turquesa, tons escuros e contraste de ações criam identidade própria; logotipo e mascote são coerentes com assistência; uso de cartões, rótulos e agrupamentos é consistente em boa parte das telas. Formulário de lançamento apresenta retorno de sucesso; menu móvel funciona por teclado, Escape fecha e foco retorna ao gatilho na amostra. Há link de pular para conteúdo e botões com nomes acessíveis em controles importantes.

**Hierarquia mobile (AUD-013):** no dashboard390 px, primeira `.metric-card` começou aproximadamente em 991,56 px de altura; `scrollWidth=390`, portanto o problema principal observado era prioridade vertical, não overflow horizontal global. Login também exige rolar muito para acessar campos. Compactar hero e bloco de revisão vazio; não abandonar a marca.

**Gráficos (AUD-022):** screenshot06 mostra eixos/legenda comprimidos/cortados; `ui/cash-flow-chart.tsx:57` exige altura mínima280. A causa final entre wrapper, regras CSS e responsividade não foi isolada. Corrigir com inspeção de layout e testar dados longos; oferecer equivalente textual acessível.

**Navegação/iniciantes (AUD-019/017/018):** onboarding informa, mas não encaminha; histórico não oferece edição/filtros; capacidades de backend não têm jornada equivalente. Melhorar essas tarefas rende mais que acrescentar novos cards decorativos.

**Estados (AUD-020/023):** erro não pode significar saldo zero. Concluída não pode continuar pedindo confirmação. “Ambiente de explora\\u00e7\\u00e3o” aparece literalmente (`demo-dataset-control.tsx:239`). Termos como Onboarding e variáveis operacionais são inadequados quando não ajudam a decidir. Página de erro genérico promete que equipe foi notificada, o que não se comprova com Sentry desabilitado/local; revisar essa promessa junto das mensagens.

**Acessibilidade (AUD-021):** painel Fin como overlay carece de semântica modal/foco equivalente ao menu; Escape no campo não fechou na amostra. Rótulos e foco visual existem em formulários observados, mas não houve auditoria completa de contraste numérico, leitor de tela, alto contraste, zoom 200%, preferência de movimento reduzido ou acessibilidade dos gráficos. Esses itens ficam explicitamente pendentes nos critérios de aceitação; não se declara conformidade WCAG.

**PWA (AUD-033):** manifesto passou. Teste offline terminou na tela de erro genérico; jornada pública expirou ao navegar para `/offline` esperando networkidle. São falhas de verificação reais, mas timeout não identifica sozinho a causa. SW cacheia shell/estáticos e não implementa finanças editáveis offline. Não anunciar essa capacidade.

## 8. Arquitetura, qualidade, desempenho e operação

**Responsabilidades:** API, schemas e modelos estão separados; porém `financial_service` reúne contas, categorias, saldos, cartões, parcelas e recorrências. Commits internos dificultam composição atômica (AUD-006). Extrair por agregado depois de testes, sem criar microserviços. Componentes grandes e CSS acumulado favorecem regras conflitantes; protótipos sem uso localizado merecem inventário, não remoção automática (AUD-028).

**Banco:** Numeric/Decimal evita erros básicos de float, mas não garante divisão de centavos. FKs e índices existem; índices isolados não provam eficiência das consultas por usuário/período. `BillingStatement` não tem unicidade de ciclo no modelo observado; `ActionExecution.idempotency_key` é indexado, não unique no modelo. Verificar também migrações e dados existentes antes de propor constraints futuras. Migrações foram inspecionadas e explicitamente excluídas da execução.

**Consultas:** `list_transactions:515` usaall; `get_account_balance:561` carrega histórico e dashboard o repete por conta; cartões fazem consultas por cartão; exportação monta dados em memória. São riscos de crescimento, não prova de lentidão atual. Recomendar paginação, agregações e EXPLAIN antes de cache. Dados de produção, p95, volume e concorrência não foram medidos (AUD-016).

**Frontend:** build reportou JS compartilhado185 kB, `/dashboard`117 kB de rota/323 kB First Load e middleware99,9 kB. São tamanhos do build local, não Web Vitals, tempo de rede nem capacidade produtiva. Gráficos e dependências contribuem para bundle; medir uso e carregamento antes de otimização seletiva. Não foi executado Lighthouse/benchmark de carga.

**Sessões/BFF:** cada request pode renovar refresh; telas usam Promise.all, criando risco de corrida após expiração em multiaba/multinstância. Nenhuma corrida completa foi reproduzida; AUD-025 pede fazê-lo antes de escolher solução. Timeout e identidade de proxy precisam validação do ambiente de implantação (AUD-026).

**Testes:** suíte API tem casos úteis de identidade, isolamento, finanças, MFA e provider mock. Ela passou mesmo com os casos adicionais falhando em invariantes, evidenciando lacunas específicas. SQLite em memória não habilita necessariamente todas as FKs da implantação e não reproduz locks PostgreSQL. Smoke frontend confere strings/arquivos; não usar seu nome como prova de jornada. A suíte UX/PWA é comportamental, mas falhou em 2/3 e cobre principalmente público/PWA (AUD-012/033).

**CI/deploy:** auditorias de dependências do CI usam `continue-on-error` (`ci.yml:68,92`); deploy tem auditorias bloqueantes (`deploy.yml:54,62`), portanto há proteção parcial. Container scanner dispara apenas por Dockerfile e ignora vulnerabilidades sem correção; mudanças só no lock podem escapar do gatilho. CLIs Railway/Vercel não fixadas e verificação apenas de statusready dificultam provar qual revisão está servida. Smoke final usa `python`, enquanto etapas de dependências usamuv; compatibilidade do ambiente merece validação, não foi demonstrada falha real de deploy (AUD-011/027).

**Observabilidade/recuperação:** há health/ready, request IDs, Sentry e runbooks/scripts de backup, restore e pentest readiness. Documentação e testes dos scripts são evidência de intenção/implementação, não de restore exercitado. Nenhum backup, banco publicado, log de produção, SMTP, Redis remoto ou provedor de IA foi acessado. RPO/RTO e alertas operacionais reais permanecem não verificados.

## 9. Registro de validação

Comandos abaixo executados com dependências existentes; diretórios e variáveis de isolamento descritos no [registro de evidências](evidencias/README.md). Exit0 de repro significa execução da coleta, **não ausência de defeito**.

| Verificação / comando | Ambiente | Saída | Resultado / limite |
|---|---|---|---|
| `python docs/auditoria/evidencias/isolated_checks.py tests` | `.venv` API; SQLite RAM; sockets bloqueados |0 |274 passed,1 deselected,1 warning; módulo identity_migration ignorado e teste roundtrip excluído. [log](evidencias/api-tests.log) / [JUnit](evidencias/api-tests.xml) |
| `node node_modules/typescript/bin/tsc --noEmit --incremental false` | `apps/web` |0 | Tipagem passou; [log](evidencias/typecheck.log) |
| `node tests/smoke.mjs` | `apps/web` |0 | Asserts estáticos passaram; [log](evidencias/web-smoke.log) |
| `node node_modules/next/dist/bin/next build` | `apps/web`, sem telemetria externa |0 | Build passou; [log](evidencias/build.log) |
| `node node_modules/@playwright/test/cli.js test tests/ux-pwa.spec.mjs --browser=chromium --output=../../docs/auditoria/evidencias/playwright --reporter=line` | UX_BASE_URL loopback3017; preview de produção local |1 |1 passed/2 failed; timeout offline e heading ausente. [log](evidencias/ux-pwa.log) |
| `npm audit --json --ignore-scripts` | `apps/web`, consulta a base pública de advisories |1 |6 pacotes vulneráveis; não instalou nem corrigiu. [JSON](evidencias/npm-audit.json) |
| `python -m pip_audit --local --progress-spinner off -f json -o .../pip-audit.json` | Python da `.venv`, consulta pública de advisories |1 |23 entradas/4 pacotes, aliases/duplicações. [JSON](evidencias/pip-audit.json) |
| `python scripts/check_lgpd_readiness.py` | Leitura documental |0 |ok, com limites do checker descritos acima. [JSON](evidencias/lgpd-readiness.json) |
| `scripts/check-secrets.ps1` | Arquivos rastreados |0 | Nenhum padrão encontrado; scanner restrito, sem garantia sobre histórico |
| `python .../reproduce_findings.py` e `python .../additional_probes.py` | Harness local, SQLite RAM |0 | Reproduções financeiras, auth, retenção e scrub; ver JSONs, não “testes todos passaram” |
| `node .../privacy_probes.cjs` | Execução local do sanitizador, sem rede |0 | Tokens/dados sintéticos retidos; falha confirmada do filtro |
| Percurso manual CUA |1440/768/390 px; dados sintéticos | N/A |14 screenshots revisados; login, leitura, despesa e confirmação no Fin observados |

Tentativas preliminares: bloqueio de socketpair causou falhas do harness, corrigido antes do resultado final da API; combinação inválida de opções de pip-audit retornou2 e foi substituída pelo comando válido; primeiro preview concorrente foi serializado. Nenhum desses erros preliminares é contado como vulnerabilidade do Nexo. Build gerou caches locais ignorados; não houve alteração de fontes.

## 10. Oportunidades e sequência

Concorrentes consultados: Mobills, Organizze, Minhas Economias, YNAB e Wallet by BudgetBakers. Fontes e limites estão na [análise competitiva](ANALISE_CONCORRENTES.md). Funcionalidades anunciadas por eles não foram tratadas como UX pessoalmente testada.

As lacunas mais úteis são edição/filtros, jornadas de backend ainda não expostas, orçamento mensal e CSV revisável. Metas ficam condicionadas ao piloto; Open Finance exige estudo de demanda/custo. Não há justificativa para reescrita, aplicativo nativo paralelo ou escrita financeira autônoma do Fin.

A sequência recomendada é: **conter P0 → corrigir segurança/integridade P1 com regressões → melhorar jornadas/estrutura/operação → validar orçamento/importação → otimizar e estudar diferenciação**. Consulte [melhorias e top10](MELHORIAS_RECOMENDADAS.md), [backlog completo](BACKLOG_PRIORIZADO.md) e [roadmap em quatro fases](ROADMAP_EVOLUCAO.md). O plano não autoriza correções; implementação depende de aprovação posterior do usuário.
