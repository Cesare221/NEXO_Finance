"""Gera apenas documentação da auditoria; não importa nem altera a aplicação."""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
tasks = []

def task(n, priority, kind, area, title, state, problem, evidence, solution, benefit, complexity, effort, risk, deps, acceptance):
    tasks.append(dict(id=f"AUD-{n:03}", prioridade=priority, tipo=kind, area=area, titulo=title,
        estado=state, problema=problem, evidencia=evidence, solucao=solution, beneficio=benefit,
        complexidade=complexity, esforco=effort, risco=risk, dependencias=deps,
        custo="Sem novo fornecedor previsto; custo de engenharia não convertido em moeda.", aceite=acceptance))

task(1,"P0","Correção","Integridade financeira","Impedir exclusão isolada de movimentos vinculados","Confirmado por execução",
"Excluir a saída de uma transferência de R$ 25 elevou o saldo consolidado de R$ 100 para R$ 125. Excluir compra deixou a fatura em R$ 100 com zero compras ativas.",
"apps/api/app/services/financial_service.py:547; apps/web/components/transaction-manager.tsx:193; evidencias/reproductions.json (transfer_leg_deletion, purchase_deletion).",
"Bloquear inicialmente exclusão genérica de movimentos vinculados. Definir estorno/cancelamento do agregado com atualização atômica de contrapartidas e fatura; auditar registros existentes por leitura antes de qualquer reparação autorizada.",
"Usuário: saldos confiáveis. Negócio: evitar perda de confiança no núcleo do produto.","Alta","3–5 dias", "Reparar histórico sem regra explícita pode piorar dados; não apagar evidências.","Nenhuma", "Excluir lançamento comum funciona; excluir perna vinculada retorna conflito ou estorna o conjunto; saldo consolidado não muda por transferência interna; totais de compras e faturas reconciliam; testes cobrem pagamentos e parcelas vinculados.")
task(2,"P0","Correção","Dependências","Tratar versões com alertas críticos e revalidar exposição","Versões confirmadas; exploração não demonstrada",
"npm audit reportou 6 pacotes vulneráveis (2 críticos, 4 altos); pip-audit reportou 23 entradas em 4 pacotes, com aliases/duplicações. Condições de exploração variam.",
"apps/web/package-lock.json; apps/web/package.json; apps/api/uv.lock; apps/api/requirements.lock; evidencias/npm-audit.json; evidencias/pip-audit.json.",
"Triar advisories e transitivas, atualizar faixas compatíveis e locks de desenvolvimento/container; remover ou atualizar override vulnerável de sharp. Reconsultar advisories na implementação; validar Next, Sentry e imagens. Não usar atualização automática com force.",
"Usuário: menor exposição. Negócio: restabelecer base segura de lançamento.","Média","2–4 dias","Mudanças transitivas e renderização; severidade do scanner não comprova exploit da implantação.","Nenhuma","Locks e instalações concordam; nenhum crítico/alto aplicável sem exceção justificada com prazo; build, autenticação e imagens passam; avisos não aplicáveis têm pré-condições documentadas.")
task(3,"P1","Correção","Cartões","Reconciliar compras posteriores ao pagamento da fatura","Confirmado por execução",
"Após pagar R$ 100 e adicionar R$ 25 ao mesmo ciclo, total=125, pago=100, status=paid e limite usado/pendência=0.",
"apps/api/app/services/financial_service.py:820,853,889; evidencias/reproductions.json (purchase_after_paid).",
"Definir regra de ciclo e saldo residual; impedir compra em ciclo liquidado ou reabrir coerentemente, preservando pagamento já registrado.",
"Usuário: pendência real visível. Negócio: menor suporte por limites e faturas incorretos.","Média","2–3 dias","Datas de fechamento e compras retroativas exigem regras explícitas.","AUD-001","Cenário 100+25 exibe residual25 ou rejeita a compra com explicação; pagar residual debita só25; fechamento e virada do ano têm testes.")
task(4,"P1","Correção","MFA","Proteger reinscrição e mudanças sensíveis do segundo fator","Confirmado por execução",
"Sessão válida e senha permitem chamar enroll sobre MFA ativo, zerar activated_at e entrar depois sem desafio. Não é bypass sem credenciais.",
"apps/api/app/services/mfa_service.py:52,227; apps/api/app/api/account_security.py:174,187,217; evidencias/reproductions.json (mfa_reenrollment).",
"Exigir fator atual ou recuperação validada para substituição; manter fator ativo até concluir troca; limitar tentativas de confirmação/gestão e invalidar desafios obsoletos.",
"Usuário: proteção MFA permanece efetiva. Negócio: promessa de segurança coerente.","Média","2–3 dias","Perda de acesso se recuperação não for desenhada junto.","Nenhuma","Reenroll só com senha não desativa MFA; fator antigo continua até troca atômica; limites retornam429; recuperação legítima funciona; logs não contêm segredo/código.")
task(5,"P1","Correção","Sessões","Revogar também o acesso da sessão encerrada","Confirmado por execução",
"Depois de logout, refresh retorna401, mas access token continua aceito (200). Janela limitada pelo TTL padrão de15min.",
"apps/api/app/services/auth_service.py:205,334; apps/api/app/api/deps.py:11; evidencias/reproductions.json (revoked_session).",
"Vincular access token a sessão/família e validar revogação, ou estratégia equivalente com escopo por sessão; preservar encerramento global por versão.",
"Usuário: sair/remover dispositivo tem efeito esperado. Negócio: reduz janela de abuso de token.","Média","2–4 dias","Validação adicional pode aumentar leituras; cache deve respeitar revogação.","Nenhuma","Token de sessão revogada falha imediatamente; outra sessão permanece válida; expiração e logout global têm testes; política de TTL documentada.")
task(6,"P1","Correção","Assistente","Tornar confirmação do Fin uma única transação atômica","Confirmado por injeção local de falha",
"Falha na gravação de ActionExecution deixou um lançamento persistido, proposta confirmed e zero registros de execução.",
"apps/api/app/services/assistant_service.py:167,185; apps/api/app/services/financial_service.py:481; evidencias/reproductions.json (proposal_atomicity).",
"Controlar commit na unidade de trabalho externa; persistir efeito, estado, execução e auditoria juntos; proteger confirmação concorrente por proposta.",
"Usuário: confirmar uma vez produz um efeito rastreável. Negócio: sustenta diferencial de revisão humana.","Alta","3–5 dias","Refatorar fronteira de commit afeta chamadas diretas dos serviços.","AUD-001","Falha em qualquer etapa reverte todas; retry retorna mesma execução; duas confirmações concorrentes geram um lançamento e um evento consistente.")
task(7,"P1","Correção","Integridade financeira","Garantir idempotência de ocorrências e pagamentos","Duplicação sequencial confirmada; concorrência é risco inspecionado",
"Confirmar a mesma recorrência/data duas vezes cria2 lançamentos e avança próxima ocorrência dois meses. Pagamentos/ciclos também fazem leitura seguida de escrita sem proteção suficiente observada.",
"apps/api/app/services/financial_service.py:820,889,1012,1093; apps/api/app/models/billing_statement.py; evidencias/reproductions.json (recurring_retry).",
"Identificar ocorrência por regra+data e execução por chave única; aplicar constraints e locks/transações adequados ao PostgreSQL, inclusive ciclo de fatura e pagamento.",
"Usuário: reenvio não duplica gastos. Negócio: tolerância a rede instável e escala.","Alta","4–6 dias","Migração futura deve reconciliar duplicados antes de criar unicidade.","AUD-001, AUD-003, AUD-006","Repetição e chamadas paralelas retornam mesma ocorrência; pagamento único; compras paralelas não perdem total; suíte PostgreSQL comprova conflitos e rollback.")
task(8,"P1","Correção","Precisão monetária","Distribuir centavos sem parcelas negativas","Confirmado por execução de serviço",
"R$0,04 dividido em6 produz cinco parcelas de0,01 e uma de-0,01. Schema permite esse total e quantidade.",
"apps/api/app/services/financial_service.py:950; apps/api/app/schemas/financial.py:239; evidencias/reproductions.json (installment_rounding).",
"Distribuir quociente e resto em centavos; definir rejeição de quantidade maior que centavos se parcelas zero forem proibidas; validar escala monetária na entrada.",
"Usuário: valores financeiros válidos. Negócio: elimina classe de inconsistência com baixo esforço.","Baixa","1–2 dias","Definir regra de arredondamento e compatibilidade de dados já gravados.","Nenhuma","Soma exata igual ao total; nenhuma parcela negativa; casos0,04/6,0,01/2,100/3 e valores com mais de2 casas têm resultado especificado.")
task(9,"P1","Correção","Dashboard","Unificar período dos indicadores e do gráfico","Confirmado por execução",
"Intervalo27/09–26/10 apresentou receita50 no indicador e150 no gráfico porque a série inclui início de setembro.",
"apps/api/app/services/financial_service.py:128,194; evidencias/additional-probes.json (dashboard_period).",
"Aplicar o mesmo filtro temporal aos agregados e séries; se houver comparação com meses completos, rotular separadamente.",
"Usuário: interpreta o gráfico sem contradição. Negócio: confiabilidade imediata.","Baixa","1–2 dias","Limites inclusivos e fusos devem ser explícitos.","Nenhuma","Soma das séries coincide com os indicadores do mesmo período; testes com mês parcial, ano e ausência de dados.")
task(10,"P1","Correção","Privacidade/observabilidade","Remover dados sensíveis de todos os formatos de evento","Falha do sanitizador confirmada; envio real não executado",
"URL com token e breadcrumbs em array mantêm valores sintéticos; texto de exceção Python também pode reter conteúdo.",
"apps/web/lib/sentry-scrub.ts:47,70; apps/api/app/core/observability.py:39; evidencias/privacy-probes.json; evidencias/additional-probes.json.",
"Usar allowlist de campos, retirar querystrings sensíveis e mensagens livres; suportar formatos reais do SDK e revisar beforeSend em todas as inicializações.",
"Usuário: menor exposição de finanças e acesso. Negócio: observabilidade compatível com minimização.","Média","2–3 dias","Scrub excessivo pode remover diagnóstico; preservar tipo, rota e request_id.","AUD-002","Fixtures com token/e-mail/valor nunca saem do scrub; breadcrumbs array e objeto cobertos; transporte mock comprova evento final; nenhum provedor real necessário.")
task(11,"P1","Melhoria","CI/CD","Fazer auditorias de dependências bloquearem regressões","Confirmado por inspeção",
"CI usa continue-on-error nas duas auditorias; scanner de container só dispara por Dockerfile. Deploy tem gates próprios, portanto não se afirma ausência total de bloqueio.",
".github/workflows/ci.yml:68,92; .github/workflows/container-security.yml:6; .github/workflows/deploy.yml:54,62.",
"Bloquear riscos aplicáveis segundo política; incluir locks e rotina periódica nos scans; permitir exceções limitadas, com responsável e expiração.",
"Usuário: menos regressões vulneráveis. Negócio: PR não sinaliza verde falso.","Baixa","1–2 dias","Dependência sem patch requer mitigação/exceção, não desativação silenciosa.","AUD-002","Fixture/branch de validação com vulnerabilidade faz job falhar; mudança de lock dispara scan; exceção expirada bloqueia; deploy mantém gates.")
task(12,"P1","Melhoria","Testes","Cobrir contratos comportamentais e concorrência real","Lacuna confirmada por inspeção e reproduções",
"274 testes passam mesmo com regressões financeiras reproduzidas; smoke frontend lê arquivos/strings. SQLite em memória não prova concorrência ou constraints PostgreSQL.",
"apps/web/tests/smoke.mjs; apps/api/tests/conftest.py; evidencias/api-tests.log; evidencias/reproductions.json.",
"Adicionar regressões dos achados, E2E de jornadas críticas e suíte isolada PostgreSQL provisionada para teste; não duplicar asserts estáticos de implementação.",
"Usuário: fluxos essenciais protegidos. Negócio: releases confiáveis sem reescrita.","Alta","4–7 dias","Fixtures devem impedir qualquer destino real; orçamento de CI é desconhecido.","AUD-001 a AUD-010 (testes de regressão acompanham cada correção)","Na fase 1, exercitar jornadas web existentes de cadastro/verificação/login, criação, fatura e proposta, e contratos API de transferência; adicionar E2E web de edição junto de AUD-017 e de transferências/parcelas/recorrências junto de AUD-018. Incluir testes negativos entre 2 usuários, falha/concorrência/expiração; relatório distingue skipped e passed.")
task(13,"P1","Melhoria","UX mobile","Colocar acesso e resumo financeiro na primeira tela","Confirmado visualmente",
"Hero e cartões promocionais empurram formulário; no dashboard390px a primeira métrica começa aproximadamente em992px de altura.",
"apps/web/app/globals.css; apps/web/components/dashboard-view.tsx; evidencias/02-login-mobile.jpg; evidencias/06-dashboard-mobile.jpg.",
"Compactar hero mobile, reduzir blocos vazios de revisão e priorizar saldo, pendência e ação principal; manter marca, cores e mascote.",
"Usuário: menos rolagem para tarefas recorrentes. Negócio: menor atrito na ativação.","Média","2–3 dias","Não esconder alertas de segurança nem reduzir áreas de toque.","Nenhuma","Em 390x844, primeiro campo de acesso e primeira métrica relevante ficam visíveis no viewport inicial, sem rolagem, respeitadas mensagens de segurança; revisão em 768 e 1440 sem regressão; zoom 200% e teclado preservados.")
task(14,"P1","Correção","Privacidade","Registrar a versão efetivamente aceita da política","Confirmado por inspeção",
"Cadastro grava2026-07-21 enquanto página de privacidade apresenta2026-08-07.",
"apps/api/app/services/auth_service.py:63; apps/web/app/privacidade/page.tsx:9.",
"Centralizar versão publicada e registrar aceite correspondente; manter histórico de conteúdo; não reescrever retroativamente consentimentos antigos.",
"Usuário: transparência do aceite. Negócio: evidência de tratamento mais confiável.","Baixa","0,5–1 dia","Mudança da base legal/necessidade de novo aceite requer responsável jurídico.","Nenhuma","Novo cadastro registra versão exibida; teste detecta divergência; aceites antigos permanecem rastreáveis.")
task(15,"P2","Correção","Retenção","Aplicar o prazo de30 dias no expurgo","Confirmado por execução",
"Variável thirty_days_ago recebe início do dia atual; tokens expirados há1,29 e31 dias foram todos apagados no banco sintético.",
"apps/api/app/maintenance.py:25; docs/DATA_RETENTION.md; evidencias/additional-probes.json (retention).",
"Calcular cutoff real e alinhar política; oferecer dry-run contabilizado e testes de fronteira temporal.",
"Usuário: tratamento previsível. Negócio: preserva evidências pelo prazo declarado.","Baixa","0,5–1 dia","Evitar estender retenção além da finalidade aprovada.","Validação da política de retenção de AUD-024, antecipada à fase 1","Expirados há1/29 dias permanecem;31 dias removidos; fronteira30 dias e fuso testados; dry-run não altera dados.")
task(16,"P2","Melhoria","Desempenho/dados","Paginar históricos e agregar saldos no banco","Risco de escala inspecionado; sem benchmark de produção",
"Listagens usam all e dashboard recalcula saldos por conta a partir de histórico; cartões também geram consultas repetidas.",
"apps/api/app/services/financial_service.py:128,515,561,780; apps/api/app/services/auth_service.py:259.",
"Paginação estável, agregações SQL por usuário/período e índices compostos escolhidos por EXPLAIN; exportação em lotes quando volume justificar.",
"Usuário: histórico permanece utilizável ao crescer. Negócio: controla custo de banco.","Média","3–5 dias","Paginação muda contrato futuro; total do dashboard não pode depender da página.","AUD-001, AUD-009","Fixture com100mil registros: paginação sem repetição/omissão; consultas do dashboard não crescem linearmente com contas; plano e p95 local registrados com hardware e sem alegação de capacidade produtiva.")
task(17,"P2","Nova funcionalidade","Transações","Editar lançamentos e usar filtros existentes","Lacuna de jornada confirmada por inspeção",
"Tela cria/exclui; não foi localizado endpoint de edição. Backend lista com filtros, mas UI não os expõe.",
"apps/web/components/transaction-manager.tsx:94,155,193; apps/api/app/api/financial.py:181,202,221.",
"Editar lançamentos comuns com auditoria e recálculo; buscar por período/conta/categoria/tipo; encaminhar vinculados ao fluxo específico.",
"Usuário: corrige erro sem recriar registro. Negócio: reduz suporte e aproxima uso diário dos concorrentes.","Média","3–5 dias","Edição vinculada não pode quebrar invariantes.","AUD-001, AUD-016","Editar valor/data/categoria atualiza saldo e gráfico; usuárioB não editaA; filtros persistem na navegação; vazio filtrado distinto de erro; histórico da alteração disponível.")
task(18,"P2","Nova funcionalidade","Jornadas financeiras","Concluir interface de transferências, parcelas e recorrências","Backend parcial em relação ao produto",
"Serviços e endpoints existem; rotas intermediárias/telas equivalentes não foram localizadas.",
"apps/api/app/api/financial.py:230,333,371; apps/api/app/services/financial_service.py:584,950,1093; árvore apps/web/app/api/financial.",
"Entregar primeiro transferência entre contas; depois calendário de parcelas e confirmação de recorrência. Sem executor automático inicialmente.",
"Usuário: acessa capacidades já modeladas. Negócio: aproveita investimento existente sem ampliar domínio.","Alta","6–10 dias","Expor backend defeituoso antes dos reparos aumentaria dano.","AUD-001, AUD-007, AUD-008, AUD-012","Transferência conserva total; parcelas mostram soma/data; retry de recorrência não duplica; todos os fluxos têm cancelamento, autorização, erro e testes E2E.")
task(19,"P2","Melhoria","Ativação","Transformar onboarding em passos acionáveis","Confirmado por inspeção e navegador",
"Cartões Primeira conta/Categorias base apenas informam; faltam ações diretas para completar início.",
"apps/web/app/onboarding/page.tsx; evidencias/14-onboarding-mobile.jpg.",
"Adicionar CTAs e progresso derivado dos dados, opção de pular e demonstração removível claramente separada; trocar jargão por Primeiros passos.",
"Usuário: começa sem descobrir o menu sozinho. Negócio: melhora ativação sem nova infraestrutura.","Baixa","1–2 dias","Não forçar preenchimento desnecessário nem confundir demo e dados pessoais.","AUD-013","Conta→categoria→primeiro lançamento concluídos por links visíveis; progresso reflete persistência; demo rotulada e removível sem afetar dados próprios.")
task(20,"P2","Correção","Estados de interface","Separar erro de carregamento de ausência de dados","Confirmado visualmente; falha de origem era do harness",
"Em falha de carga de cartões, tela mostrou erro, contadores zero e Nenhum cartão cadastrado ao mesmo tempo.",
"apps/web/components/card-manager.tsx:84; evidencias/09-cartoes-tablet.jpg; contraste com12-cartoes-tablet-ok.jpg.",
"Representar loading/error/success-empty/success-data separadamente; preservar último dado conhecido com aviso e retry.",
"Usuário: não interpreta indisponibilidade como perda de dados. Negócio: menos tickets de confiança.","Baixa","1–2 dias","Dado antigo precisa ser marcado como desatualizado.","Nenhuma","Falha500/timeout não produz zero fictício; retry recupera lista; vazio só aparece após sucesso com array vazio; mensagem acessível.")
task(21,"P2","Correção","Acessibilidade","Dar semântica e controle de foco ao painel Fin","Confirmado por inspeção e teclado",
"Overlay usa aside; Escape no campo não fechou painel; não foi localizada contenção de foco equivalente à do menu.",
"apps/web/components/fin-chat-panel.tsx:1; evidencias/10-fin-proposta-tablet.jpg.",
"Aplicar padrão de diálogo ao overlay, foco inicial/retorno, Escape e fundo inerte; preservar painel lateral não modal quando realmente persistente.",
"Usuário: conversa acessível por teclado/leitor. Negócio: reduz barreira de uso do diferencial.","Média","1–2 dias","Foco não deve saltar durante atualização da resposta.","Nenhuma","Tab/ShiftTab ficam no diálogo modal; Escape fecha; foco retorna ao gatilho; nome acessível e leitura de feedback; teste manual com leitor de tela.")
task(22,"P2","Correção","Gráficos/responsividade","Garantir área legível do gráfico no celular","Sintoma visual confirmado; causa CSS a validar",
"Captura mobile mostra eixos/legenda comprimidos ou cortados no contêiner; componente exige altura mínima.",
"apps/web/components/ui/cash-flow-chart.tsx:57; apps/web/app/globals.css; evidencias/06-dashboard-mobile.jpg.",
"Harmonizar altura do wrapper e ResponsiveContainer; reduzir marcas sem perder valores e fornecer resumo textual/tabela acessível.",
"Usuário: lê números sem inferir áreas ocultas. Negócio: qualidade percebida do dashboard.","Baixa","1–2 dias","Não alterar sem validar ambos os temas e séries extensas.","AUD-009, AUD-013","Eixos/legenda/tooltip cabem em390/768/1440; zoom200% sem perda de informação; tabela/resumo corresponde ao gráfico.")
task(23,"P2","Correção","Textos/feedback","Alinhar mensagens ao estado real","Confirmado por inspeção e capturas",
"Proposta concluída ainda diz Confirme para salvar; configurações exibem escape Unicode literal; texto de offline pode sugerir disponibilidade financeira inexistente.",
"apps/web/components/proposal-card.tsx:86; apps/web/components/demo-dataset-control.tsx:239; evidencias/11-fin-confirmado-tablet.jpg; evidencias/13-configuracoes-tablet.jpg.",
"Variar orientação por estado, corrigir string escapada e explicar que offline apenas orienta reconexão; traduzir jargão de configuração quando não ajuda decisão.",
"Usuário: entende se operação foi salva. Negócio: melhora confiança com custo pequeno.","Baixa","0,5–1 dia","Texto não deve ocultar falhas ou prometer notificação que não ocorreu.","AUD-006","Concluída nunca pede nova confirmação; nenhum escape literal; tela instalada descreve limites offline; revisão de estados pendente/erro/cancelado.")
task(24,"P2","Melhoria","Governança LGPD","Conciliar checklist, fornecedores e operação de direitos","Inconsistência documental confirmada; legalidade não atestada",
"Tabela obrigatória aprovada convive com status de fornecedores pendentes; checker retornaok. Exclusão no banco não comprova descarte em fornecedores/backups.",
"docs/LGPD_READINESS.md:21,68; scripts/check_lgpd_readiness.py:66,93; apps/api/app/services/auth_service.py:310; docs/DATA_RETENTION.md.",
"Unificar status e referências verificáveis, versionar política de retenção, definir trilha mínima sem PII para pedidos e procedimentos de fornecedores/backups com responsável.",
"Usuário: direitos compreensíveis e executáveis. Negócio: evita confiança indevida no checker.","Média","2–4 dias","Aprovação jurídica e contratual não pode ser substituída por validação de texto.","AUD-010, AUD-014","Nenhum status contraditório; links de evidência resolvem; simulação sintética de exportação/exclusão gera comprovante sem segredo; prazos e exceções revisados pelo responsável competente.")
task(25,"P2","Correção","BFF/sessões","Evitar corrida na rotação de refresh","Risco potencial inspecionado; corrida não executada",
"Requisições paralelas podem renovar o mesmo refresh; backend trata reutilização como comprometimento da família.",
"apps/web/lib/auth-server.ts:125,158; apps/web/components/transaction-manager.tsx:100; apps/web/components/card-manager.tsx:84; apps/api/app/services/auth_service.py:133.",
"Reproduzir com expiração e2 abas; coordenar refresh de forma compatível com múltiplas instâncias e distinguir retry legítimo de replay sem abrir janela ilimitada.",
"Usuário: evita saída inesperada. Negócio: menos falhas intermitentes de autenticação.","Média","2–3 dias","Solução apenas em memória não cobre serverless; tolerância excessiva reduz proteção.","AUD-005","Requisições paralelas após expiração concluem sem logout; replay externo revoga/rejeita conforme política; teste multinstância documentado.")
task(26,"P2","Melhoria","Perímetro/BFF","Verificar identidade de cliente, limites e CSP","Riscos potenciais dependentes de implantação",
"BFF não encaminha IP de forma explícita; limite por IP pode agrupar usuários. Fetch servidor sem timeout explícito; CSP de produção permite scripts inline.",
"apps/web/lib/auth-server.ts:51; apps/api/app/api/account_security.py:46; apps/web/next.config.ts:10; apps/api/app/main.py.",
"Validar cadeia de proxies confiáveis, limitar por identidade+origem apropriada, impor timeout/tamanho também no ingresso e planejar nonce/hash para scripts.",
"Usuário: menos bloqueios coletivos e esperas. Negócio: defesa e capacidade previsíveis.","Média","2–4 dias","Confiar em forwarded-for arbitrário cria bypass; CSP estrita pode quebrar hidratação.","AUD-002","Clientes distintos não compartilham quota indevidamente; header forjado não burla; timeout retorna erro controlado; CSP testada com Next; payload chunked respeita limite efetivo.")
task(27,"P2","Melhoria","Operação/recuperação","Comprovar release, restauração e sinais operacionais","Configuração inspecionada; produção não acessada",
"Deploy usa CLIs sem versão fixa e readiness apenasstatusready; runbooks de backup não foram exercitados nesta auditoria.",
".github/workflows/deploy.yml:68,76,89,114; docs/BACKUP_AND_RESTORE.md; scripts/local_restore_drill.py; scripts/verify_restored_database.py.",
"Fixar ferramentas, verificar revision no readiness/smoke e ambiente Python consistente; executar drill em infraestrutura descartável autorizada; registrar RPO/RTO medidos e alertas acionáveis.",
"Usuário: recuperação de falha verificável. Negócio: reduz deploy silenciosamente incompleto.","Média","3–5 dias","Backup pode conter dados reais; drill deve usar base sintética nesta primeira rodada.","AUD-002, AUD-011, AUD-024","Release servido corresponde ao SHA solicitado; rollback exercitado; restore sintético passa integridade/contagens; RPO/RTO e responsável registrados; alertas testados sem PII.")
task(28,"P2","Melhoria","Manutenção","Reduzir CSS conflitante e protótipos sem uso","Oportunidade inspecionada",
"globals.css possui6166 linhas; financial_service1125; protótipos de dashboard/score sem consumidores localizados aumentam custo de compreensão.",
"apps/web/app/globals.css; apps/web/components/ui/financial-score-cards.tsx; apps/web/components/ui/financial-dashboard.tsx; apps/web/components/ui/efferd-dashboard-2.tsx; evidencias/inventory.json.",
"Inventariar consumidores antes de remover; consolidar tokens/estilos por domínio e extrair serviços gradualmente após testes. Não reescrever a aplicação.",
"Usuário: menos regressões visuais. Negócio: manutenção mais barata.","Média","3–5 dias","Imports dinâmicos e referências de smoke podem ocultar consumidores.","AUD-012, AUD-013, AUD-022","Cada remoção tem busca de referências; snapshots dos temas e3larguras preservam telas; domínio financeiro mantém testes; nenhum score fictício é introduzido no dashboard real.")
task(29,"P2","Nova funcionalidade","Planejamento","Validar e entregar orçamento mensal simples","Oportunidade; demanda quantitativa ainda não medida",
"README promete orçamentos; categorias e gastos existem, mas persistência de orçamento não foi localizada. Concorrentes nacionais documentam o recurso.",
"README.md:550; apps/api/app/models; ANALISE_CONCORRENTES.md (M1,E1).",
"Pilotar limite mensal por categoria, realizado e disponível; definir tratamento de transferência/cartão antes do cálculo; alerta interno simples.",
"Usuário: transforma histórico em controle futuro. Negócio: amplia valor recorrente coerente com propósito.","Alta","5–8 dias","Contagem dupla de cartão e orçamento inadequado ao usuário devem ser prevenidos.","AUD-001, AUD-003, AUD-009, AUD-012","Limites isolados por usuário/mês; realizado não duplica pagamento e compra; piloto comprova entendimento de disponível; teste de excedente e virada de mês; abandono do piloto reavalia escopo.")
task(30,"P2","Nova funcionalidade","Entrada/portabilidade","Importar CSV com revisão e deduplicação","Oportunidade contextualizada",
"Entrada manual limita migração de históricos; exportação JSON de privacidade existe, mas não equivale a importação/exportação operacional por período.",
"apps/api/app/services/auth_service.py:259; apps/web/components/transaction-manager.tsx; ANALISE_CONCORRENTES.md (M1,W1).",
"Começar por CSV delimitado, prévia, mapeamento de colunas, locale pt-BR, rejeições por linha e chave de dedup; exportar CSV com proteção contra fórmula.",
"Usuário: reduz digitação e preserva controle. Negócio: facilita adoção sem custo bancário.","Alta","5–8 dias","Arquivos malformados, fórmulas e duplicatas; não suportar todo formato na primeira versão.","AUD-001, AUD-007, AUD-016, AUD-017","Arquivo sintético com vírgula decimal/data brasileira importa corretamente; prévia não grava; reimportar não duplica; cancelamento é seguro; CSV exportado neutraliza fórmulas; limites de tamanho testados.")
task(31,"P3","Nova funcionalidade","Objetivos","Validar metas vinculadas ao planejamento","Somente documentada no produto atual",
"README cita metas, sem implementação localizada. Valor depende de uso consistente do orçamento.",
"README.md:43,361; apps/api/app/models; ANALISE_CONCORRENTES.md (Y1).",
"Pesquisar uso e prototipar objetivo com valor/data/progresso sem mover dinheiro; implementar apenas após sinal de demanda.",
"Usuário: acompanha intenção de poupança. Negócio: diferenciação possível, ainda não comprovada.","Média","3–5 dias após validação","Confundir meta com saldo disponível pode induzir erro.","AUD-029","Piloto entende meta como planejamento; nenhuma mutação de saldo implícita; critérios de adoção definidos antes de construir; decisão go/no-go registrada.")
task(32,"P3","Melhoria","Estratégia/integrações","Estudar viabilidade de Open Finance","Hipótese estratégica",
"Concorrentes anunciam conexão; não há evidência de demanda/custo para justificar contratação no Nexo.",
"ANALISE_CONCORRENTES.md (O1,E1); integrações atuais em apps/api/app/services.",
"Comparar provedores por bancos brasileiros, consentimento, atualização, tratamento de duplicatas, SLA, DPA e custo; manter alternativa CSV.",
"Usuário: potencial menor esforço manual. Negócio: evita contratação prematura.","Média","2–4 dias de estudo","Complexidade operacional/regulatória e dependência de fornecedor.","AUD-024, AUD-030","Documento com propostas comerciais reais e cobertura validada; estimativa por usuário ativo; decisão de implementar/adiar explicitamente aprovada; nenhum contrato ou integração ativado no estudo.")
tasks[-1]["custo"] = "Integração e operação não estimáveis sem propostas de fornecedores, volume e SLA. Estudo não autoriza contratação."
task(33,"P2","Correção","PWA/testes de UX","Investigar e estabilizar fallback offline","Falha observada; causa ainda não isolada",
"Suíte existente: manifesto passa; jornada pública expira em /offline e teste offline encontra erro genérico em vez de Sem conexão.",
"apps/web/tests/ux-pwa.spec.mjs:62,100; apps/web/public/sw.js:34; apps/web/app/offline/page.tsx; evidencias/ux-pwa.log; evidencias/playwright.",
"Reproduzir com contexto limpo, coletar erro de hidratação/rede e corrigir fallback; tornar espera do teste orientada ao estado, evitando atribuir timeout automaticamente ao produto.",
"Usuário: recebe orientação útil ao perder conexão. Negócio: promessa PWA verificável.","Média","1–3 dias","Service worker antigo e diferenças do ambiente podem afetar reprodução.","AUD-002","Os3 testes existentes passam em contexto limpo; navegação offline exibe reconexão sem erro genérico; nenhum cache de API financeira; versão anterior do SW atualiza corretamente.")

counts = Counter(t["prioridade"] for t in tasks)
header = """# Backlog priorizado — Nexo Finance

Avaliação em **26/10/2026**, revisão `a8afd2d9611a86977357c713d06fcbc4f91c2ecf` com alterações locais preservadas. Nenhuma tarefa abaixo foi implementada. Evidências de código são relativas à raiz e linhas do snapshot auditado; não são números de linha de uma versão futura.

## Regras de leitura

- **P0:** integridade financeira essencial ou tratamento imediato de exposição crítica de dependências. **P1:** segurança relevante/fluxo essencial. **P2:** melhoria importante planejável. **P3:** evolução condicionada a demanda.
- Prioridade de negócio não é CVSS. Um pacote vulnerável não prova exploração; risco potencial não deve ser relatado como incidente. Gravidades técnicas constam em AUDITORIA_GERAL.md.
- Tipos separam **Correção**, **Melhoria** e **Nova funcionalidade**. Recursos ainda sem interface são novos na jornada, mesmo com serviço existente.
- Esforço em dias de uma pessoa experiente, cerca de5horas produtivas/dia, incluindo revisão e teste focal; estimativas ±50%, sem fila, aprovações externas ou contratação. Faixas se sobrepõem; não somar como cronograma fechado.
- Dependências de testes são progressivas: as regressões acompanham cada reparo; AUD-012 amplia a cobertura depois. Não há espera para escrever testes de um P0.
- Custos de operação atuais e de CI não estimáveis sem tráfego, faturas e metas. Ausência de novo fornecedor não significa custo zero.

"""
header += "**Total: " + str(len(tasks)) + " tarefas — " + ", ".join(f"{p}: {counts[p]}" for p in ["P0","P1","P2","P3"]) + ".**\n\n"
header += "| ID | Prioridade | Tipo | Título | Esforço |\n|---|---|---|---|---|\n"
for t in sorted(tasks, key=lambda t:(t["prioridade"],t["id"])):
    header += f"| {t['id']} | {t['prioridade']} | {t['tipo']} | {t['titulo']} | {t['esforco']} |\n"
for p in ["P0","P1","P2","P3"]:
    header += f"\n## {p}\n"
    for t in [x for x in tasks if x["prioridade"] == p]:
        header += f"\n### {t['id']} — {t['titulo']}\n\n"
        for label,key in [("Tipo / categoria","tipo"),("Área","area"),("Estado da evidência","estado"),("Problema ou oportunidade","problema"),("Evidência","evidencia"),("Solução sugerida","solucao"),("Benefício e impacto","beneficio"),("Prioridade","prioridade"),("Complexidade","complexidade"),("Esforço","esforco"),("Risco técnico","risco"),("Dependências","dependencias"),("Custo operacional","custo"),("Critérios de aceitação","aceite")]:
            header += f"- **{label}:** {t[key]}\n"
(ROOT / "BACKLOG_PRIORIZADO.md").write_text(header,encoding="utf-8")
(ROOT / "evidencias/backlog.json").write_text(json.dumps(tasks,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"tasks":len(tasks),"priority_counts":dict(sorted(counts.items()))}))
