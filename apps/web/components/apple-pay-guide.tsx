export function ApplePayGuide({ endpoint }: { endpoint: string }) {
  return <details className="apple-pay-guide">
    <summary>Como configurar no iPhone</summary>
    <p>A Apple documenta o gatilho de transação ao aproximar um cartão selecionado, mas não garante quais campos são entregues. A configuração automática depende de conferir a entrada no seu iPhone e cartão. O evento não confirma liquidação bancária.</p>
    <ol>
      <li>Cadastre a conta ou cartão no Nexo. Crie uma referência, como <code>itau-credito</code>, e salve o vínculo abaixo. Escolha uma categoria para revisão.</li>
      <li>Gere o token, guarde-o de forma privada e ative a integração. Ele só aparece nesta geração.</li>
      <li>No Atalhos, crie uma automação pessoal com o gatilho Transação da Wallet. Selecione o cartão usado no iPhone. Os menus variam entre versões do iOS.</li>
      <li>Configure a execução imediata, se disponível. Em versões recentes, confira também a permissão de execução com o aparelho bloqueado.</li>
      <li>Inspecione a entrada recebida numa compra de teste: confira se há valor real, moeda, estabelecimento e horário. Os nomes dessas propriedades não foram verificados neste aparelho. Se o valor não estiver disponível, pare: não substitua por zero ou valor fixo. O estabelecimento pode ser omitido, ficando para revisão.</li>
      <li>Monte o JSON do exemplo com os campos reais disponíveis. Use a referência cadastrada como texto fixo. Para <code>eventId</code>, gere um UUID antes do primeiro envio; mantenha o mesmo UUID e corpo em qualquer reenvio. Se o iOS não oferecer horário da compra, use o horário da automação e registre essa limitação na sua validação.</li>
      <li>Adicione <strong>Obter Conteúdo do URL</strong> (Get Contents of URL), método POST, corpo JSON. URL: <code>{endpoint || 'copie a URL acima'}</code>. Cabeçalhos: <code>Authorization: Bearer SEU_TOKEN_PRIVADO</code> e <code>Content-Type: application/json</code>. Não compartilhe o atalho com o token preenchido.</li>
      <li>Primeiro envie apenas <code>{'{"cardReference":"sua-referencia"}'}</code> para <code>{endpoint.replace(/transactions$/, 'test') || 'a URL /test'}</code>. A resposta <code>status: test</code> verifica token, vínculo e categoria sem criar despesa.</li>
      <li>Para a importação real, volte à URL de transações e use o corpo completo. Confira <code>success</code> e <code>status</code> na resposta. <code>pending</code> precisa de correção no Nexo e reprocessamento; falha de rede exige reenvio do corpo original.</li>
      <li>Faça uma compra real por aproximação com o iPhone e confirme no histórico e na fatura ou saldo. Essa validação permanece pendente até ser feita por você.</li>
    </ol>
    <pre>{JSON.stringify({ eventId: '550e8400-e29b-41d4-a716-446655440000', amount: '85.90', currency: 'BRL', merchant: 'Estabelecimento de exemplo', cardReference: 'itau-credito', occurredAt: '2026-11-28T13:30:00-03:00', source: 'apple_pay' }, null, 2)}</pre>
    <p>O exemplo é fictício. Não use seus valores fixos em uma automação real. Esta versão aceita apenas BRL, sem presumir a moeda de uma compra internacional. A automação pessoal exige configuração manual. Não há instalação automática, fila offline validada, captura de Pix, cartão físico ou Apple Watch.</p>
    <p>Uma fila local de reenvio exigiria armazenar dados financeiros e validar execução em segundo plano no iOS; ela não foi incluída. Sem internet, o Nexo pode não receber o evento. Uma falha de sincronização não interfere no pagamento Apple Pay. Execuções independentes com UUIDs diferentes podem gerar lançamentos semelhantes, que serão sinalizados para revisão.</p>
    <p>Referências: <a href="https://support.apple.com/en-ie/guide/shortcuts/apd65c67538a/ios" target="_blank" rel="noreferrer">Gatilho de transação</a>, <a href="https://support.apple.com/en-om/guide/shortcuts/apdfbdbd7123/10.0/ios/27" target="_blank" rel="noreferrer">Execução automática</a>, <a href="https://support.apple.com/en-lamr/guide/shortcuts/apd58d46713f/ios" target="_blank" rel="noreferrer">Requisição HTTP e JSON</a>.</p>
  </details>;
}
