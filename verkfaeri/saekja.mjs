// Les undirsíður úr kóða vefjanna og skrifar gogn.js.
// node verkfaeri/saekja.mjs <mappa með *-vefur geymslunum>
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm'; import { pathToFileURL } from 'node:url';
const rot = path.resolve(process.argv[2] || '..'), les = p => fs.readFileSync(path.join(rot, p), 'utf8');
const safn = (vefur, breyta) => { const c = {}; vm.createContext(c); vm.runInContext(les(vefur + '/data.js') + `;out={S:${breyta},C:CLASSES}`, c); return c.out; };
const isl = new Intl.Collator('is');
const prjon = (await import(pathToFileURL(path.join(rot, 'prjon-vefur/content/verkefni.js')))).default.map(p => ({ t: p.n, u: `/verkefni/${p.id}/`, stig: p.stig }));
const rod = ['fyrstu-skrefin', 'audvelt', 'midlungs', 'krefjandi'];
const hekl = fs.readdirSync(path.join(rot, 'hekl-vefur/content/verkefni')).map(f => JSON.parse(les('hekl-vefur/content/verkefni/' + f)))
  .sort((a, b) => rod.indexOf(a.stig) - rod.indexOf(b.stig) || a.rod - b.rod).map(p => ({ t: p.n, u: `/verkefni/${p.id}/`, stig: p.stig }));
const yoga = safn('yoga-vefur', 'POSES'), styrkur = safn('styrkur-vefur', 'EX');
const listi = (S, for_) => Object.entries(S).map(([k, v]) => ({ t: v.is, u: `/#${for_}-${k}` })).sort((a, b) => isl.compare(a.t, b.t));
const timar = C => C.map(c => ({ t: c.is, u: `/#timi-${c.id}`, s: `${c.min} mín.` }));
const l = s => s.trim().split('\n').map(x => { const [t, u, s] = x.trim().split(' | '); return s ? { t, u, s } : { t, u }; });
const stigin = l(`Fyrstu skrefin | /fyrstu-skrefin/
Auðvelt | /audvelt/
Miðlungs | /midlungs/
Krefjandi | /krefjandi/`);

const HUS = [
{ id: 'strengir', nafn: 'Strengjahúsið', len: 'gitar.kerfi.pro', flokkur: 'Tónlist', um: 'Lærðu á gítar, frá fyrsta gripi að fyrsta lagi. Á pallinum er alltaf einhver að spila.', inn: 'Gakktu að veggnum og veldu þér kafla, lag eða grip.', x: 330, y: 330, px: 300, py: 186, hopar: [
  { n: 'Námsleiðin er gítarháls', g: 'hals', allt: '/namsleid/', i: l(`Gítarinn og stillingin | /kennsla/stilling/
Fyrstu gripin | /kennsla/fyrstu-gripin/
Taktur og ásláttur | /kennsla/taktur-og-aslattur/
Nóturnar á hálsinum | /kennsla/notur-a-halsinum/
Dúrskalinn | /kennsla/durskalinn/
Hvernig grip verða til | /kennsla/hvernig-grip-verda-til/
Hljómagangar | /kennsla/hljomagangar/
12 takta blús | /kennsla/tolf-takta-blus/
Pentatónískur skali | /kennsla/pentatonik/
Þvergrip og kraftgrip | /kennsla/thvergrip/
Moll | /kennsla/moll/
Kirkjutóntegundir | /kennsla/kirkjutontegundir/`) },
  { n: 'Lögin standa í hillunni', g: 'plotur', allt: '/log/', i: l(`Krummavísur | /log/krummavisur/
Heims um ból | /log/heims-um-bol/
Á Sprengisandi | /log/a-sprengisandi/
Sofðu unga ástin mín | /log/sofdu-unga-astin-min/
Stál og hnífur | /log/stal-og-hnifur/
Rómeó og Júlía | /log/romeo-og-julia/
Frankie and Johnny | /log/frankie-and-johnny/
Sweet Home Chicago | /log/sweet-home-chicago/
Key to the Highway | /log/key-to-the-highway/
The Thrill Is Gone | /log/the-thrill-is-gone/
Amazing Grace | /log/amazing-grace/`) },
  { n: 'Uppflettingar hanga á veggnum', g: 'myndir', i: l(`Grip | /grip/ | Öll gripin
Skalar | /skalar/ | Um allan háls
Blús | /blus/ | Tólf taktar`) }] },
{ id: 'amma', nafn: 'Ömmukot', len: 'hekl.kerfi.pro', flokkur: 'Handverk', um: 'Lærðu að hekla á íslensku. Veggirnir eru úr ömmuferningum og hnykillinn bíður við dyrnar.', inn: 'Veldu þér ferning á veggnum eða hnykil úr körfunni.', x: 275, y: 510, px: 346, py: 412, hopar: [
  { n: 'Verkefnin hanga á veggnum', g: 'ferningar', i: hekl }, { n: 'Hnyklar í körfunni', g: 'hnyklar', i: stigin },
  { n: 'Bækur á borðinu', g: 'baekur', i: l(`Allt um hekl | /allt-um-hekl/
Orðalisti | /ordalisti/`) }] },
{ id: 'lopi', nafn: 'Lopasel', len: 'prjon.kerfi.pro', flokkur: 'Handverk', um: 'Lærðu að prjóna á íslensku, frá fyrstu lykkju upp í lopapeysu. Kindurnar eru á beit við húsið.', inn: 'Prjónles á snúrunni, lopi í körfunni og kaffi á könnunni.', x: 525, y: 640, px: 478, py: 512, hopar: [
  { n: 'Verkefnin hanga á snúrunni', g: 'prjonles', i: prjon }, { n: 'Lopi í körfunni', g: 'hnyklar', i: stigin },
  { n: 'Bækur á borðinu', g: 'baekur', i: l(`Allt um prjón | /allt-um-prjon/
Orðalisti | /ordalisti/`) }] },
{ id: 'afl', nafn: 'Aflraunahlaðan', len: 'styrkur.kerfi.pro', flokkur: 'Hreyfing', um: 'Styrktaræfingar til að gera heima, með handlóðum, teygjum eða bara líkamanum.', inn: 'Taktu lóð úr rekkanum eða finndu þér æfingu.', x: 940, y: 625, px: 880, py: 492, hopar: [
  { n: 'Æfingatímar í lóðarekkanum', g: 'lod', allt: '/#timar', i: timar(styrkur.C) },
  { n: 'Á töflunni', g: 'myndir', i: l(`Prógramm | /#programm | Prógrömm og æfingadagbók
Nýtt prógramm | /#nytt | Settu saman þína viku`) },
  { n: 'Æfingasafnið', g: 'midar', allt: '/#safn-allt', i: listi(styrkur.S, 'aefing') }] },
{ id: 'kyrrd', nafn: 'Kyrrðarskálinn', len: 'yoga.kerfi.pro', flokkur: 'Hreyfing', um: 'Yogastöður með teikningum og myndböndum, og heilir tímar til að fylgja.', inn: 'Rúllaðu út dýnu og veldu tíma eða stöðu.', x: 1174, y: 470, px: 1174, py: 352, hopar: [
  { n: 'Tímarnir liggja á gólfinu', g: 'dynur', allt: '/#timar', i: timar(yoga.C) },
  { n: 'Stöðusafnið', g: 'midar', allt: '/#safn', i: listi(yoga.S, 'stada') }] },
{ id: 'thor', nafn: 'Þórshóll', len: 'vedur.kerfi.pro', flokkur: 'Veður', um: 'Veður, færð og himinninn. Á kvöldin sjást norðurljósin best héðan af hólnum.', inn: 'Átta gluggar, hver með sitt útsýni.', x: 1063, y: 215, px: 925, py: 205, hopar: [
  { n: 'Gluggarnir í hvelfingunni', g: 'gluggar', i: l(`Veður | /#vedur
Færð | /#faerd
Jörðin | /#jordin
Sólin | /#solarhaed
Tunglið | /#tunglid
Flóðatafla | /#flodatafla
Jarðhræringar | /#jardhraeringar
Norðurljós | /#nordurljos`) }] },
{ id: 'kontor', nafn: 'Kontórinn', len: 'bokhald.kerfi.pro', flokkur: 'Rekstur', um: 'Leiðarvísir um bókhald, laun og skatta fyrir þá sem reka eigið einstaklings ehf.', inn: 'Allt er í möppum. Dragðu eina út úr hillunni.', x: 680, y: 195, px: 690, py: 64, hopar: [
  { n: 'Möppurnar í hillunni', g: 'moppur', i: l(`Dagatal | /#dagatal
Hvert fara peningarnir? | /#grunnur
Starfið þitt | /#starf
Mánaðarlaun | /#manadarlaun
Hvað á ég að rukka? | /#rukka
Daglegur rekstur | /#daglegt
VSK af innkaupum | /#innskattur
Kostnaður og reikningar | /#reikningar
Borga minna | /#spara
Að byrja | /#byrja
Verkin | /#verkin
Reikna laun | /#laun
Færa bókhald | /#faersla
Hvað ber að varast | /#varast
Vanskil | /#vanskil
Orðskýringar | /#ord
Heimildir | /#heimildir`) }] },
{ id: 'verk', nafn: 'Verkstæðið', len: 'kerfi.pro', flokkur: 'Rekstur', um: 'Aðstoð við tölvur, net og rafmagn. Héðan liggja ljósastrengir í öll hin húsin.', inn: 'Verkfærin hanga á sínum stað. Hvað vantar þig?', x: 720, y: 385, px: 660, py: 322, hopar: [
  { n: 'Verkfæraveggurinn', g: 'verkfaeri', i: l(`Tölvuaðstoð | /#thjonusta
Net og Wi‑Fi | /#thjonusta
Rafmagn | /#thjonusta
Fyrir fyrirtæki | /#fyrirtaeki
Hafðu samband | /#samband`) }] }];
fs.writeFileSync('gogn.js', '// Búið til af verkfaeri/saekja.mjs\nexport const HUS = ' + JSON.stringify(HUS, null, 1) + ';\n');
for (const h of HUS) console.log(h.nafn, h.hopar.map(x => x.i.length).join(' + '));
