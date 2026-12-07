import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('/opt/node-tools/node_modules/playwright');
import fs from 'node:fs';
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1024, height: 1024 } });
for (const th of ['color', 'mono', 'dark']) { await p.goto('file://' + process.cwd() + `/logo_${th}.svg`); await p.screenshot({ path: `logo_${th}.png`, omitBackground: th !== 'dark' }); }
await b.close();
