// Audit-only launcher. Explicit local API and no external telemetry credentials.
const path = require('node:path');
const web = path.resolve(__dirname, '../../../apps/web');
process.chdir(web);
Object.assign(process.env, {
  NODE_ENV: 'production', NEXT_TELEMETRY_DISABLED: '1',
  API_URL: 'http://127.0.0.1:8017', NEXT_PUBLIC_API_URL: 'http://127.0.0.1:8017',
  SENTRY_DSN: '', NEXT_PUBLIC_SENTRY_DSN: '', SENTRY_AUTH_TOKEN: ''
});
process.argv = [process.execPath, path.join(web, 'node_modules/next/dist/bin/next'),
  'start', '-p', '3017', '-H', '127.0.0.1'];
require(process.argv[1]);
