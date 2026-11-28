'use client';
import { usePathname } from 'next/navigation';
import { AppShell } from '@/components/app-shell';
import { DashboardView } from '@/components/dashboard-view';
import { AccountManager } from '@/components/account-manager';
import { CardManager } from '@/components/card-manager';
import { CategoryManager } from '@/components/category-manager';
import { TransactionManager } from '@/components/transaction-manager';
import { demoStore } from '@/lib/client-fetch';
export default function DemoPage() {
    const page = usePathname().split('/')[2] ?? 'dashboard';
    const panels: Record<string, React.ReactNode> = { dashboard: <DashboardView />, contas: <AccountManager />, cartoes: <CardManager />, categorias: <CategoryManager />, transacoes: <TransactionManager /> };
    return <AppShell><section className="card" style={{ padding: '1rem', marginBottom: '1rem' }} aria-label="Modo demonstração"><strong>Modo demonstração</strong><p>Dados fictícios, salvos apenas nesta aba. IA, mensagens, compras no cartão, pagamentos e configurações de conta estão indisponíveis. Use os formulários para experimentar.</p><button type="button" className="button secondary" onClick={() => { if (window.confirm('Restaurar os exemplos e apagar suas alterações nesta demonstração?')) {
        demoStore().reset();
        window.location.reload();
    } }}>Restaurar exemplos</button></section>{panels[page] ?? <section className="card" style={{ padding: '1rem' }}><h1>{page === 'fin' ? 'Conversas com o Fin' : 'Configurações'}</h1><p>Esta função não está disponível na demonstração. Explore contas, cartões, categorias e transações no menu.</p></section>}</AppShell>;
}
