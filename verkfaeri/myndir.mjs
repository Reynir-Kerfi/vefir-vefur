// Smámyndir, deilimynd og tákn. Þarf Playwright: node verkfaeri/myndir.mjs
import { createRequire } from 'node:module'; import fs from 'node:fs';
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT || 'playwright'); const { HUS } = await import('../gogn.js');
const v = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {}), s = await v.newPage(), dagur = fs.readFileSync('myndir/dagur.svg', 'utf8');
const klippa = async (x, y, w, h, bw, ut) => { await s.setViewportSize({ width: bw, height: Math.round(bw * h / w) }); const k = bw / w; await s.setContent(`<body style="margin:0;overflow:hidden"><div style="position:absolute;transform-origin:0 0;transform:scale(${k}) translate(${-560 - x}px,${-80 - y}px)">${dagur}</div>`); await s.screenshot({ path: ut, type: 'jpeg', quality: 82 }); };
for (const h of HUS) await klippa(h.x - 165, h.y - 125, 330, 220, 480, `myndir/${h.len.split('.')[0]}.jpg`);
await klippa(-90, 40, 1620, 850, 1200, 'myndir/deiling.jpg');
await s.setViewportSize({ width: 180, height: 180 }); await s.setContent(`<body style="margin:0;background:#5fb3bd">${fs.readFileSync('favicon.svg', 'utf8').replace('<svg', '<svg width="180" height="180"').replace('rx="15"', '')}`); await s.screenshot({ path: 'apple-touch-icon.png' });
await v.close();
