import { test, expect } from '@playwright/test';

test.use({ baseURL: process.env.UX_BASE_URL ?? 'http://localhost:3012' });

async function mockApp(page, active = false) {
  await page.context().addCookies([{ name: 'nexo_access_token', value: 'FICTICIO', url: process.env.UX_BASE_URL ?? 'http://localhost:3012' }]);
  let state = { status: active ? 'active' : 'inactive', enabled: active, mappings: [], importedCount: 1, pendingCount: 1, defaultCategoryId: 1, defaultReference: null, lastSyncAt: null };
  const events = [{ id: 1, eventId: 'test-event', status: 'pending', merchant: 'Loja Teste', amount: '85.90', currency: 'BRL', occurredAt: '2026-11-28T16:30:00Z', cardReference: 'wallet', errorCode: 'mapping_missing', message: 'Vincule a referência.', transactionId: null, reviewRequired: true }];
  await page.route('**/api/**', async route => {
    const request = route.request();
    const url = new URL(request.url());
    const path = url.pathname;
    let body = {};
    if (path === '/api/auth/session') body = { user: { id: 1, name: 'Teste', email: 'test@example.com', theme_preference: 'dark', phone: null, ai_data_processing_consent: false } };
    else if (path === '/api/financial/accounts') body = [{ id: 1, name: 'Conta Teste', is_archived: false }];
    else if (path === '/api/financial/categories') body = [{ id: 1, name: 'Mercado', children: [] }];
    else if (path === '/api/financial/credit-cards') body = [];
    else if (path.endsWith('/apple-pay')) body = state;
    else if (path.endsWith('/apple-pay/token')) {
      if (request.method() === 'POST') { body = { token: 'CREDENCIAL_FICTICIA_TESTE' }; }
      else { state = { ...state, status: 'revoked', enabled: false }; body = { success: true }; }
    } else if (path.endsWith('/settings')) { state = { ...state, ...request.postDataJSON() }; body = state; }
    else if (path.includes('/mappings/')) { state = { ...state, mappings: [{ reference: 'wallet', accountId: 1, cardId: null }] }; body = { success: true }; }
    else if (path.endsWith('/events/1/retry')) { events[0] = { ...events[0], status: 'created', transactionId: 7 }; body = { success: true, status: 'created' }; }
    else if (path.endsWith('/events')) body = url.searchParams.get('status') === 'created' ? events.filter(e => e.status === 'created') : events;
    else if (path.includes('/proposals') || path === '/api/auth/sessions') body = [];
    else if (path.endsWith('/transactions')) body = [{ id: 7, account_id: 1, category_id: 1, type: 'expense', amount: '85.90', description: 'Loja Teste', occurred_on: '2026-11-28', origin: 'APPLE_PAY', merchant_original: 'Loja Teste', integration_event_id: 1, occurred_at: '2026-11-28T16:30:00Z' }];
    await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(body) });
  });
}

test('configuration, one-time credential, mappings, history, retries and revocation', async ({ page }) => {
  await mockApp(page);
  await page.goto('/configuracoes');
  const panel = page.getByRole('region', { name: 'Apple Pay' });
  await expect(panel.getByText('Inativa', { exact: true })).toBeVisible();
  await panel.getByRole('button', { name: 'Gerar token', exact: true }).click();
  await expect(panel.getByLabel('Token gerado')).toHaveValue('CREDENCIAL_FICTICIA_TESTE');
  await panel.getByRole('button', { name: 'Já salvei o token' }).click();
  await expect(panel.getByLabel('Token gerado')).toHaveCount(0);
  await panel.getByLabel('Referência na automação', { exact: true }).fill('wallet');
  await panel.getByLabel('Destino financeiro').selectOption('account:1');
  await panel.getByRole('button', { name: 'Salvar vínculo' }).click();
  await expect(panel.getByText('wallet → Conta Teste')).toBeVisible();
  await panel.getByRole('button', { name: 'Reprocessar' }).click();
  await expect(panel.getByRole('link', { name: 'Abrir lançamento #7' })).toBeVisible();
  await panel.getByLabel('Status do evento').selectOption('created');
  await expect(panel.getByText('Loja Teste', { exact: true })).toBeVisible();
  await panel.getByText('Como configurar no iPhone').click();
  await expect(panel.getByText(/não garante quais campos/i).first()).toBeVisible();
  page.once('dialog', dialog => dialog.accept());
  await panel.getByRole('button', { name: 'Revogar integração' }).click();
  await expect(panel.getByText('Revogada', { exact: true })).toBeVisible();
});

test('import origin, details and mobile layout', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await mockApp(page, true);
  await page.goto('/transacoes');
  await page.getByLabel('Origem dos lançamentos').selectOption('APPLE_PAY');
  await expect(page.getByText('Apple Pay', { exact: true }).last()).toBeVisible();
  await expect(page.getByText(/Evento #1/)).toBeVisible();
  await expect(page.getByRole('button', { name: 'Editar Loja Teste' })).toBeVisible();
  await page.goto('/configuracoes');
  await expect(page.getByRole('heading', { name: 'Apple Pay', exact: true })).toBeVisible();
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1);
  expect(overflow).toBe(false);
});
