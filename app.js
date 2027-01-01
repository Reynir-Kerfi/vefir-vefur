import { HUS } from './gogn.js';
import { BATAR, LEIDIR, MADUR } from './lif.js';
import * as I from './innvidir.js';

const $ = id => document.getElementById(id), esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const FL = ['Allt', ...new Set(HUS.map(h => h.flokkur))], TITILL = 'Þorpið á kerfi.pro';
const kyrrt = matchMedia('(prefers-reduced-motion: reduce)'), simi = matchMedia('(max-width:760px)');
const geyma = { get: k => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch {} } };
for (const h of HUS) { h.slod = h.len.split('.')[0]; h.vefur = 'https://' + h.len; h.allar = h.hopar.flatMap(g => g.i); }
let sia = 'Allt', opid = null, nott = false, lokad = false, heims = new Set((geyma.get('heimsott') || '').split(',').filter(x => HUS.some(h => h.slod === x)));
const listi = () => sia === 'Allt' ? HUS : HUS.filter(h => h.flokkur === sia);

/* ---------- Myndavél ---------- */
const X0 = -560, Y0 = -80, B = 2560, H = 1180, cam = { x: 0, y: 0, k: 1 };
const vw = () => $('svid').clientWidth, vh = () => $('svid').clientHeight, kmin = () => Math.max(vw() / B, vh() / H);
const kKort = () => simi.matches ? Math.max(kmin(), Math.min(1, Math.max(.71, vh() / 940))) : Math.max(kmin(), Math.min(vw() / 1420, vh() / 885));
const halda = c => { c.k = Math.max(kmin(), Math.min(3.2, c.k)); c.x = Math.min(-X0 * c.k, Math.max(vw() - (X0 + B) * c.k, c.x)); c.y = Math.min(-Y0 * c.k, Math.max(vh() - (Y0 + H) * c.k, c.y)); return c; };
const midjar = [];
function mala() {
  $('kort').style.transform = `translate(${cam.x}px,${cam.y}px) scale(${cam.k})`;
  for (const m of midjar) {
    const y = m.y * cam.k + cam.y; m.el.style.transform = `translate(${(m.x * cam.k + cam.x).toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-100%)`;
    m.el.classList.toggle('undir', simi.matches && y < 100); // rennur undir efstu röðina á síma
  }
}
let flug = 0;
function fljuga(til, ms = 1100) {
  cancelAnimationFrame(flug); halda(til);
  if (kyrrt.matches || !ms) { Object.assign(cam, til); return mala(); }
  const fra = { ...cam }, t0 = performance.now();
  const skref = t => { const p = Math.min(1, Math.max(0, (t - t0) / ms)), e = p < .5 ? 4 * p ** 3 : 1 - (-2 * p + 2) ** 3 / 2; for (const k in fra) cam[k] = fra[k] + (til[k] - fra[k]) * e; mala(); if (p < 1) flug = requestAnimationFrame(skref); };
  flug = requestAnimationFrame(skref);
}
function reitur() { // sá hluti skjásins sem spjaldið hylur ekki
  const s = $('spjald'), W = vw(), V = vh();
  if (simi.matches) return { x: W / 2, y: (64 + V - (s.hidden ? 0 : s.offsetHeight) - (opid ? 0 : 68)) / 2 }; // titill efst, síur neðst
  if (s.hidden) return { x: W / 2, y: V / 2 };
  return { x: (W - s.offsetWidth - 24) / 2, y: V / 2 + 20 };
}
const horfaA = (x, y, k) => { const r = reitur(); return { x: r.x - x * k, y: r.y - y * k, k }; };
const yfirlit = ms => { const k = kKort(); fljuga(simi.matches ? { x: vw() / 2 - 700 * k, y: -Y0 * k, k } : { x: vw() / 2 - 720 * k, y: vh() / 2 - 438 * k, k }, ms); };
const aHus = (h, ms) => fljuga(horfaA(simi.matches ? (h.x + h.px) / 2 : h.x, h.y, kKort() * (simi.matches ? 1.25 : 1.4)), ms);

const hopfljug = () => { // á síma: sýna öll húsin sem sían skilar
  if (sia === 'Allt') return yfirlit(); const l = listi(), a = f => [Math.min(...l.map(f)), Math.max(...l.map(f))], [x0, x1] = a(h => h.x), [y0, y1] = a(h => h.y);
  fljuga(horfaA((x0 + x1) / 2, (y0 + y1) / 2, Math.min(kKort(), vw() / (x1 - x0 + 210))));
};

/* ---------- Gesturinn sem gengur um ---------- */
const madur = { hus: null, x: 720, y: 566, id: 0 };
const setjaMann = (x, y, m) => { madur.x = x; madur.y = y; const e = $('madur'); e.style.left = x + 'px'; e.style.top = y + 'px'; if (m) e.firstElementChild.setAttribute('transform', `scale(${m},1)`); };
function ganga(til) {
  cancelAnimationFrame(madur.id);
  const leid = [[madur.x, madur.y], ...(madur.hus ? [...LEIDIR[madur.hus]].reverse() : []), ...(til ? LEIDIR[til] : [])], e = $('madur');
  if (madur.hus === til) return;
  madur.hus = til; if (!til) return;
  const enda = leid.at(-1); if (kyrrt.matches) return setjaMann(...enda);
  const d = [0]; for (let i = 1; i < leid.length; i++) d.push(d[i - 1] + Math.hypot(leid[i][0] - leid[i - 1][0], leid[i][1] - leid[i - 1][1]));
  const alls = d.at(-1) || 1, ms = Math.min(4200, alls / .17), t0 = performance.now(); let i = 1; e.classList.add('gengur');
  const skref = t => { const s = Math.min(1, Math.max(0, (t - t0) / ms)) * alls; while (i < d.length - 1 && d[i] < s) i++; const a = leid[i - 1], b = leid[i], p = d[i] > d[i - 1] ? (s - d[i - 1]) / (d[i] - d[i - 1]) : 1;
    setjaMann(a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p, b[0] < a[0] ? -1 : 1); if (s < alls) madur.id = requestAnimationFrame(skref); else e.classList.remove('gengur'); };
  madur.id = requestAnimationFrame(skref);
}

/* ---------- Dagur og kvöld ---------- */
function lysa() {
  document.body.classList.toggle('nott', nott); const m = $(nott ? 'kvold' : 'dagur'); if (!m.getAttribute('src')) m.src = `myndir/${nott ? 'kvold' : 'dagur'}.svg`;
  $('birta').textContent = simi.matches ? (nott ? 'Dagur' : 'Kvöld') : nott ? 'Skipta í dag' : 'Skipta í kvöld';
  $('birta').setAttribute('aria-label', nott ? 'Skipta í dag' : 'Skipta í kvöld');
  document.querySelectorAll('.batur').forEach((g, i) => { g.innerHTML = BATAR[nott ? 'kvold' : 'dagur'][i][2]; });
}

/* ---------- Kortið ---------- */
function byggja() {
  $('dagur').alt = 'Þorp á grænni eyju við fjallsrætur, með átta húsum';
  $('lif').innerHTML = BATAR.dagur.map(([x, y], i) => `<svg style="left:${x}px;top:${y}px"><g class="batur" style="animation-delay:-${i * 1.7}s"></g></svg>`).join('')
    + [[325, 40, 1, 0], [1190, 118, 1.2, 22], [-190, 70, 1.3, 40], [1660, 50, 1.1, 12]].map(([x, y, k, d]) => `<svg style="left:${x}px;top:${y}px"><g class="sky" opacity=".85" style="animation-delay:-${d}s"><g transform="scale(${k})" fill="#fff"><ellipse rx="52" ry="13"/><ellipse cx="-14" cy="-10" rx="24" ry="14"/><ellipse cx="16" cy="-7" rx="19" ry="11"/></g></g></svg>`).join('')
    + [[314, 176], [260, 374]].map(([x, y]) => `<div class="reykur" style="position:absolute;left:${x}px;top:${y}px"><i></i><i></i><i></i></div>`).join('')
    + `<svg id="madur"><g><g class="kropp">${MADUR}</g></g></svg>`;
  for (const h of HUS) { const b = document.createElement('button'); b.type = 'button'; b.innerHTML = `<b>${h.nafn}</b><span>${h.len}</span>`; b.onclick = () => fara(h.slod); $('midar').append(b); midjar.push({ el: b, h, x: h.px, y: h.py }); }
  const v = document.createElement('button'); v.type = 'button'; v.className = 'visir'; v.innerHTML = '<b>Vegvísirinn</b><span>Finna síðu</span>'; v.onclick = () => fara('skra'); $('midar').append(v); midjar.push({ el: v, x: 720, y: 484 });
  for (const m of midjar) m.el.addEventListener('focus', () => { if (!m.el.matches(':focus-visible')) return; const x = m.x * cam.k + cam.x, y = m.y * cam.k + cam.y; if (x < 70 || x > vw() - 70 || y < 60 || y > vh() - 20) fljuga(horfaA(m.x, m.y, cam.k), 400); });
  $('siur').innerHTML = FL.map(f => `<button type="button">${f}</button>`).join('');
  [...$('siur').children].forEach((b, i) => { b.onclick = () => { sia = FL[i]; lokad = lokad && !i; if (opid && !listi().includes(opid)) fara(''); else merkja(); if (!opid) { syna(); if (simi.matches) hopfljug(); } }; });
  $('birta').onclick = () => { nott = !nott; geyma.set('birta', nott ? 'kvold' : 'dagur'); lysa(); };
  setjaMann(720, 575, 1);
}
function merkja() {
  [...$('siur').children].forEach((b, i) => b.setAttribute('aria-pressed', FL[i] === sia));
  for (const m of midjar) if (m.h) { m.el.classList.toggle('dauft', !listi().includes(m.h)); m.el.classList.toggle('komid', heims.has(m.h.slod)); m.h === opid ? m.el.setAttribute('aria-current', 'true') : m.el.removeAttribute('aria-current');
    m.el.setAttribute('aria-label', `${m.h.nafn}, ${m.h.len}${heims.has(m.h.slod) ? ', heimsótt' : ''}`); }
  $('teljari').innerHTML = `${heims.size} af ${HUS.length}<span class="lengra">&nbsp;húsum heimsótt</span>`; $('teljari').setAttribute('aria-label', `${heims.size} af ${HUS.length} húsum heimsótt`);
}
const STUTT = { hals: 'Námsleið', plotur: 'Lög', ferningar: 'Verkefni', prjonles: 'Verkefni', lod: 'Tímar', dynur: 'Tímar', moppur: 'Kaflar' };
const flisar = h => h.hopar.flatMap(g => g.g === 'midar' ? [`${h.id === 'afl' ? 'Æfingar' : 'Stöður'} (${g.i.length})`] : STUTT[g.g] ? [`${STUTT[g.g]} (${g.i.length})`] : g.i.map(x => x.t));
const naesta = h => { const l = listi(); return l[(l.indexOf(h) + 1) % l.length]; };
function syna() {
  const s = $('spjald'); $('thorp').classList.toggle('opid', !!opid);
  if (!opid) {
    s.hidden = !simi.matches || lokad; if (s.hidden) return;
    const l = listi();
    s.innerHTML = `<div><h2>${sia === 'Allt' ? 'Velkomin í þorpið' : sia}</h2></div><p class="um">${sia === 'Allt' ? 'Hér á hver vefur sitt hús. Dragðu kortið til, eða gakktu hús úr húsi.' : l.map(h => h.nafn).join(' og ') + '.'}</p><div class="takkar"><a class="hn b" href="#skra">Finna síðu</a><a class="hn a" href="#${l[0].slod}">Ganga af stað</a></div>`;
    return;
  }
  const h = opid, n = naesta(h);
  s.hidden = false; s.scrollTop = 0;
  s.innerHTML = `<div><h2 tabindex="-1">${h.nafn}</h2><p class="len">${h.len}</p></div><p class="um">${h.um}</p><ul class="flisar">${flisar(h).map(f => `<li>${f}</li>`).join('')}</ul>
  <div class="takkar">${n !== h ? `<a class="hn b" href="#${n.slod}">Næsta hús</a>` : `<a class="hn b" href="#">Á kortið</a>`}<a class="hn a" href="#${h.slod}-inni">Ganga inn</a>${simi.matches || n === h ? '' : '<a class="hn c heil" href="#">Aftur á kortið</a>'}</div>`;
}

/* ---------- Inni í húsi ---------- */
const VEGGIR = { strengir: ['#f0c98f', '#9a663e'], amma: ['#f3dcc8', '#a8465f'], lopi: ['#dde6e2', '#8a6a4a'], afl: ['#ecd0b8', '#7a4a35'], kyrrd: ['#d3e6db', '#c89a63'], thor: ['#1f3a57', '#14263b'], kontor: ['#d3dcc8', '#6f5a3e'], verk: ['#d3e0e6', '#2f5871'] };
const lit = i => { const [l, f] = I.LITIR[i % I.LITIR.length]; return `--l:${l};--f:${f}`; };
const T = x => `<span class="t">${esc(x.t)}</span>`, S = x => x.s ? `<span class="s">${esc(x.s)}</span>` : '';
const HLUTIR = {
  hals: (x, i) => ['', `<b>${i + 1}</b>${T({ t: x.t.replace('Hljóma', 'Hljóma\u00ad').replace('Penta', 'Penta\u00ad').replace('Kirkjutón', 'Kirkju\u00adtón\u00ad') })}`], plotur: (x, i) => [lit(i * 3 + (i / 6 | 0)), T(x)], myndir: x => ['', (I.myndir[x.t] ? `<span style="width:92px;display:block">${I.myndir[x.t]}</span>` : '') + T(x) + S(x)],
  ferningar: (x, i) => ['', `<i style="--c1:${I.LITIR[(i * 5 + 4) % 6][0]};--c2:${I.LITIR[(i * 5 + 1) % 6][0]}"></i>${T(x)}`], prjonles: (x, i) => ['', I.prjonles(i) + T(x)], hnyklar: (x, i) => ['', I.hnykill(i) + T(x)],
  baekur: (x, i) => [lit(i * 3 + 1), T(x)], lod: (x, i) => ['', `<i style="${lit(i)}">${esc(x.s)}</i>${T(x)}`], dynur: (x, i) => [lit(i), T(x) + S(x)], gluggar: x => ['', I.gluggar[x.t] + T(x)],
  moppur: (x, i) => [lit(i * 5 + (i / 6 | 0)), T(x)], verkfaeri: x => ['', I.verkfaeri[x.t] + T(x)], midar: x => ['', T(x)]
};
const hopur = (h, g) => { const mork = g.g === 'midar' && g.i.length > 24 ? 18 : 1e9;
  return `<section class="hopur"><header><h2>${g.n}</h2>${g.allt ? `<a href="${h.vefur + g.allt}">Sjá allt á vefnum</a>` : ''}</header><ul class="r ${g.g}">${g.i.map((x, i) => { const [st, inn] = HLUTIR[g.g](x, i); return `<li${i >= mork ? ' hidden' : ''}><a href="${esc(h.vefur + x.u)}"${st ? ` style="${st}"` : ''}>${inn}</a></li>`; }).join('')}</ul>${g.i.length > mork ? `<button type="button" class="hn b meira">Sýna allar ${g.i.length}</button>` : ''}</section>`; };
function inni(h) {
  const m = $('inni'), [v, g] = VEGGIR[h.id], n = naesta(h);
  m.className = ''; m.style.cssText = `--veggur:${v};--golf:${g}`;
  m.innerHTML = `<div class="herb${h.id === 'thor' ? ' dokkt' : ''}"><div class="efni"><header class="ihaus"><div><h1 tabindex="-1">${h.nafn}</h1><p>${h.inn}</p></div><div class="hnappar"><a class="hn b" href="#${h.slod}">Aftur út í þorp</a><a class="hn a" href="${h.vefur}/">Opna ${h.len}</a></div></header>${h.hopar.map(x => hopur(h, x)).join('')}</div><div class="golf"></div></div>`;
  m.querySelectorAll('.meira').forEach(b => { b.onclick = () => { const l = b.previousElementSibling, f = [...l.children].find(x => x.hidden); [...l.children].forEach(x => { x.hidden = false; }); b.remove(); f.firstElementChild.focus(); }; });
}

/* ---------- Húsaskráin ---------- */
const einfalt = s => s.toLowerCase().replace(/þ/g, 'th').replace(/ð/g, 'd').replace(/æ/g, 'ae').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
const ORD = { strengir: 'gítar tónlist lög hljómar spila', amma: 'hekl hekla handavinna garn', lopi: 'prjón prjóna handavinna garn lopi', afl: 'styrkur æfingar lóð ræktin þjálfun', kyrrd: 'yoga jóga teygjur slökun', thor: 'veður færð vegir himinn spá', kontor: 'bókhald skattur laun vsk ehf fyrirtæki', verk: 'tölvur net rafmagn wifi aðstoð viðgerð' };
let leitarord = '';
function skra() {
  const m = $('inni'); m.className = 'skra'; m.style.cssText = '';
  m.innerHTML = `<div class="herb"><div class="efni"><header class="ihaus"><div><h1 tabindex="-1">Vegvísirinn</h1><p>Allir vefir og undirsíður á einum stað.</p></div><div class="hnappar"><a class="hn b" href="#">Aftur út í þorp</a></div></header><form class="leit" role="search"><label for="q">Hvað vantar þig?</label><input id="q" type="search" autocomplete="off" placeholder="Lopapeysa, norðurljós, laun …"><output for="q"></output></form><div id="nidur" style="display:contents"></div></div><div class="golf"></div></div>`;
  const q = $('q'); q.value = leitarord;
  const teikna = () => { leitarord = q.value; const o = einfalt(q.value).split(/\s+/).filter(Boolean); let n = 0, ut = '';
    for (const h of HUS) { const hus = einfalt(`${h.nafn} ${h.len} ${h.flokkur} ${ORD[h.id]}`), alltHus = o.every(w => hus.includes(w)), l = h.allar.filter(x => alltHus || o.every(w => einfalt(x.t).includes(w) || hus.includes(w))); if (!l.length) continue; n += l.length;
      ut += `<section class="skhus"><a href="#${h.slod}"><img src="myndir/${h.slod}.jpg" alt="" loading="lazy" width="480" height="320"><h2>${h.nafn}</h2><span>${h.len}</span></a><ul class="r midar">${l.map(x => `<li><a href="${esc(h.vefur + x.u)}">${T(x)}</a></li>`).join('')}</ul></section>`; }
    $('nidur').innerHTML = ut; m.querySelector('output').textContent = !o.length ? '' : n ? `${n} ${n % 10 === 1 && n % 100 !== 11 ? 'síða fannst' : 'síður fundust'}` : 'Ekkert fannst. Prófaðu annað orð eða styttra.'; };
  q.oninput = teikna; q.form.onsubmit = e => { e.preventDefault(); q.blur(); }; teikna();
}

/* ---------- Leiðir ---------- */
const fara = s => { if (location.hash.slice(1) === s) return leid(); location.hash = s; };
let fyrst = true;
function leid() {
  const [b, inn] = location.hash.slice(1).split('-'), h = HUS.find(x => x.slod === b), a = b === 'skra' ? b : h && (inn === 'inni' ? inn : 'hus'), sida = a === 'skra' || (a === 'inni' && h);
  const varInni = !$('inni').hidden, ms = fyrst || varInni ? 0 : 1100, var_ = opid;
  opid = h && (a === 'hus' || a === 'inni') ? h : a === 'skra' ? opid : null;
  if (opid && !listi().includes(opid)) sia = 'Allt';
  if (opid && !heims.has(opid.slod)) { heims.add(opid.slod); geyma.set('heimsott', [...heims].join()); }
  merkja(); syna();
  if (opid) { ganga(opid.id); aHus(opid, ms); } else if (a !== 'skra') yfirlit(ms);
  $('inni').hidden = !sida; $('thorp').inert = !!sida;
  if (sida) { a === 'skra' ? skra() : inni(h); $('inni').scrollTop = 0; $('inni').querySelector('h1').focus({ preventScroll: true }); }
  else { $('inni').innerHTML = ''; if (!fyrst) { if (opid) $('spjald').querySelector('h2').focus({ preventScroll: true }); else if (var_) midjar.find(m => m.h === var_).el.focus({ preventScroll: true }); } }
  document.title = a === 'skra' ? `Vegvísirinn – ${TITILL}` : opid ? `${opid.nafn} – ${TITILL}` : TITILL; fyrst = false;
}

/* ---------- Draga, klípa og skruna ---------- */
{
  const s = $('svid'), p = new Map(); let fj = 0;
  const sudda = (x, y, k) => { const n = Math.max(kmin(), Math.min(3.2, k)), r = n / cam.k; Object.assign(cam, halda({ x: x - (x - cam.x) * r, y: y - (y - cam.y) * r, k: n })); mala(); };
  let upphaf = null, dro = false; // má líka byrja að draga ofan á miða
  for (const d of [s, $('midar')]) {
    d.addEventListener('pointerdown', e => { if (e.button) return; cancelAnimationFrame(flug); if (!p.size) { upphaf = [e.clientX, e.clientY]; dro = false; } p.set(e.pointerId, [e.clientX, e.clientY]); fj = 0; });
    d.addEventListener('pointermove', e => { const g = p.get(e.pointerId); if (!g) return; const nu = [e.clientX, e.clientY];
      if (!dro) { if (p.size < 2 && Math.hypot(nu[0] - upphaf[0], nu[1] - upphaf[1]) < 6) return; dro = true; s.classList.add('dreg'); for (const id of p.keys()) d.setPointerCapture(id); }
      p.set(e.pointerId, nu);
      if (p.size === 1) { Object.assign(cam, halda({ x: cam.x + nu[0] - g[0], y: cam.y + nu[1] - g[1], k: cam.k })); mala(); }
      else if (p.size === 2) { const [a, b] = [...p.values()], f = Math.hypot(a[0] - b[0], a[1] - b[1]); if (fj) sudda((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, cam.k * f / fj); fj = f; } });
    for (const t of ['pointerup', 'pointercancel']) d.addEventListener(t, e => { p.delete(e.pointerId); fj = 0; if (!p.size) s.classList.remove('dreg'); });
  }
  addEventListener('pointerup', e => p.delete(e.pointerId));
  $('midar').addEventListener('click', e => { if (dro && e.detail) { e.stopPropagation(); e.preventDefault(); } dro = false; }, true);
  for (const d of [s, $('haus')]) d.addEventListener('click', () => { if (d === s && dro) return; lokad = true; opid ? fara('') : syna(); }); // smellt utan við spjaldið: loka því, en ekki eftir drátt
  s.addEventListener('wheel', e => { e.preventDefault(); cancelAnimationFrame(flug); sudda(e.clientX, e.clientY, cam.k * Math.exp(-Math.max(-120, Math.min(120, e.deltaY)) * (e.ctrlKey ? .01 : .0016))); }, { passive: false });
}
addEventListener('keydown', e => { if (e.key !== 'Escape') return; const [b, inn] = location.hash.slice(1).split('-'); if (inn) fara(b); else if (b) fara(''); });
addEventListener('hashchange', leid);
let breidd = innerWidth;
addEventListener('resize', () => { // á síma breytist hæðin þegar vafrastikan hverfur, þá helst sjónarhornið
  if (innerWidth === breidd) { cancelAnimationFrame(flug); halda(cam); return mala(); }
  breidd = innerWidth; syna(); lysa(); opid ? aHus(opid, 0) : yfirlit(0);
});

const kl = new Date().getHours(), v = geyma.get('birta'); nott = v ? v === 'kvold' : kl >= 18 || kl < 7;
byggja(); lysa(); leid();

/* Vefirnir opnast í nýjum flipa svo þorpið sé alltaf opið */
addEventListener('click', e => { const a = e.target.closest?.('a[href]'); if (a && /^https?:$/.test(a.protocol) && a.host !== location.host) { a.target = '_blank'; a.rel = 'noopener'; } }, true);
