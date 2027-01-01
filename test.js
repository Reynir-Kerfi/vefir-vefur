// Sannreynir gögnin. node test.js        -> gögn og skrár
//                    node test.js --net  -> sækir líka allar síður á vefjunum
import assert from 'node:assert'; import fs from 'node:fs';
import { HUS } from './gogn.js'; import { STADIR } from './stadir.js'; import * as I from './innvidir.js';
assert.equal(HUS.length, 8); let n = 0; const slodir = new Set();
for (const h of HUS) {
  const s = h.len.split('.')[0]; for (const m of [`${s}.jpg`, `hus-${s}-dagur.webp`, `hus-${s}-kvold.webp`, `inni-${s}.webp`]) assert(fs.existsSync('myndir/' + m), m); for (const g of Object.values(STADIR)) assert(g.midar[h.id] && g.hus[h.id], 'staður vantar: ' + h.id);
  for (const g of h.hopar) { assert(g.i.length, `${h.nafn}: ${g.n} er tómt`); for (const x of g.i) { assert(x.t && x.u?.startsWith('/'), JSON.stringify(x)); if (I[g.g] && typeof I[g.g] === 'object' && g.g !== 'myndir') assert(I[g.g][x.t], 'mynd vantar: ' + x.t); slodir.add('https://' + h.len + x.u.split('#')[0]); n++; } }
}
for (const [n, g] of Object.entries(STADIR)) for (const l of ['dagur', 'kvold']) for (const m of [`${n}-${l}`, `${n}-${l}-madur0`, `${n}-${l}-madur180`, `${n}-sky`, `${n}-nordurljos`, `${n}-himinn`, ...g.batar.flatMap((b, i) => b ? [`${n}-${l}-batur${i}`] : [])]) assert(fs.existsSync(`myndir/${m}.webp`), m);
for (const f of ['index.html', 'style.css', 'app.js', 'favicon.svg', 'apple-touch-icon.png', 'stadir.js', 'myndir/deiling.jpg']) assert(fs.existsSync(f), f);
if (process.argv.includes('--net')) for (const s of slodir) { const r = await fetch(s); assert(r.ok, `${r.status} ${s}`); }
console.log(`Í lagi: ${HUS.length} hús, ${n} síður`);
