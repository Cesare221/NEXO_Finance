import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import ts from 'typescript';
const source = readFileSync(new URL('../lib/demo-store.ts', import.meta.url), 'utf8');
const js = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 } }).outputText;
const { createDemoStore } = await import('data:text/javascript;base64,' + Buffer.from(js).toString('base64'));
const first = createDemoStore();
const second = createDemoStore();
const json = async (store, path, method = 'GET', body) => {
 const response = await store.request(path, {method, body: body === undefined ? undefined : JSON.stringify(body)});
 assert.equal(response.ok, true, await response.clone().text());
 return response.json();
};
const before = await json(first, '/api/financial/dashboard');
const original = await json(first, '/api/financial/transactions');
const payload = { account_id: 1, category_id: 1, type: 'expense', amount: '25.50', description: 'Almoço teste', occurred_on: new Date().toISOString().slice(0,10) };
const created = await json(first, '/api/financial/transactions', 'POST', payload);
assert.equal((await json(second, '/api/financial/transactions')).length, original.length);
assert.equal(Number((await json(first, '/api/financial/dashboard')).total_balance), Number(before.total_balance) - 25.5);
await json(first, `/api/financial/transactions/${created.id}`, 'PUT', {...payload, amount: '40.00'});
assert.equal(Number((await json(first, '/api/financial/dashboard')).total_balance), Number(before.total_balance) - 40);
await json(first, `/api/financial/transactions/${created.id}`, 'DELETE');
assert.equal((await json(first, '/api/financial/transactions')).length, original.length);
for (const resource of ['accounts', 'categories', 'credit-cards']) {
 const fields = resource === 'accounts' ? {type:'wallet', initial_balance:'100.00'} : resource === 'credit-cards' ? {payment_account_id:1,limit_amount:'500.00',closing_day:10,due_day:20} : {parent_id:null};
 const item = await json(first, `/api/financial/${resource}`, 'POST', {name:'Exemplo teste',...fields});
 const changed = await json(first, `/api/financial/${resource}/${item.id}`, 'PUT', {...fields,name:'Alterado teste'});
 assert.equal(changed.name, 'Alterado teste');
 await json(first, `/api/financial/${resource}/${item.id}`, 'DELETE');
}
assert.equal((await first.request('/api/financial/transactions',{method:'POST',body:JSON.stringify({...payload,amount:'-1'})})).status,422);
for (const path of ['/api/assistant/message','/api/auth/account','/api/financial/unknown','https://example.com/api/financial/accounts']) assert.equal((await first.request(path,{method:'POST'})).status,403);
first.reset();
assert.deepEqual(await json(first, '/api/financial/transactions'), original);
assert.equal((await json(first, '/api/auth/session')).user.email,'visitante@example.invalid');
console.log('PASS demo isolation, CRUD, balances, validation, blocked external/unknown requests, reset');

// Session persistence and the actual adapter must never fall through to network in /demo.
const memory = new Map();
const storage = {getItem:key=>memory.get(key)??null,setItem:(key,value)=>memory.set(key,value)};
const persisted = createDemoStore(storage);
await json(persisted,'/api/financial/transactions','POST',payload);
assert.equal((await json(createDemoStore(storage),'/api/financial/transactions')).length,original.length+1);
assert.equal((await first.request('/api/financial/categories/1',{method:'PUT',body:JSON.stringify({name:'Ciclo',parent_id:1})})).status,422);
assert.equal((await first.request('/api/financial/transactions',{method:'POST',body:JSON.stringify({...payload,occurred_on:'2026-02-30'})})).status,422);
const adapterSource = readFileSync(new URL('../lib/client-fetch.ts',import.meta.url),'utf8').replace("'@/lib/demo-store'",JSON.stringify('data:text/javascript;base64,'+Buffer.from(js).toString('base64')));
const adapterJs = ts.transpileModule(adapterSource,{compilerOptions:{module:ts.ModuleKind.ESNext,target:ts.ScriptTarget.ES2022}}).outputText;
const nativeFetch = globalThis.fetch;
let networkCalls = 0;
globalThis.fetch = async()=>{networkCalls++;return Response.json({normal:true});};
globalThis.window = {location:{pathname:'/demo/transacoes'},sessionStorage:storage};
const {clientFetch} = await import('data:text/javascript;base64,'+Buffer.from(adapterJs).toString('base64'));
assert.equal((await clientFetch('/api/financial/accounts')).ok,true);
assert.equal((await clientFetch('/api/assistant/message',{method:'POST'})).status,403);
assert.equal(networkCalls,0);
globalThis.window.location.pathname='/dashboard';
assert.equal((await (await clientFetch('/api/financial/accounts')).json()).normal,true);
assert.equal(networkCalls,1);
globalThis.fetch=nativeFetch;
delete globalThis.window;
console.log('PASS session persistence, invalid dates/cycles, demo adapter zero network, normal adapter unchanged');

const parentStore=createDemoStore();
const child=await json(parentStore,'/api/financial/categories','POST',{name:'Subcategoria exemplo',parent_id:1});
const parentDelete=await parentStore.request('/api/financial/categories/1',{method:'DELETE'});
assert.equal(parentDelete.status,409,'Archiving a parent with active children must preserve a reachable category tree');
assert.equal((await json(parentStore,'/api/financial/categories'))[0].children[0].id,child.id);
console.log('PASS category parent archive preserves active descendants');
