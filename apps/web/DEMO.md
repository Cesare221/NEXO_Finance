# Demonstração pública

Acesse `/demo` (ou `/demo/dashboard`) sem autenticação. No desenvolvimento:

Demonstração publicada: https://app.nexxofin.com.br/demo (verificada em 04/11/2026).

```powershell
cd apps/web
npm run dev
```

Abra http://localhost:3000/demo. Para validar uma compilação, execute `npm run build` e `npm start` nesta mesma pasta. Não precisa iniciar a API, configurar uma conta ou executar seeds.

O menu reutiliza painel, contas, cartões, categorias e transações existentes. Permite criar/editar/arquivar contas, cartões e categorias; criar/editar/excluir receitas e despesas; consultar saldos e selecionar períodos. Edição de transações é exibida apenas na demonstração. “Restaurar exemplos” apaga as alterações locais e usa datas atuais.

O estado fictício fica na chave `nexo-public-demo-v1` do sessionStorage, isolado por sessão de navegador/aba e mantido durante recarregamentos. Se o armazenamento estiver bloqueado, funciona em memória até recarregar. Uma aba duplicada pode receber uma cópia inicial dos dados da aba original (comportamento do navegador); as alterações seguintes são independentes. Use contextos separados para verificar isolamento.

IA, mensagens, compras no cartão, pagamento de faturas, perfil e administração não são simulados: ações retornam indisponibilidade explícita. Não há faturas de exemplo, pois o modo não registra compras. A troca de tema é local. Sentry é desativado na entrada demo e descarta eventos/transações durante a navegação demo; CSP restringe conexões a mesma origem. O service worker existente não armazena respostas de API.

O transporte é selecionado exclusivamente pelo caminho `/demo` e intercepta somente as chamadas explicitamente importadas pelos componentes. Operações desconhecidas falham sem cair na rede. Middleware, autenticação de produção e APIs permanecem protegidos. Nenhum cookie de autenticação é criado ou removido pela demo.

Verificações:

```powershell
node tests/demo.mjs
npm test
npm run build
```

O teste específico cobre isolamento, persistência, CRUD, recomposição de saldos, datas, hierarquia de categorias, reset, bloqueio de operações externas/desconhecidas e zero chamadas de rede na demo. A publicação foi feita pelos arquivos locais; os commits e o envio ao GitHub ainda precisam ser realizados antes de uma próxima publicação a partir do Git.
