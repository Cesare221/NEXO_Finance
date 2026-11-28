# Registro de evidências

Coleta em 26/10/2026, exclusivamente no repositório local. Relatórios em `../`. Dados de execução são sintéticos. Nenhum token, senha ou identificador de pessoa real deve ser incluído; valores de autenticação nos harnesses são descartáveis e locais.

## Artefatos

| Grupo | Arquivos | Interpretação |
|---|---|---|
| Snapshot | `baseline.json`, `inventory.json`, `preservacao-final.json` | Revisão, estado preexistente, hashes, inventário e comparação final |
| API | `isolated_checks.py`, `api-tests.log`, `api-tests.xml` |274 casos seguros passaram; migrações excluídas |
| Reproduções | `reproduce_findings.py`, `reproductions.json`, `additional_probes.py`, `additional-probes.json`, `privacy_probes.cjs`, `privacy-probes.json` | Provas isoladas de invariantes e sanitização; código de saída0 só indica coleta concluída |
| Frontend | `typecheck.log`, `web-smoke.log`, `build.log`, `ux-pwa.log`, `playwright/` | Build/tipagem/smoke estático passam; UX/PWA1 passou e 2 falharam |
| Dependências | `npm-audit.json`, `npm-audit.stderr.log`, `pip-audit.json` | Consulta pública em 26/10/2026; sem instalar/atualizar pacotes |
| Governança | `lgpd-readiness.json` | Checker documental retornaok; não é avaliação jurídica |
| Preview | `local_preview.py`, `web_preview.cjs` | Launchers usados, bancos em RAM e integrações desativadas |
| Visual | `01-*.jpg` a `14-*.jpg` | Capturas revisadas e indexadas na auditoria geral |
| Backlog | `gerar_backlog.py`, `backlog.json` | Fonte estruturada das33 tarefas; gerador escreve somente documentação neste diretório/pai |
| Encerramento | `revisao-final.md`, `validacao-documentos.json`, `resumo-executivo.txt` | Revisão, validação dos relatórios e resumo apresentado no terminal |

## Comandos e ambiente

Comandos relativos à raiz, salvo indicação. Usado `apps/api/.venv/Scripts/python.exe`, não instalação global nem `uv sync`. Sem migração Alembic, Docker build, restore de banco existente ou smoke contra produção. Os testes de scripts de produção usam mocks inspecionados; nomes de testes não indicam acesso real.

```text
apps/api/.venv/Scripts/python.exe docs/auditoria/evidencias/isolated_checks.py tests
apps/api/.venv/Scripts/python.exe docs/auditoria/evidencias/reproduce_findings.py
apps/api/.venv/Scripts/python.exe docs/auditoria/evidencias/additional_probes.py
node docs/auditoria/evidencias/privacy_probes.cjs

# Em apps/web, com DSNs e telemetria externa desativados:
node node_modules/typescript/bin/tsc --noEmit --incremental false
node tests/smoke.mjs
node node_modules/next/dist/bin/next build
npm audit --json --ignore-scripts

# Em apps/web, UX_BASE_URL=http://127.0.0.1:3017:
node node_modules/@playwright/test/cli.js test tests/ux-pwa.spec.mjs --browser=chromium --output=../../docs/auditoria/evidencias/playwright --reporter=line

# Python da venv; saída escrita em docs/auditoria/evidencias:
python -m pip_audit --local --progress-spinner off -f json -o pip-audit.json
python scripts/check_lgpd_readiness.py
powershell -File scripts/check-secrets.ps1
```

Os comandos acima documentam a execução; não são instrução para rodar contra ambiente real. Os harnesses forçam ambiente de teste, credenciais sintéticas, banco isolado e providers desativados antes de importar aplicação. A suíte ignora `test_identity_migration.py` e desmarca `test_alembic_migration_round_trips_sqlite_schema_and_dataset_ownership`. Não houve autorização para executar migrações, mesmo em teste.

Preview: API em 127.0.0.1:8017 e web em 127.0.0.1:3017. A serialização de requests no launcher visual resolve a limitação de conexão única SQLite do harness; não é proposta de configuração produtiva. O resultado de concorrência do PostgreSQL continua não avaliado. A segunda captura de login mobile substituiu uma captura inicial feita durante redimensionamento; a imagem final foi reaberta e conferida.

## Limitações e decisões de execução

- Distill indisponível por módulo ausente; saídas diretas foram usadas quando pequenas ou necessárias à evidência literal. Nenhuma instalação realizada.
- Nenhum segredo de ambiente real foi necessário. Scanners de dependência consultaram bases públicas; providers de finanças, e-mail e IA não foram acionados.
- Testes não cobrem migrations, concorrência PostgreSQL, desempenho produtivo, entrega de e-mail, Groq real, backups reais, cloud IAM ou cumprimento jurídico.
- Screenshots não certificam contraste, leitor de tela ou zoom. Matriz visual é amostral, descrita por tela/viewport; estados não visitados permanecem inspecionados apenas pelo código.
- Scripts do harness, logs e JSONs são evidências auxiliares, não novos testes integrados ao produto. Não foram adicionados ao CI nem aos manifests.
- A regra de revisão final da skill `superpowers:executing-plans` foi aplicada aos documentos. Regras de implementação/commit dessa skill não se aplicam porque o usuário limitou esta etapa a auditoria. Nenhuma correção recomendada foi executada.
- Caches de build/teste ignorados podem ser regenerados pelas ferramentas. Preservação de arquivos preexistentes versionados/não ignorados é verificada por hashes, sem apagar caches de terceiros.

## Fontes externas

Fontes oficiais, data e qualificações estão em `../ANALISE_CONCORRENTES.md` e `../AUDITORIA_GERAL.md`. Não foram copiadas páginas integrais de terceiros para esta pasta. A pesquisa comparativa documenta o que é anunciado, não resultados de testes de produtos concorrentes.
