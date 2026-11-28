import { createDemoStore } from '@/lib/demo-store';
let store: ReturnType<typeof createDemoStore> | undefined;
export function isDemoPath(path: string) { return path === '/demo' || path.startsWith('/demo/'); }
export function demoStore() {
    if (!store) {
        let storage: Storage | undefined;
        try {
            storage = window.sessionStorage;
        }
        catch { /* Use memory if storage is disabled. */ }
        store = createDemoStore(storage);
    }
    return store;
}
export const clientFetch: typeof fetch = (input, init) => {
    if (typeof window !== 'undefined' && isDemoPath(window.location.pathname)) {
        if (init?.signal?.aborted)
            return Promise.reject(new DOMException('Aborted', 'AbortError'));
        return demoStore().request(typeof input === 'string' ? input : input instanceof URL ? input.toString() : input.url, init);
    }
    return fetch(input, init);
};
