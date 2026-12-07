import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('/opt/node-tools/node_modules/playwright');
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1080 } });
for (const v of ['light', 'teal', 'dark']) { await p.goto('file://' + process.cwd() + '/logo.html?' + v); await p.waitForFunction(() => window.ready); await p.waitForTimeout(200); await p.screenshot({ path: `airag_logo_${v}.png` }); }
await b.close();
