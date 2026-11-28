import { cookies } from 'next/headers';
import { NextResponse } from 'next/server';
import { ACCESS_COOKIE, REFRESH_COOKIE, setAuthCookies, clearAuthCookies } from '@/lib/auth-cookies';
import { authenticatedBackendRequest, backendRequest, publicAuthError, validateRequestOrigin } from '@/lib/auth-server';

const headers = { 'Cache-Control': 'no-store' };
type Context = { params: Promise<{ path?: string[] }> };

async function handle(request: Request, context: Context) {
  const path = (await context.params).path ?? [];
  const suffix = path.join('/');
  const method = request.method;
  const external = method === 'POST' && ['transactions', 'test'].includes(suffix);
  const allowed = external ||
    (method === 'GET' && ['', 'events'].includes(suffix)) ||
    (['POST', 'DELETE'].includes(method) && suffix === 'token') ||
    (method === 'PUT' && suffix === 'settings') ||
    (['PUT', 'DELETE'].includes(method) && /^mappings\/[a-zA-Z0-9_-]{1,80}$/.test(suffix)) ||
    (method === 'POST' && /^events\/\d+\/retry$/.test(suffix)) ||
    (method === 'PATCH' && /^transactions\/\d+$/.test(suffix));
  if (!allowed) return NextResponse.json({ detail: 'Rota não encontrada.' }, { status: 404, headers });
  if (!external && !validateRequestOrigin(request)) {
    return NextResponse.json({ detail: 'Origem da solicitação inválida.' }, { status: 403, headers });
  }
  try {
    const text = ['GET', 'DELETE'].includes(method) ? undefined : await request.text();
    if (text && new TextEncoder().encode(text).length > 16_384) {
      return NextResponse.json({ detail: 'Solicitação muito grande.' }, { status: 413, headers });
    }
    const query = new URLSearchParams();
    if (suffix === 'events') for (const key of ['status', 'cardReference', 'startDate', 'endDate', 'limit', 'offset']) {
      const value = new URL(request.url).searchParams.get(key);
      if (value) query.set(key, value);
    }
    const backendPath = `/integrations/apple-pay${suffix ? `/${suffix}` : ''}${query.size ? `?${query}` : ''}`;
    if (external) {
      // Never substitute a browser's session cookie for the scoped integration token.
      const authorization = request.headers.get('authorization');
      if (!authorization) return NextResponse.json({ detail: 'Token de integração obrigatório.' }, { status: 401, headers });
      let status = 200;
      const data = await backendRequest(backendPath, { method, body: text, headers: { Authorization: authorization } }, response => { status = response.status; });
      return NextResponse.json(data, { status, headers });
    }
    const store = await cookies();
    const { data, tokens, status } = await authenticatedBackendRequest(backendPath, { method, body: text }, store.get(ACCESS_COOKIE)?.value, store.get(REFRESH_COOKIE)?.value);
    const response = NextResponse.json(data, { status, headers });
    if (tokens) setAuthCookies(response, tokens);
    return response;
  } catch (error) {
    const { status, message, retryAfter } = publicAuthError(error);
    const response = NextResponse.json({ detail: message }, { status, headers });
    if (retryAfter) response.headers.set('Retry-After', retryAfter);
    if (!external && status === 401) clearAuthCookies(response);
    return response;
  }
}

export { handle as GET, handle as POST, handle as PUT, handle as DELETE, handle as PATCH };
