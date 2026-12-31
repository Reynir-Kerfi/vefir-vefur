// Sannreynir gögnin. node test.js        -> gögn og skrár
//                    node test.js --net  -> sækir líka allar síður á vefjunum
import assert from 'node:assert'; import fs from 'node:fs';
import { HUS } from './gogn.js'; import { BATAR, LEIDIR } from './lif.js'; import * as I from './innvidir.js';
assert.equal(HUS.length, 8); let n = 0; const slodir = new Set();
for (const h of HUS) {
  assert(LEIDIR[h.id]?.length > 5, 'leið vantar: ' + h.id); assert(fs.existsSync(`myndir/${h.len.split('.')[0]}.jpg`));
  for (const g of h.hopar) { assert(g.i.length, `${h.nafn}: ${g.n} er tómt`); for (const x of g.i) { assert(x.t && x.u?.startsWith('/'), JSON.stringify(x)); if (I[g.g] && typeof I[g.g] === 'object' && g.g !== 'myndir') assert(I[g.g][x.t], 'mynd vantar: ' + x.t); slodir.add('https://' + h.len + x.u.split('#')[0]); n++; } }
}
assert.equal(BATAR.dagur.length, BATAR.kvold.length);
for (const f of ['index.html', 'style.css', 'app.js', 'favicon.svg', 'apple-touch-icon.png', 'myndir/dagur.svg', 'myndir/kvold.svg', 'myndir/deiling.jpg']) assert(fs.existsSync(f), f);
if (process.argv.includes('--net')) for (const s of slodir) { const r = await fetch(s); assert(r.ok, `${r.status} ${s}`); }
console.log(`Í lagi: ${HUS.length} hús, ${n} síður`);
