// Teiknaðir hlutir sem standa inni í húsunum.
export const LITIR = [['#B5443A', '#FFFDF8'], ['#1D5C5A', '#FFFDF8'], ['#F0B23E', '#1B2B3A'], ['#1B2B3A', '#FFFDF8'], ['#a8465f', '#FFFDF8'], ['#3f7285', '#FFFDF8']];
const svg = (vb, s) => `<svg viewBox="${vb}" aria-hidden="true">${s}</svg>`;
const hals = p => svg('0 0 100 126', `<path d="M10 14H90M10 40H90M10 66H90M10 92H90M10 118H90M10 14V118M26 14V118M42 14V118M58 14V118M74 14V118M90 14V118" stroke="#1B2B3A" stroke-width="2.4" fill="none"/><path d="M8 13H92" stroke="#1B2B3A" stroke-width="7"/>` + p.map(([x, y, c]) => `<circle cx="${x}" cy="${y}" r="8" fill="${c}"/>`).join(''));
const R = '#B5443A', G = '#1D5C5A', Y = '#F0B23E', B = '#1B2B3A', K = '#FFFDF8';
export const myndir = {
  Grip: hals([[26, 53, R], [42, 53, R], [58, 27, R]]),
  Skalar: hals([[10, 27, G], [42, 53, G], [26, 79, G], [58, 27, G], [74, 79, G], [90, 53, G]]),
  'Blús': svg('0 0 120 126', [...'IIIIVVIIXVIX'].map((c, i) => `<rect x="${4 + i % 4 * 29}" y="${14 + (i / 4 | 0) * 36}" width="25" height="30" rx="5" fill="${{ I: Y, V: G, X: R }[c]}"/>`).join('')),
  'Prógramm': svg('0 0 120 100', `<rect x="10" y="12" width="100" height="80" rx="8" fill="#e6e0d0"/><path d="M10 34H110V20a8 8 0 0 0-8-8H18a8 8 0 0 0-8 8Z" fill="${R}"/>` + [0, 1, 2, 3, 4, 5, 6, 7].map(i => `<rect x="${20 + i % 4 * 21}" y="${44 + (i >> 2) * 22}" width="15" height="15" rx="4" fill="${[0, 2, 5].includes(i) ? G : K}"/>`).join('')),
  'Nýtt prógramm': svg('0 0 120 100', `<path d="M22 50H98" stroke="${B}" stroke-width="7"/><rect x="18" y="24" width="15" height="52" rx="5" fill="${Y}"/><rect x="87" y="24" width="15" height="52" rx="5" fill="${Y}"/><rect x="6" y="34" width="11" height="32" rx="4" fill="${R}"/><rect x="103" y="34" width="11" height="32" rx="4" fill="${R}"/>`)
};
export const hnykill = i => { const c = [Y, '#7fa86a', '#5E93A6', R][i % 4]; return svg('0 0 100 100', `<circle cx="50" cy="50" r="44" fill="${c}"/><g fill="none" stroke="#1B2B3A" stroke-opacity=".28" stroke-width="3.4" stroke-linecap="round"><path d="M13 34C38 18 66 22 90 52M8 48C34 32 62 38 84 72M10 63C32 50 54 56 72 84M30 14C22 40 30 72 52 92M48 8C38 34 46 62 68 88"/></g><path d="M88 74q14 10 6 22" fill="none" stroke="${c}" stroke-width="5" stroke-linecap="round"/>`); };
const MUNSTUR = [
  ['.....x.....', '....xox....', '...xo.ox...', '....xox....', '.....x.....'], ['x.x.x.x.x.x', '.x.x.x.x.x.', 'ooooooooooo', '.x.x.x.x.x.', 'x.x.x.x.x.x'],
  ['x...x.x...x', '.x.x...x.x.', '..x..o..x..', '.x.x...x.x.', 'x...x.x...x'], ['..x...x...x', '.xxx.xxx.xx', 'xx.xxx.xxx.', '.o...o...o.', 'ooo.ooo.ooo'], ['x..x..x..x.', '...........', '.o..o..o..o', '...........', 'x..x..x..x.']];
export const prjonles = i => {
  const gr = ['#6d7f88', R, '#e4d8c2', G, '#8a6a52', '#c98a22', '#3a4d5c', '#a8465f', '#7a5a49', '#5E93A6'][i % 10], x = gr === '#e4d8c2' ? '#5b4636' : K, o = gr === R || gr === '#a8465f' ? B : Y, m = MUNSTUR[i % 5];
  let s = '';
  for (let r = 0; r < 11; r++) for (let c = 0; c < 11; c++) { const t = r > 2 && r < 8 ? m[r - 3][c] : '.'; s += `<path d="M${c * 10} ${r * 9}l5 5 5-5v7l-5 5-5-5Z" fill="${t === 'x' ? x : t === 'o' ? o : gr}"/>`; }
  return svg('0 0 110 104', `<rect width="110" height="104" fill="${gr}"/><g stroke="#000" stroke-opacity=".13" stroke-width=".8">${s}</g>`);
};
const himinn = (a, s) => svg('0 0 100 100', `<rect width="100" height="100" fill="${a}"/>${s}`), fjall = '<path d="M-4 84 26 46 44 68 66 36 106 84V104H-4Z" fill="#5b7f8a"/><path d="M66 36 55 52l6-2 5 6 6-6 6 3Z" fill="#fff"/>';
export const gluggar = {
  'Veður': himinn('#8fcbd8', `<circle cx="66" cy="34" r="15" fill="${Y}"/><g fill="#fff"><ellipse cx="44" cy="56" rx="30" ry="12"/><circle cx="36" cy="47" r="13"/><circle cx="54" cy="44" r="15"/></g><path d="M30 74l-4 10M46 74l-4 10M62 74l-4 10" stroke="${B}" stroke-width="4" stroke-linecap="round"/>`),
  'Færð': himinn('#cfe6ea', `${fjall}<path d="M0 78H100V100H0Z" fill="#8dbf6a"/><path d="M34 100 48 74h6l14 26Z" fill="${B}"/><path d="M51 78v4M51 87v5M51 96v4" stroke="${Y}" stroke-width="2.6"/>`),
  'Jörðin': himinn('#0f2038', `<circle cx="50" cy="50" r="31" fill="#4f9fc0"/><path d="M32 30q14-8 20 2t-8 12-4 16-12-2-6-16ZM58 44q14-4 20 6t-8 20-12-6-6-14Z" fill="#8dbf6a"/><g fill="#fff"><circle cx="12" cy="30" r="1.6"/><circle cx="86" cy="18" r="1.8"/><circle cx="88" cy="80" r="1.5"/><circle cx="22" cy="84" r="1.4"/></g>`),
  'Sólin': himinn('#fbd9a0', `<circle cx="50" cy="58" r="20" fill="${Y}"/><path d="M50 28V18M28 36l-7-7M72 36l7-7M20 58H10M80 58h10" stroke="${R}" stroke-width="4.5" stroke-linecap="round"/><path d="M0 70H100V100H0Z" fill="#3f93a3"/><path d="M36 78H64M42 86H58" stroke="#fbe6bd" stroke-width="3" stroke-linecap="round"/>`),
  'Tunglið': himinn('#1a2f50', `<circle cx="50" cy="50" r="27" fill="#fdf3d2"/><circle cx="38" cy="44" r="25" fill="#1a2f50"/><g fill="#fff"><circle cx="24" cy="28" r="1.8"/><circle cx="34" cy="70" r="1.5"/><circle cx="84" cy="24" r="1.6"/></g>`),
  'Flóðatafla': himinn('#bfe0e4', `<path d="M50 14V76" stroke="${B}" stroke-width="7"/><path d="M50 26h12M50 38h9M50 50h12" stroke="${B}" stroke-width="3.4"/><path d="M0 62q12-9 25 0t25 0 25 0 25 0V100H0Z" fill="#3f93a3"/><path d="M0 78q12-9 25 0t25 0 25 0 25 0V100H0Z" fill="#2a7486"/>`),
  'Jarðhræringar': himinn('#e9d6a4', `<path d="M0 62H100V100H0Z" fill="#94836b"/><path d="M46 62l8 12-10 8 9 18" stroke="${B}" stroke-width="4" fill="none"/><path d="M6 38H26l5-13 8 28 8-40 8 38 6-13H94" stroke="${R}" stroke-width="4" fill="none" stroke-linejoin="round" stroke-linecap="round"/>`),
  'Norðurljós': himinn('#10213f', `<path d="M-2 40C20 16 40 56 62 26S90 20 104 14V34C88 40 80 44 64 54S24 48-2 66Z" fill="#6df2b4" opacity=".75"/><path d="M-2 28C24 8 46 40 66 14S92 8 104 4V14C84 24 76 24 64 36S22 36-2 48Z" fill="#a88bf0" opacity=".5"/><path d="M-4 88 26 60 44 76 66 54 106 88V104H-4Z" fill="#24406b"/>`)
};
const l = (d, a = '') => `<path d="${d}" fill="none" stroke="${B}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" ${a}/>`;
export const verkfaeri = {
  'Tölvuaðstoð': svg('0 0 80 80', `<rect x="10" y="14" width="60" height="42" rx="6" fill="#8fcbd8"/>${l('M10 20a6 6 0 0 1 6-6H64a6 6 0 0 1 6 6V50a6 6 0 0 1-6 6H16a6 6 0 0 1-6-6ZM28 70H52M40 56V70')}`),
  'Net og Wi‑Fi': svg('0 0 80 80', `${l('M10 32a43 43 0 0 1 60 0M21 44a27 27 0 0 1 38 0')}<path d="M31 55a13 13 0 0 1 18 0" fill="none" stroke="${G}" stroke-width="5" stroke-linecap="round"/><circle cx="40" cy="66" r="5" fill="${R}"/>`),
  Rafmagn: svg('0 0 80 80', `<path d="M45 8 18 46H38L33 72 62 32H42Z" fill="${Y}" stroke="${B}" stroke-width="5" stroke-linejoin="round"/>`),
  'Fyrir fyrirtæki': svg('0 0 80 80', `<path d="M14 70V24L40 10 66 24V70Z" fill="#9cc5b5"/>${l('M14 70V24L40 10 66 24V70ZM34 70V54H46V70M28 34H32M48 34H52M28 44H32M48 44H52')}`),
  'Hafðu samband': svg('0 0 80 80', `<rect x="9" y="20" width="62" height="42" rx="6" fill="#f2c9b8"/>${l('M9 26a6 6 0 0 1 6-6H65a6 6 0 0 1 6 6V56a6 6 0 0 1-6 6H15a6 6 0 0 1-6-6ZM12 25 40 45 68 25')}`)
};
