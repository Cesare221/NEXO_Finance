# Análise competitiva — Nexo Finance

Encerramento documental: **27/10/2026**. Coleta e referências datadas de 26/10/2026.

Consulta: **26/10/2026**. Recorte: gestão financeira pessoal no Brasil. Revisão do Nexo: `a8afd2d9611a86977357c713d06fcbc4f91c2ecf`, incluindo alterações locais registradas em [baseline](evidencias/baseline.json).

## Método e limites

Foram consultadas páginas oficiais dos cinco produtos abaixo. As funcionalidades são **anunciadas/documentadas**, não homologadas por utilização de contas nesses serviços. Não foram testados aplicativos pagos, sincronização bancária, suporte ou jornadas completas dos concorrentes. Organização da documentação é observável; qualidade da experiência dentro do aplicativo não pode ser inferida dela. Ausência de informação pública não significa ausência do recurso. Preços, cobertura de bancos brasileiros e diferenças entre plataformas precisam de validação antes de uma decisão comercial.

O Nexo observado oferece contas, categorias, lançamentos, cartões/faturas, dashboard e propostas do Fin com confirmação humana. Transferências, parcelamento e recorrência têm backend, mas não jornada equivalente localizada na interface. Metas e orçamentos aparecem no README, sem modelos e endpoints correspondentes localizados. Os defeitos financeiros registrados na auditoria impedem considerar paridade apenas pela existência das funções.

## Matriz comparativa

| Produto e público | Funcionalidades e pontos fortes documentados | Diferencial e limites observáveis | Correspondência com o Nexo | Lacunas e recomendação contextualizada |
|---|---|---|---|---|
| **Mobills** — controle pessoal em português | Contas, cartões, parcelas, recorrência, planejamento, objetivos, gráficos; importação CSV/Excel/OFX e exportação | Amplitude de organização financeira; central de ajuda dividida por função. Disponibilidade por plano/plataforma não homologada | Contas, categorias, lançamentos e cartões; parcelas/recorrência apenas no backend observado | Priorizar edição, filtros e importação com prévia antes de ampliar dashboards. Orçamento mensal atende ao propósito declarado do Nexo. [Fonte M1](https://mobills.zendesk.com/hc/pt-br/categories/360004156193-Todas-as-funcionalidades) |
| **Organizze** — pessoas que controlam finanças no Brasil | Contas, cartões, categorias, limites, relatórios, alertas e conexão Open Finance | Integração bancária e comunicação sem anúncios; site também anuncia uso com agentes de IA. Conexões dependem da oferta/plano; não foram exercitadas | Organização manual e assistente existem; conexão bancária não localizada | IA por si só não é diferenciação exclusiva. Confiabilidade, clareza da confirmação e explicação do impacto no saldo são oportunidades mais próximas. [Fonte O1](https://www.organizze.com.br/) |
| **Minhas Economias** — orçamento pessoal no Brasil | Limites mensais por categoria, acompanhamento de gastos e alertas; reúne movimentações manuais, de contas e cartões | Ajuda explicita caminho Controle Financeiro → Orçamentos e acompanhamento mensal/anual. Não permite concluir qualidade da navegação real ou cobertura bancária | Nexo já dispõe de categorias e movimentos necessários ao cálculo | Criar orçamento simples por categoria, após corrigir consistência dos dados; alertas internos antes de notificações externas. [Fonte E1](https://faq.minhaseconomias.com.br/hc/pt-br/articles/35610172368667-O-que-%C3%A9-a-ferramenta-de-or%C3%A7amentos) |
| **YNAB** — pessoas/famílias que adotam planejamento ativo | Metas, planejamento por categoria, relatórios, importação, acesso em vários dispositivos, compartilhamento com até seis pessoas e MFA | Método de planejamento e aprendizagem; maior esforço inicial é hipótese de adequação ao público, não resultado de teste. Suporte a bancos brasileiros não verificado | Nexo tem MFA, categorias, dashboard e proposta de orientação; sem planejamento persistido localizado | Aproveitar progressão guiada e objetivo mensal. Não copiar integralmente um método que exigiria reaprender o produto. [Fonte Y1](https://www.ynab.com/features) |
| **Wallet by BudgetBakers** — controle pessoal internacional | Orçamentos, pagamentos planejados, relatórios, sincronização, importação CSV/XLS/OFX e recursos compartilhados | Amplitude e automação; oferta separa uso manual e recursos Premium. Compatibilidade com bancos brasileiros e equivalência web/mobile não verificadas | Nexo tem registros manuais e relatórios iniciais; automação de entrada e orçamento ausentes | Importação revisável reduz digitação sem assumir custo de Open Finance. Adiar múltiplas moedas e compartilhamento até demanda comprovada. [Fonte W1](https://budgetbakers.com/en/products/wallet/) |

## Padrões e implicações

**Verificado nas fontes:** planejamento por categoria e acompanhamento de gastos são recorrentes; importação e conexão bancária reduzem entrada manual em várias ofertas. **Inferência para o Nexo:** o maior espaço imediato está em transformar registros confiáveis em decisões simples, não em multiplicar gráficos. Não há pesquisa de usuários nesta auditoria para quantificar retenção, disposição a pagar ou frequência de uso.

**Hipótese de posicionamento a validar:** “controle pessoal brasileiro com lançamentos revisáveis e explicação clara do saldo”. O Fin pode reduzir esforço de entrada, desde que confirmação, atomicidade, repetição e correção sejam confiáveis. Não anunciar exclusividade de IA nem superioridade de segurança sem evidência comparativa.

## Oportunidades vinculadas ao backlog

| Oportunidade | Justificativa no Nexo | Validação antes de ampliar | Tarefas |
|---|---|---|---|
| Corrigir e localizar lançamentos | Hoje o caminho observado é criar/excluir; erro de digitação obriga retrabalho | Concluir correção de valor/categoria e localizar gasto em teste moderado | AUD-017 |
| Orçamento mensal por categoria | Conecta dados já existentes à intenção do README | Piloto observar criação, revisão e entendimento de disponível/comprometido | AUD-029 |
| Importação com prévia e deduplicação | Resolve esforço manual sem integração bancária inicial | Amostras sintéticas brasileiras; reimportar sem duplicar | AUD-030 |
| Fin transparente e seguro | Diferencial presente, mas execução pode ficar parcialmente persistida | Confirmar/repetir/falhar com efeito financeiro único e explicável | AUD-006, AUD-007, AUD-023 |
| Primeiros passos guiados | Onboarding atual informa, mas não leva à primeira ação | Usuário iniciante cadastrar conta e primeiro lançamento sem ajuda | AUD-019 |

## O que adiar

- Open Finance: iniciar apenas estudo de provedor, consentimento, cobertura, SLA e custo (AUD-032). A matriz não demonstra retorno econômico para este produto.
- Compartilhamento familiar: adiciona papéis, privacidade e conflitos; público atual é pessoa física individual.
- Investimentos, negociação, recomendação financeira personalizada e agregação de patrimônio complexo: fora do propósito comprovado.
- Aplicativos nativos paralelos: estabilizar o produto web responsivo e o fallback PWA primeiro.
- Automações que gravam sem confirmação: contrariam a identidade de revisão humana do Fin.

## Referências consultadas

Todas consultadas em 26/10/2026. M1, O1, E1, Y1 e W1 estão vinculadas diretamente às linhas da matriz. E1 apresenta atualização em 20/08/2026. Nenhuma captura dos aplicativos concorrentes foi produzida; as capturas em `evidencias/` pertencem exclusivamente ao Nexo local, com dados sintéticos. Não foram usados preços para estimar custos operacionais.
