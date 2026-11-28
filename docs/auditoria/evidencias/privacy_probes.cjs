// Pure local probes of the existing TypeScript scrubber; no network requests.
const fs = require('node:fs');
const path = require('node:path');
const Module = require('node:module');
const root = path.resolve(__dirname, '../../..');
const ts = require(path.join(root, 'apps/web/node_modules/typescript'));
const source = fs.readFileSync(path.join(root,'apps/web/lib/sentry-scrub.ts'),'utf8');
const compiled = ts.transpileModule(source,{compilerOptions:{module:ts.ModuleKind.CommonJS}}).outputText;
const mod = new Module('audit-scrubber'); mod._compile(compiled,'audit-scrubber.js');
const event = {request:{url:'https://audit.invalid/redefinir-senha?token=SYNTHETIC_TOKEN'},breadcrumbs:[{category:'fetch',data:{email:'synthetic@example.test',token:'SYNTHETIC_TOKEN'}}]};
const result = mod.exports.scrubEvent(event,{});
const evidence = {url_token_retained:result.request.url.includes('SYNTHETIC_TOKEN'),breadcrumb_email_retained:JSON.stringify(result.breadcrumbs).includes('synthetic@example.test'),breadcrumb_token_retained:JSON.stringify(result.breadcrumbs).includes('SYNTHETIC_TOKEN')};
fs.writeFileSync(path.join(__dirname,'privacy-probes.json'),JSON.stringify(evidence,null,2));
console.log(JSON.stringify(evidence));
