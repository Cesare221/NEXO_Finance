"use client";

import { FormEvent, useCallback, useEffect, useRef, useState } from 'react';
import { WalletCards } from 'lucide-react';
import { clientFetch as fetch, isDemoPath } from '@/lib/client-fetch';
import type { FinancialAccount, FinancialCategory, FinancialCreditCard } from '@/lib/financial-types';
import { ApplePayGuide } from './apple-pay-guide';
import './apple-pay.css';

type Mapping = { reference: string; accountId: number | null; cardId: number | null };
type State = { status: string; enabled: boolean; hasCredential?: boolean; importedCount: number; pendingCount: number; lastSyncAt: string | null; lastUsedAt?: string | null; expiresAt?: string | null; defaultCategoryId: number | null; defaultReference: string | null; mappings: Mapping[] };
type Event = { id: number; eventId: string; status: string; merchant: string | null; amount: string; currency: string; occurredAt: string; receivedAt?: string; cardReference: string | null; destination?: string; category?: string; transactionId: number | null; errorCode: string | null; message: string; reviewRequired: boolean; deleted?: boolean };
const API = '/api/integrations/apple-pay';
const labels: Record<string, string> = { active: 'Ativa', inactive: 'Inativa', expired: 'Expirada', revoked: 'Revogada', created: 'Registrada', pending: 'Pendente', failed: 'Falha' };
const date = (value?: string | null) => value ? new Date(value).toLocaleString('pt-BR') : 'Ainda não utilizada';
function flatten(nodes: FinancialCategory[]): FinancialCategory[] { return nodes.flatMap(n => [n, ...flatten(n.children ?? [])]); }

async function request<T>(path: string, method = 'GET', body?: unknown): Promise<T> {
  const response = await fetch(path, { method, cache: 'no-store', headers: { 'Content-Type': 'application/json' }, body: body === undefined ? undefined : JSON.stringify(body) });
  const data = await response.json();
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Não foi possível concluir a operação.');
  return data;
}

export function ApplePaySettings() {
  const [state, setState] = useState<State | null>(null);
  const [accounts, setAccounts] = useState<FinancialAccount[]>([]);
  const [cards, setCards] = useState<FinancialCreditCard[]>([]);
  const [categories, setCategories] = useState<FinancialCategory[]>([]);
  const [events, setEvents] = useState<Event[]>([]);
  const [token, setToken] = useState('');
  const [expiry, setExpiry] = useState('90');
  const [endpoint, setEndpoint] = useState('');
  const [reference, setReference] = useState('');
  const [target, setTarget] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [demo, setDemo] = useState(false);
  const [filters, setFilters] = useState({ status: '', cardReference: '', startDate: '', endDate: '' });
  const [offset, setOffset] = useState(0);
  const eventsRequestId = useRef(0);

  const reload = useCallback(async () => { setState(await request<State>(API)); }, []);
  const reloadEvents = useCallback(async () => {
    const requestId = ++eventsRequestId.current;
    const query = new URLSearchParams({ limit: '50', offset: String(offset) });
    for (const [key, value] of Object.entries(filters)) if (value) query.set(key, value);
    const data = await request<Event[]>(`${API}/events?${query}`);
    if (requestId === eventsRequestId.current) setEvents(data);
  }, [filters, offset]);

  useEffect(() => {
    if (isDemoPath(window.location.pathname)) { setDemo(true); return; }
    setEndpoint(`${window.location.origin}${API}/transactions`);
    Promise.all([reload(), request<FinancialAccount[]>('/api/financial/accounts'), request<FinancialCreditCard[]>('/api/financial/credit-cards'), request<FinancialCategory[]>('/api/financial/categories')])
      .then(([, a, c, cats]) => { setAccounts(a.filter(x => !x.is_archived)); setCards(c.filter(x => !x.is_archived)); setCategories(flatten(cats).filter(x => !x.is_archived)); })
      .catch(() => setError('Não foi possível carregar a integração. Tente novamente.'));
  }, [reload]);
  useEffect(() => {
    if (isDemoPath(window.location.pathname)) return;
    reloadEvents().catch(() => setError('Não foi possível carregar o histórico.'));
  }, [reloadEvents]);

  async function act(action: () => Promise<void>) {
    if (busy) return;
    setBusy(true); setError(''); setNotice('');
    try { await action(); await reload(); await reloadEvents(); }
    catch (e) { setError(e instanceof Error ? e.message : 'Não foi possível concluir a operação.'); }
    finally { setBusy(false); }
  }
  async function copy(value: string) {
    try { await navigator.clipboard.writeText(value); setNotice('Copiado.'); }
    catch { setError('Não foi possível copiar. Selecione o texto e copie manualmente.'); }
  }
  function generate() {
    if (state?.hasCredential && !window.confirm('Gerar outro token invalida imediatamente o anterior. Continuar?')) return;
    void act(async () => {
      setToken('');
      const result = await request<{ token: string }>(`${API}/token`, 'POST', { expiresInDays: expiry ? Number(expiry) : null });
      setToken(result.token);
    });
  }
  function saveMapping(e: FormEvent) {
    e.preventDefault();
    const [kind, id] = target.split(':');
    void act(async () => { await request(`${API}/mappings/${encodeURIComponent(reference)}`, 'PUT', { [kind === 'card' ? 'cardId' : 'accountId']: Number(id) }); setReference(''); setTarget(''); });
  }
  function filter(key: keyof typeof filters, value: string) { setOffset(0); setFilters(f => ({ ...f, [key]: value })); }

  return <section className="card apple-pay-panel" aria-labelledby="apple-pay-title" aria-busy={busy}>
    <header className="transaction-section-heading"><div><span className="section-kicker">Integrações</span><h2 id="apple-pay-title"><WalletCards aria-hidden="true" /> Apple Pay</h2></div><span className="transaction-count">{demo ? 'Indisponível na demonstração' : labels[state?.status ?? ''] ?? 'Carregando'}</span></header>
    <p>Registre despesas por aproximação com uma automação pessoal no iPhone. Configure o cartão e confira os dados disponíveis antes de ativar.</p>
    {demo ? <p>A integração está disponível somente na conta autenticada. Nenhuma credencial é gerada na demonstração.</p> : <>
      <div className="apple-pay-metrics"><span><strong>{state?.importedCount ?? 0}</strong> importadas</span><span><strong>{state?.pendingCount ?? 0}</strong> erros ou pendências</span><span>Última sincronização: {date(state?.lastSyncAt)}</span></div>
      <p>Última utilização: {date(state?.lastUsedAt)}{state?.expiresAt ? ` · Expira em ${date(state.expiresAt)}` : ''}</p>
      <div className="apple-pay-actions">
        <button className="button" disabled={busy || !state} type="button" onClick={() => void act(async () => { await request(`${API}/settings`, 'PUT', { enabled: !state?.enabled }); })}>{state?.enabled ? 'Desativar integração' : 'Ativar integração'}</button>
        <button className="button secondary" disabled={busy || !state} type="button" onClick={generate}>{state?.hasCredential ? 'Regenerar token' : 'Gerar token'}</button>
        <label>Validade do token<select className="input" value={expiry} onChange={e => setExpiry(e.target.value)}><option value="30">30 dias</option><option value="90">90 dias</option><option value="365">365 dias</option></select></label>
        <button className="button secondary" disabled={busy || !state} type="button" onClick={() => { if (window.confirm('Revogar a integração? A automação não poderá importar até receber um novo token.')) void act(async () => { setToken(''); await request(`${API}/token`, 'DELETE'); }); }}>Revogar integração</button>
      </div>
      {token && <div className="apple-pay-secret"><label>Token gerado<input className="input" value={token} readOnly autoComplete="off" spellCheck={false} /></label><p>Exibido somente agora. Guarde no seu atalho privado. Nunca publique esta credencial.</p><button type="button" className="button secondary" onClick={() => void copy(token)}>Copiar token</button><button type="button" className="button secondary" onClick={() => setToken('')}>Já salvei o token</button></div>}
      <label>URL do endpoint<input className="input" readOnly value={endpoint} /></label>
      <button className="button secondary" type="button" onClick={() => void copy(endpoint)}>Copiar URL do endpoint</button>
      <ApplePayGuide endpoint={endpoint} />
      <h3>Cartões e contas vinculados</h3>
      <form className="apple-pay-form" onSubmit={saveMapping}>
        <label>Referência na automação<input className="input" required maxLength={80} pattern="[a-zA-Z0-9_-]+" placeholder="itau-credito" value={reference} onChange={e => setReference(e.target.value)} /></label>
        <label>Destino financeiro<select className="input" required value={target} onChange={e => setTarget(e.target.value)}><option value="">Selecione</option><optgroup label="Contas (débito)">{accounts.map(a => <option key={a.id} value={`account:${a.id}`}>{a.name}</option>)}</optgroup><optgroup label="Cartões de crédito">{cards.map(c => <option key={c.id} value={`card:${c.id}`}>{c.name}</option>)}</optgroup></select></label>
        <button className="button secondary" disabled={busy} type="submit">Salvar vínculo</button>
      </form>
      <ul>{state?.mappings.map(m => <li key={m.reference}><span>{m.reference} → {m.cardId ? cards.find(c => c.id === m.cardId)?.name ?? 'Cartão indisponível' : accounts.find(a => a.id === m.accountId)?.name ?? 'Conta indisponível'}</span>{' '}<button className="button secondary" disabled={busy} type="button" onClick={() => { if (window.confirm(`Remover o vínculo ${m.reference}?`)) void act(async () => { await request(`${API}/mappings/${encodeURIComponent(m.reference)}`, 'DELETE'); }); }}>Remover vínculo {m.reference}</button></li>)}</ul>
      <div className="apple-pay-form">
        <label>Destino padrão (opcional)<select className="input" disabled={busy} value={state?.defaultReference ?? ''} onChange={e => void act(async () => { await request(`${API}/settings`, 'PUT', { defaultReference: e.target.value || null }); })}><option value="">Exigir referência na automação</option>{state?.mappings.map(m => <option key={m.reference} value={m.reference}>{m.reference}</option>)}</select></label>
        <label>Categoria padrão para revisão<select className="input" disabled={busy} value={state?.defaultCategoryId ?? ''} onChange={e => void act(async () => { await request(`${API}/settings`, 'PUT', { defaultCategoryId: Number(e.target.value) || null }); })}><option value="">Selecione para evitar pendências</option>{categories.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}</select></label>
      </div>
      <h3>Histórico de sincronizações</h3>
      <div className="apple-pay-form">
        <label>Status do evento<select className="input" value={filters.status} onChange={e => filter('status', e.target.value)}><option value="">Todos</option><option value="created">Registradas</option><option value="pending">Pendentes</option><option value="failed">Falhas</option></select></label>
        <label>Referência do cartão<input className="input" value={filters.cardReference} onChange={e => filter('cardReference', e.target.value)} /></label>
        <label>De<input className="input" type="date" value={filters.startDate} onChange={e => filter('startDate', e.target.value)} /></label>
        <label>Até<input className="input" type="date" value={filters.endDate} onChange={e => filter('endDate', e.target.value)} /></label>
      </div>
      <div className="apple-pay-events">{events.map(event => <article key={event.id} className="apple-pay-event">
        <strong>{event.merchant ?? 'Estabelecimento não informado'}</strong><span>{Number(event.amount).toLocaleString('pt-BR', { style: 'currency', currency: event.currency })} · {date(event.occurredAt)}</span><span>{event.destination ?? event.cardReference ?? 'Sem vínculo'} · {event.category ?? 'Categoria pendente'}</span><span>{labels[event.status]}{event.reviewRequired ? ' · Revisar lançamento' : ''}{event.deleted ? ' · Lançamento removido' : ''}</span>
        <small>Recebido: {date(event.receivedAt)} · Evento {event.eventId}</small>
        {event.errorCode && <p>{event.message}</p>}
        {event.transactionId && !event.deleted && <a href={`/transacoes#transaction-${event.transactionId}`}>Abrir lançamento #{event.transactionId}</a>}
        {['pending', 'failed'].includes(event.status) && <button className="button secondary" disabled={busy} type="button" onClick={() => void act(async () => { await request(`${API}/events/${event.id}/retry`, 'POST'); window.dispatchEvent(new window.Event('nexo:financial-data-changed')); })}>Reprocessar</button>}
      </article>)}</div>
      {state && events.length === 0 && <p>Nenhum evento para os filtros selecionados.</p>}
      <div className="apple-pay-actions"><button type="button" className="button secondary" disabled={offset === 0 || busy} onClick={() => setOffset(n => Math.max(0, n - 50))}>Anteriores</button><button type="button" className="button secondary" disabled={events.length < 50 || busy} onClick={() => setOffset(n => n + 50)}>Próximos</button><button type="button" className="button secondary" disabled={busy} onClick={() => void act(async () => {})}>Atualizar histórico</button></div>
      <div aria-live="polite">{notice && <p role="status">{notice}</p>}{error && <p className="error" role="alert">{error}</p>}</div>
    </>}
  </section>;
}
