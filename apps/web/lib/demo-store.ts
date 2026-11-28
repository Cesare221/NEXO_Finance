// All data in this store is fictional. It never calls a server.
type Row = {
    id: number;
    [key: string]: any;
};
export const DEMO_STORAGE_KEY = 'nexo-public-demo-v1';
export function createDemoStore(storage?: Pick<Storage, 'getItem' | 'setItem'>) {
    const today = () => new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 10);
    const seed = () => ({
        accounts: [{ id: 1, user_id: 0, name: 'Conta exemplo', type: 'checking', initial_balance: '2500.00', color: '#237a70', icon: 'building', is_archived: false }, { id: 2, user_id: 0, name: 'Reserva exemplo', type: 'savings', initial_balance: '4000.00', color: '#e2b849', icon: 'wallet', is_archived: false }],
        categories: ['Alimentação', 'Salário', 'Lazer'].map((name, index) => ({ id: index + 1, user_id: 0, name, parent_id: null, color: '#237a70', icon: 'tag', is_archived: false })),
        'credit-cards': [{ id: 1, user_id: 0, name: 'Cartão exemplo', payment_account_id: 1, limit_amount: '3000.00', closing_day: 10, due_day: 20, is_archived: false }],
        transactions: [{ id: 1, user_id: 0, account_id: 1, category_id: 2, type: 'income', amount: '5200.00', description: 'Salário fictício', occurred_on: today(), origin: 'manual', is_deleted: false }, { id: 2, user_id: 0, account_id: 1, category_id: 1, type: 'expense', amount: '180.00', description: 'Mercado exemplo', occurred_on: today(), origin: 'manual', is_deleted: false }]
    } as Record<string, Row[]>);
    let data = seed();
    try {
        const saved = storage?.getItem(DEMO_STORAGE_KEY);
        if (saved) {
            const parsed = JSON.parse(saved);
            if (Object.keys(data).every(key => Array.isArray(parsed[key])))
                data = parsed;
        }
    }
    catch { /* Storage unavailable: keep a tab-local demo. */ }
    const persist = () => { try {
        storage?.setItem(DEMO_STORAGE_KEY, JSON.stringify(data));
    }
    catch { /* The in-memory demo still works. */ } };
    const reset = () => { data = seed(); persist(); };
    const reply = (body: unknown, status = 200) => Response.json(body, { status });
    const active = (key: string) => data[key].filter(item => !item.is_archived && !item.is_deleted);
    const categoryTree = (parent: number | null = null): Row[] => active('categories').filter(item => item.parent_id === parent).map(item => ({ ...item, children: categoryTree(item.id) }));
    function dashboard(query: URLSearchParams) {
        const transactions = active('transactions');
        const selected = transactions.filter(item => (!query.get('start_date') || item.occurred_on >= query.get('start_date')!) && (!query.get('end_date') || item.occurred_on <= query.get('end_date')!));
        const sum = (rows: Row[], type: string) => rows.filter(item => item.type === type).reduce((total, item) => total + Number(item.amount), 0);
        const accounts = active('accounts').map(account => ({ ...account, current_balance: (Number(account.initial_balance) + sum(transactions.filter(item => item.account_id === account.id), 'income') - sum(transactions.filter(item => item.account_id === account.id), 'expense')).toFixed(2) }));
        const months = [...new Set(selected.map(item => item.occurred_on.slice(0, 7)))].sort();
        return { accounts, total_balance: accounts.reduce((total, item) => total + Number(item.current_balance), 0).toFixed(2), period_income: sum(selected, 'income').toFixed(2), period_expenses: sum(selected, 'expense').toFixed(2), open_statement_total: '0.00', open_statements: [], upcoming_due: [], recent_transactions: [...selected].sort((a, b) => b.occurred_on.localeCompare(a.occurred_on) || b.id - a.id), cash_flow: months.map(month => ({ month, income: sum(selected.filter(item => item.occurred_on.startsWith(month)), 'income').toFixed(2), expense: sum(selected.filter(item => item.occurred_on.startsWith(month)), 'expense').toFixed(2) })) };
    }
    async function request(path: string, init: RequestInit = {}): Promise<Response> {
        const unavailable = () => reply({ detail: 'Indisponível na demonstração: IA, mensagens, pagamentos e configurações de conta não acessam serviços externos.' }, 403);
        if (!path.startsWith('/api/'))
            return unavailable();
        const url = new URL(path, 'https://demo.invalid');
        const method = (init.method ?? 'GET').toUpperCase();
        if (url.pathname === '/api/auth/session' && method === 'GET')
            return reply({ user: { id: 0, name: 'Visitante Demo', email: 'visitante@example.invalid', phone: null, avatar_data_url: null, theme_preference: 'system', privacy_policy_version: null, privacy_accepted_at: null, ai_data_processing_consent: false } });
        if (url.pathname === '/api/assistant/proposals' && method === 'GET')
            return reply([]);
        if (url.pathname === '/api/financial/dashboard' && method === 'GET')
            return reply(dashboard(url.searchParams));
        const match = /^\/api\/financial\/(accounts|categories|credit-cards|transactions)(?:\/(\d+))?$/.exec(url.pathname);
        if (!match)
            return unavailable();
        const [, resource, rawId] = match;
        const id = rawId ? Number(rawId) : null;
        const existing = id === null ? undefined : data[resource].find(item => item.id === id);
        if (id !== null && !existing)
            return reply({ detail: 'Registro de demonstração não encontrado.' }, 404);
        if (method === 'GET') {
            if (existing)
                return reply(existing);
            if (resource === 'categories')
                return reply(categoryTree());
            if (resource === 'credit-cards')
                return reply(active(resource).map(card => ({ ...card, used_limit: '0.00', available_limit: card.limit_amount })));
            return reply(active(resource));
        }
        if (method === 'DELETE' && existing) {
            if (resource === 'categories' && active('categories').some(item => item.parent_id === existing.id))
                return reply({ detail: 'Mova ou arquive as subcategorias antes de arquivar esta categoria.' }, 409);
            if (resource === 'transactions')
                existing.is_deleted = true;
            else
                existing.is_archived = true;
            persist();
            return reply(resource === 'categories' ? { action: 'archived', category: { ...existing, children: [] } } : existing);
        }
        if (!((method === 'POST' && id === null) || (method === 'PUT' && existing)))
            return unavailable();
        let body: Record<string, any>;
        try {
            body = JSON.parse(String(init.body));
            if (!body || Array.isArray(body) || typeof body !== 'object')
                throw new Error();
        }
        catch {
            return reply({ detail: 'Dados inválidos.' }, 422);
        }
        const invalid = () => reply({ detail: 'Confira os campos, o valor e os registros selecionados.' }, 422);
        const money = (value: unknown, positive = false) => /^-?\d+(\.\d{1,2})?$/.test(String(value)) && Number.isFinite(Number(value)) && (!positive || Number(value) > 0);
        let fields: Record<string, unknown>;
        if (resource === 'transactions') {
            if (!['income', 'expense'].includes(body.type) || !money(body.amount, true) || !active('accounts').some(item => item.id === body.account_id) || typeof body.description !== 'string' || body.description.trim().length < 2 || !/^\d{4}-\d{2}-\d{2}$/.test(body.occurred_on) || Number.isNaN(Date.parse(body.occurred_on)) || new Date(body.occurred_on).toISOString().slice(0, 10) !== body.occurred_on || (body.category_id != null && !active('categories').some(item => item.id === body.category_id)))
                return invalid();
            fields = { type: body.type, amount: Number(body.amount).toFixed(2), account_id: body.account_id, category_id: body.category_id ?? null, description: body.description.trim(), occurred_on: body.occurred_on, origin: 'manual', is_deleted: false };
        }
        else {
            if (typeof body.name !== 'string' || body.name.trim().length < 2)
                return invalid();
            fields = { name: body.name.trim(), color: typeof body.color === 'string' ? body.color : null, icon: typeof body.icon === 'string' ? body.icon : null, is_archived: false };
            if (resource === 'accounts') {
                if (!['checking', 'savings', 'wallet', 'investment'].includes(body.type) || !money(body.initial_balance))
                    return invalid();
                Object.assign(fields, { type: body.type, initial_balance: Number(body.initial_balance).toFixed(2) });
            }
            else if (resource === 'credit-cards') {
                if (!money(body.limit_amount, true) || !active('accounts').some(item => item.id === body.payment_account_id) || ![body.closing_day, body.due_day].every(day => Number.isInteger(day) && day >= 1 && day <= 31) || body.closing_day === body.due_day)
                    return invalid();
                Object.assign(fields, { payment_account_id: body.payment_account_id, limit_amount: Number(body.limit_amount).toFixed(2), closing_day: body.closing_day, due_day: body.due_day });
            }
            else {
                const parent = body.parent_id ?? null;
                const visited = new Set([id]);
                let ancestor = parent;
                while (ancestor !== null) {
                    if (visited.has(ancestor))
                        return invalid();
                    visited.add(ancestor);
                    const row = active('categories').find(item => item.id === ancestor);
                    if (!row)
                        return invalid();
                    ancestor = row.parent_id;
                }
                fields.parent_id = parent;
            }
        }
        const item = existing ?? { id: Math.max(0, ...data[resource].map(item => item.id)) + 1, user_id: 0 };
        Object.assign(item, fields);
        if (!existing)
            data[resource].push(item);
        persist();
        return reply(resource === 'categories' ? { ...item, children: [] } : resource === 'credit-cards' ? { ...item, used_limit: '0.00', available_limit: item.limit_amount } : item, existing ? 200 : 201);
    }
    return { request, reset };
}
