# Melhorias recomendadas — Nexo Finance

Encerramento documental: **27/10/2026**. Coleta e referências datadas de 26/10/2026.

Data: **26/10/2026**. Este documento recomenda trabalho futuro; nenhuma correção foi aplicada. As 33 tarefas, evidências, dependências e critérios completos estão no [backlog](BACKLOG_PRIORIZADO.md). O diagnóstico está na [auditoria geral](AUDITORIA_GERAL.md).

## Decisão principal

Preservar Next.js/React + FastAPI/SQLAlchemy e a identidade Nexo/Fin. A arquitetura já oferece fronteiras úteis, autenticação consistente em vários pontos, domínio financeiro implementado e testes relevantes. O problema imediato é garantir que alterações financeiras mantenham seus invariantes e que os controles de segurança cumpram a expectativa da interface.

Não ampliar a aquisição de usuários com dados reais antes de tratar P0 e os riscos de segurança/integridade P1. Isso é uma recomendação de liberação baseada nos achados, não uma declaração de que houve incidente ou acesso indevido em produção.

## Dez melhores relações entre impacto e esforço

Seleção qualitativa: impacto direto no uso, evidência disponível e poucos componentes afetados. Não é ranking matemático nem substitui a precedência dos demais P0/P1. Duração em dias de uma pessoa; premissas no backlog.

| Ordem | Tarefa | Ação | Impacto usuário / negócio | Esforço | Risco e dependências |
|---|---|---|---|---|---|
| 1 | AUD-001 | Bloquear exclusão genérica de movimentos vinculados, depois estorno consistente | Muito alto / muito alto: protege saldo | 3–5; contenção inicial menor | Alto no histórico; sem dependência |
| 2 | AUD-004 | Impedir reinscrição de MFA que desativa proteção | Alto / alto | 2–3 | Médio: recuperação legítima precisa continuar |
| 3 | AUD-008 | Distribuir centavos corretamente | Alto / alto | 1–2 | Baixo, regra de parcelas zero explícita |
| 4 | AUD-009 | Usar o mesmo período no gráfico e indicadores | Alto / alto | 1–2 | Baixo, testar fronteiras de data |
| 5 | AUD-003 | Corrigir residual de fatura paga com nova compra | Alto / alto | 2–3 | Médio; AUD-001 |
| 6 | AUD-014 | Unificar versão publicada e aceite da política | Médio / alto | 0,5–1 | Baixo técnico; avaliação jurídica separada |
| 7 | AUD-011 | Bloquear regressões de dependências no CI | Indireto alto / alto | 1–2 | Baixo; AUD-002 primeiro |
| 8 | AUD-020 | Distinguir erro e vazio nos cartões | Alto / médio | 1–2 | Baixo; sem dependência |
| 9 | AUD-019 | Adicionar ações aos primeiros passos | Alto / médio | 1–2 | Baixo; AUD-013 |
| 10 | AUD-023 | Corrigir mensagens de confirmação e escapes literais | Médio / médio | 0,5–1 | Baixo; estado final depende de AUD-006 |

AUD-002 exige atenção imediata mesmo fora desse ranking: compatibilidade e aplicabilidade dos advisories impedem prometer esforço mínimo. AUD-005/006/007/010 também não devem ser adiados em favor de refinamentos rápidos.

## Correções obrigatórias antes de expandir funcionalidades

- **Integridade:** exclusão de agregados, faturas, confirmação do Fin, idempotência, centavos e filtros temporais (AUD-001/003/006/007/008/009). Testes que passam hoje não cobrem todos os cenários reproduzidos.
- **Segurança e privacidade:** dependências, MFA, acesso após revogação, sanitização de telemetria e versão de aceite (AUD-002/004/005/010/014). As reproduções foram locais e sintéticas; transmissão externa e exploração em produção não foram executadas.
- **Regressão:** gates do CI e testes comportamentais (AUD-011/012). SQLite não substitui ensaio de concorrência PostgreSQL.
- **Confiabilidade percebida:** hierarquia mobile, erros distinguíveis, gráfico legível, diálogo acessível e fallback offline (AUD-013/020/021/022/033).

## Melhorias estruturais com escopo controlado

**Unidade de trabalho financeira.** Fazer o serviço externo controlar a transação e manter funções internas reutilizáveis sem commits implícitos. Aplicar primeiro aos caminhos afetados; não introduzir microserviços, mensageria ou uma nova camada genérica de abstração sem necessidade. AUD-006/007 sustentam essa decisão.

**Consulta e escala.** Paginar histórico e agregar no banco antes de adicionar cache distribuído. Medir consultas e latência com dados sintéticos maiores. Índices devem responder a planos de execução e padrões reais; “indexar tudo” aumenta custo de escrita e manutenção (AUD-016).

**Frontend.** Consolidar tokens, remover conflitos de estilos e separar componentes grandes gradualmente, protegendo a marca atual. Os protótipos de score sem consumidores não são evidência de scores fictícios no produto ativo. Confirmar referências antes de qualquer remoção (AUD-028).

**Operação.** Comprovar revisão servida, fixar versões de ferramentas e ensaiar recuperação em ambiente descartável. Manter eventos técnicos mínimos com request_id e alertas acionáveis, sem registrar conversas/valores financeiros por conveniência (AUD-010/027).

## Novas funcionalidades justificadas

| Recurso | Necessidade específica | Corte inicial | Sinal de sucesso | Condição para começar |
|---|---|---|---|---|
| Edição e filtros (AUD-017) | Corrigir erro hoje exige exclusão/recriação; backend já filtra | Movimentos comuns; período/conta/categoria/tipo | Tarefa de correção/localização concluída sem ajuda | Integridade e paginação |
| Transferências, parcelas e recorrência na UI (AUD-018) | Backend já modela, usuário não tem caminho completo | Transferência primeiro; depois parcelas e confirmação manual | Jornada E2E com conservação de saldo e retry seguro | P1 financeiro resolvido |
| Orçamento mensal (AUD-029) | Converte dados existentes em planejamento prometido no README | Limite por categoria, realizado e disponível; alerta interno | Piloto compreende valores e revisita planejamento | Base confiável e validação de cálculo do cartão |
| CSV com prévia (AUD-030) | Reduz custo de entrada e migração de histórico | Um formato documentado, mapeamento, rejeições e dedup | Reimportação sem duplicação; usuário entende prévia | Regras de integridade e edição |
| Metas (AUD-031) | Pode apoiar poupança sem alterar saldo | Valor/data/progresso, sem movimentação implícita | Demanda e compreensão validadas no piloto | Orçamento adotado; decisão posterior |

As hipóteses de adoção não foram testadas com clientes. Definir métricas e limiares do piloto antes de construir; não inventar ganhos de conversão ou receita.

## Diferenciação plausível

Um assistente que explica conta, categoria, data, valor e efeito no saldo **antes** de confirmar, permite correção e demonstra resultado único pode ser valioso. Isso exige AUD-006/007/023. A presença de agentes em concorrentes impede sustentar “IA exclusiva” como posicionamento. Outra oportunidade é tratar com cuidado particularidades brasileiras: datas, centavos, compras parceladas, faturas e CSV com vírgula decimal. São hipóteses vinculadas ao domínio observado, não resultados de pesquisa de mercado quantitativa.

## Adiar ou evitar

| Decisão | Motivo | Quando reconsiderar |
|---|---|---|
| Reescrita completa / microserviços | Não resolve invariantes por si só; aumenta operações e coordenação | Limites medidos e independência de domínio justificarem |
| Open Finance imediato | Fornecedor, consentimento, dedup e SLA ampliam custo e risco | Estudo AUD-032 com preços e demanda reais |
| Escritas financeiras autônomas do Fin | Contraria revisão humana e amplifica duplicidade | Não recomendadas no propósito atual |
| Nova IA mais complexa antes de correções | O problema reproduzido está na execução/persistência, não na escolha do modelo | Avaliações demonstrarem limitação sem solução simples |
| App nativo em duas plataformas | Duplica manutenção antes de estabilizar web/PWA | Necessidade de plataforma e retenção medidas |
| Investimentos/trading ou recomendações personalizadas | Domínio, responsabilidade e riscos distintos | Novo objetivo de produto explicitamente aprovado |
| Compartilhamento familiar/múltiplos papéis | Exige autorização mais complexa fora do recorte individual | Demanda comprovada e modelo de privacidade definido |
| Cache de toda resposta/finanças offline | Pode expor informação ou servir saldo desatualizado | Caso de uso validado e desenho de segurança/sincronização |
| Scores financeiros fictícios | Aumentam aparência de precisão sem fundamento | Método explicável, dados suficientes e validação com usuários |

## Custos e dependências

As correções usam a stack existente; não há base para orçamento monetário sem custos de pessoal, volume e faturas. Testes PostgreSQL, retenção de evidências e monitoramento podem consumir CI/armazenamento adicional, ainda não estimável. Orçamento e CSV não exigem fornecedor externo no corte proposto. Open Finance e expansão de IA demandam cotação e limites de consumo antes de aprovação. Aprovação desta auditoria não autoriza contratação, migração ou implementação.
