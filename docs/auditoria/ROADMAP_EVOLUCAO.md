# Roadmap de evolução — Nexo Finance

Encerramento documental: **27/10/2026**. Coleta e referências datadas de 26/10/2026.

Planejado em **26/10/2026**, com base no snapshot auditado e no [backlog de 33 tarefas](BACKLOG_PRIORIZADO.md). Nenhuma implementação realizada. A sequência preserva o propósito de finanças pessoais no Brasil e revisão humana do Fin.

## Premissas e capacidade

Uma pessoa de engenharia experiente, apoio pontual de produto/QA e responsável por privacidade. Dias do backlog incluem teste focal e revisão, mas não filas externas; considerar cerca de 5 horas produtivas/dia e incerteza de±50%. As faixas abaixo são **semanas de trabalho**, não datas prometidas. Testes e mudanças relacionadas se sobrepõem, por isso a soma bruta dos itens não é um prazo contratual. Validação PostgreSQL futura usa infraestrutura descartável autorizada; esta auditoria não executou migrações.

## Fase 1 — Segurança, estabilidade e correções críticas

**Objetivo:** tornar o núcleo confiável antes de ampliar uso com dados reais.

**Sequência:**

1. AUD-001 e AUD-002: conter exclusões inconsistentes e triar/atualizar dependências críticas. Registrar diagnóstico de dados existentes por consulta; qualquer reparação posterior exige plano específico e backup verificado.
2. AUD-004/005/010/014: MFA, revogação, scrub e versão da política. AUD-011 entra após atualizar dependências para impedir regressão.
3. AUD-003/008/009: fatura residual, centavos e períodos; depois AUD-006/007: unidade de trabalho e idempotência/concorrência.
4. AUD-012 acompanha todas as correções e conclui matriz comportamental. Antecipar de AUD-024 a validação do prazo de retenção necessária a AUD-015; os demais entregáveis operacionais de AUD-024 permanecem na fase 2. AUD-015 corrige o cutoff sem antecipar expurgos reais.

**Esforço indicativo:** 5–8 semanas para uma pessoa, sujeito à abrangência de histórico inconsistente e compatibilidade das atualizações. Contenção dos dois P0 vem primeiro, sem esperar todos os testes adicionais da fase.

**Condição de conclusão:** invariantes financeiros reproduzidos passam em regressão; transações concorrentes são exercitadas em PostgreSQL; logout/MFA cumprem contrato; nenhum alerta crítico/alto aplicável sem mitigação/exceção com prazo; build, jornadas web existentes e contratos API de transferência passam; E2E web de edição entra com AUD-017 e de transferências/parcelas/recorrências com AUD-018; nenhuma telemetria sintética sensível atravessa scrub. Para lançamento público, conciliar também pendências operacionais/jurídicas de AUD-024/027, mesmo que o acabamento desses itens esteja na fase 2.

**Não concluir apenas porque:** 274 testes antigos passaram, a política tem página pública ou um scanner voltou verde.

## Fase 2 — Estrutura, experiência do usuário e operação

**Objetivo:** tornar uso cotidiano e manutenção previsíveis.

**Sequência:**

1. AUD-013/019/020/021/022/023: hierarquia mobile, primeiros passos, estados, acessibilidade, gráfico e mensagens. Preservar marca e temas. Corrigir AUD-033 com contexto limpo e diagnóstico do fallback.
2. AUD-016/025/026: paginação/agregação, concorrência de refresh e limites no perímetro; medir antes de introduzir cache.
3. AUD-017: edição e filtros, sobre integridade já protegida e paginação definida.
4. AUD-024/027: checklist consistente, direitos, release comprovado, drill e operação. Definir responsáveis e prazos reais; não confundir documento com evidência executada.
5. AUD-028: reduzir CSS conflitante e protótipos sem uso após estabelecer proteção visual/comportamental.

**Esforço indicativo:** 5–8 semanas. Algumas correções visuais curtas podem ocorrer durante a fase 1 se houver capacidade separada; não deslocar segurança/integridade para entregar estética.

**Condição de conclusão:** fluxos críticos em 1440/768/390 px e zoom 200%; teclado e leitor de tela nas jornadas essenciais; erro não simula saldo zero;3 testes PWA passam; histórico grande paginado e consultas medidas; rotação concorrente não expulsa sessão legítima; checklist e recuperação têm evidências; processo de direitos foi simulado com dados sintéticos.

## Fase 3 — Novas funcionalidades estratégicas

**Objetivo:** ampliar utilidade diária com capacidades que aproveitam a base existente.

**Sequência:**

1. AUD-018 em incrementos: transferência → parcelas → confirmação de recorrência. Cada incremento só libera após testes de seu agregado; nenhuma automação financeira silenciosa.
2. AUD-029: piloto de orçamento mensal por categoria. Definir antes critérios de compreensão/adoção; revisar tratamento de compras e pagamentos para não duplicar gasto.
3. AUD-030: CSV com prévia, rejeições e deduplicação; exportação operacional segura. Começar por formato documentado e expandir por demanda.

**Esforço indicativo:** 4–7 semanas mais janela de observação do piloto. Não construir os três módulos simultaneamente com uma pessoa. Se orçamento não demonstrar utilidade, ajustar ou interromper expansão; a matriz competitiva não é autorização automática de escopo.

**Condição de conclusão:** usuário conclui jornadas sem suporte; saldo permanece consistente; repetição não duplica; orçamento é compreendido; importação é reversível/revisável antes de gravar; indicadores do piloto definidos previamente e resultados registrados sem inventar metas de mercado.

## Fase 4 — Otimizações, diferenciação e escalabilidade

**Objetivo:** evoluir conforme evidência de uso e capacidade, evitando custos prematuros.

**Sequência:**

1. Validar AUD-031 com quem já usa orçamento: metas simples e explicáveis, sem mover dinheiro implicitamente.
2. AUD-032: estudo de Open Finance após observar limitações do CSV. Comparar custo por usuário ativo, bancos, disponibilidade, consentimento, DPA e reconciliação. Decisão go/no-go explícita; estudo não inclui contratação.
3. Reavaliar resultados de AUD-016/027: gargalos medidos, alertas, restauração e consumo. Escalar a implantação atual antes de considerar novos serviços. Melhorar explicação da proposta e do resultado do Fin dentro dos contratos de AUD-006/023.

**Esforço indicativo:** 1–2 semanas para pesquisa/protótipo dos itens P3; implementação de Open Finance e custos de operação **não estimáveis** sem fornecedor, demanda e SLA. Otimização contínua depende de medições; não prometer capacidade produtiva com benchmark local.

**Condição de conclusão:** decisões documentadas com evidência, custos e responsáveis; itens sem retorno permanecem adiados. Não há obrigação de implementar todas as ideias.

## Dependências centrais

```mermaid
flowchart TD
  A[Integridade e dependências:001/002] --> B[Faturas e execução:003/006/007/008/009]
  S[MFA, sessões e privacidade:004/005/010/014] --> T[Testes e gates:011/012]
  B --> T
  T --> J[Jornadas confiáveis e operação: fase 2]
  J --> F[Transferências, parcelas e recorrência:018]
  J --> O[Orçamento piloto:029]
  J --> C[CSV revisável:030]
  O --> M[Metas:031]
  C --> V[Viabilidade Open Finance:032]
```

O diagrama agrupa dependências; os critérios e relações específicas do backlog prevalecem. Segurança e privacidade continuam como requisitos de todas as fases, não etapas que deixam de existir após conclusão.
