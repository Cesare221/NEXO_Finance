# Prontidao LGPD Do Nexo

Status: `BLOCKED_PENDING_REAL_CONTROLLER_DATA`

Este inventario consolida os dados tecnicos ja conhecidos no produto e os dados legais que ainda precisam ser preenchidos antes de tratar dados reais em producao. Ele nao substitui revisao juridica.

## Gate De Publicacao

Execute a partir da raiz do repositorio:

```bash
python scripts/check_lgpd_readiness.py
```

O comando deve retornar `status=ok` antes de liberar ambiente publico com dados reais. Enquanto houver campos `PENDENTE`, o checklist executivo deve continuar aberto.

## Campos Obrigatorios Para Publicacao

| Campo | Status | Valor |
|------|--------|-------|
| CONTROLADOR_LEGAL_NAME | APROVADO | Cesar Augusto de Oliveira Alves Delmondes. |
| CONTROLADOR_TAX_ID | APROVADO | Doc sigiloso |
| CONTROLADOR_ADDRESS_OR_JURISDICTION | APROVADO | 74460030 |
| PRIVACY_CONTACT_CHANNEL | APROVADO | cesard.dev@gmail.com |
| DPO_OR_RESPONSIBLE_PERSON | APROVADO | Cesar Augusto de O. A. Delmondes. |
| PRODUCTION_WEB_DOMAIN | APROVADO | https://app.nexxofin.com.br/ |
| PRODUCTION_API_DOMAIN | APROVADO | https://api.nexxofin.com.br |
| SUBPROCESSOR_DPA_APPROVALS | APROVADO | DPAs/termos de Vercel, Railway, Resend, Sentry e Groq revisados e aceitos em 2026-08-26 por Cesar Augusto de O. A. Delmondes. Evidencias arquivadas em docs/legal-evidence/. |
| GROQ_ZERO_DATA_RETENTION_PROOF | APROVADO | Zero Data Retention habilitado no Groq Console em 2026-08-26 por Cesar Augusto de O. A. Delmondes. Evidencia arquivada em docs/legal-evidence/groq-zdr-2026-08-26. |
| INCIDENT_LEGAL_OWNER | APROVADO | Cesar Augusto de O. A. Delmondes sera responsavel por avaliar incidentes, acionar suporte juridico quando necessario e decidir comunicacao a ANPD e titulares. |
| DATA_RETENTION_LEGAL_APPROVAL | APROVADO | Politica de retencao em docs/DATA_RETENTION.md revisada e aprovada em 2026-08-26 por Cesar Augusto de O. A. Delmondes; revisar novamente antes de operacao comercial ampla. |
| DSAR_OPERATIONAL_PROCESS_OWNER | APROVADO | Cesar Augusto de O. A. Delmondes sera responsavel por operar pedidos de titulares recebidos pelo canal de privacidade, incluindo acesso, correcao, exportacao, exclusao, oposicao e revisao de retencao. |


## Inventario De Dados

| Categoria | Dados tratados | Finalidade | Base legal proposta | Retencao proposta |
|----------|----------------|------------|---------------------|-------------------|
| Identidade e conta | nome, e-mail, telefone, avatar, senha em hash, aceite de privacidade, consentimento de IA | cadastro, autenticacao, perfil e controle de acesso | execucao de contrato e consentimento para IA externa | enquanto a conta existir |
| Seguranca | sessoes, refresh token em fingerprint, tokens de verificacao/recuperacao, MFA TOTP criptografado, codigos de recuperacao em hash | proteger a conta, prevenir abuso e recuperar acesso | execucao de contrato e legitimo interesse | ate expiracao/revogacao; tokens expirados + 30 dias |
| Financeiro | contas, cartoes, categorias, transacoes, transferencias, parcelas, recorrencias e faturas | entregar organizacao financeira e historico do titular | execucao de contrato | enquanto a conta existir, salvo obrigacao legal |
| Auditoria do Fin | propostas, aprovacoes/rejeicoes, execucoes e eventos de acao | rastreabilidade de mudancas financeiras feitas com assistente | execucao de contrato, regular exercicio de direitos e legitimo interesse | enquanto a conta existir ou prazo legal aprovado |
| IA externa | mensagem do usuario e contexto financeiro minimo necessario, somente quando consentido | gerar resposta ou proposta do assistente Fin | consentimento especifico e revogavel | prompts/respostas nao devem ser registrados por padrao |
| E-mail transacional | e-mail, links de verificacao e recuperacao | verificar conta e recuperar acesso | execucao de contrato e seguranca | conforme expiracao dos tokens |
| Observabilidade | logs tecnicos, request IDs e eventos Sentry com scrub de dados sensiveis | diagnostico, disponibilidade e seguranca | legitimo interesse | 30 a 90 dias, conforme plano |

As bases legais acima sao propostas operacionais e precisam de validacao juridica antes da publicacao.

## Direitos Do Titular Implementados

- Correcao de perfil em Configuracoes.
- Revogacao de consentimento de IA externa em Configuracoes.
- Exportacao de dados em formato estruturado por `/auth/me/export`.
- Exclusao de conta confirmada por senha por `DELETE /auth/me`.
- Revogacao de sessoes ativas.

## Direitos Do Titular Pendentes De Operacao Humana

- Canal oficial para acesso, confirmacao de tratamento, oposicao, anonimizacao e revisao de retencao.
- Procedimento para negar, cumprir parcialmente ou adiar exclusao quando houver obrigacao legal.
- Registro minimo de atendimento sem reter dados pessoais desnecessarios.
- Responsavel por comunicar resultado ao titular dentro do prazo aplicavel.

## Subprocessadores Planejados

| Subprocessador | Papel | Dados possiveis | Status |
|----------------|-------|-----------------|--------|
| Vercel | hospedagem do frontend e edge/CDN | IP, metadados de requisicao, cookies tecnicos | PENDENTE_DPA |
| Railway | API, Postgres, Redis, logs e backups | dados de conta, financeiros, sessoes e logs tecnicos | PENDENTE_DPA |
| Resend | e-mail transacional | e-mail e conteudo de verificacao/recuperacao | PENDENTE_DPA |
| Sentry | monitoramento de erros | eventos tecnicos com scrub; sem conteudo financeiro por desenho | PENDENTE_DPA |
| Groq | IA externa opcional | mensagem e contexto minimo quando o usuario consentir | PENDENTE_DPA_ZDR |
| GitHub | codigo, CI e secrets do projeto | segredos operacionais e metadados de deploy, sem banco de producao | PENDENTE_REVISAO |

## Referencias Oficiais Consultadas

- ANPD - Perguntas frequentes sobre LGPD: https://www.gov.br/anpd/pt-br/acesso-a-informacao/perguntas-frequentes
- ANPD - Resolucao CD/ANPD no 2/2022: https://www.gov.br/anpd/pt-br/acesso-a-informacao/institucional/atos-normativos/regulamentacoes_anpd/resolucao-cd-anpd-no-2-de-27-de-janeiro-de-2022
- ANPD - Comunicacao de Incidente de Seguranca: https://www.gov.br/anpd/pt-br/canais_atendimento/agente-de-tratamento/comunicado-de-incidente-de-seguranca-cis
