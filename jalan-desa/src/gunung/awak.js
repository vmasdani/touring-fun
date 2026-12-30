// The people on the bike: what the rider is (opt.diri), who rides along (opt.bonceng) and the colour of the passenger's helmet (opt.helmB), and the one short word that carries all three in the look of online mode.
// The shapes are made elsewhere: wanita.js turns the rider and the figure on foot into a woman, bonceng.js seats the passenger. Full riding gear is always worn; only build, hair and headscarf tell the kinds apart.
export const SOSOK = { pria: 'Pria', wanita: 'Wanita', hijab: 'Wanita berhijab' }; // kind -> name in the menu. wanita: long hair below the helmet; hijab: a headscarf under the helmet that covers the neck
export const TANPA = 'tanpa'; // opt.bonceng without a passenger; otherwise a key of SOSOK
export const DIRI = { Pria: [['pria']], Wanita: [['wanita', 'Rambut panjang'], ['hijab', 'Berhijab']] }, BONCENG = { Tanpa: [[TANPA]], ...DIRI }; // the menu rows for choice() of main.js: the kind first, then the variation
const HURUF = { pria: 'p', wanita: 'w', hijab: 'h', [TANPA]: 'x' }, BALIK = Object.fromEntries(Object.entries(HURUF).map(([k, v]) => [v, k]));
// the look word: rider, passenger, a dot, the passenger's helmet ('wp.merah'). sendiri: nobody rides along now (in the race suit)
export const kataAwak = (opt, sendiri) => HURUF[opt.diri] + HURUF[sendiri ? TANPA : opt.bonceng] + '.' + opt.helmB;
// and back. The word comes from another player's computer: only known letters and helmets count. helms: the table of helmet colours
export function bacaAwak(w, helms) { const s = typeof w === 'string' ? w : '', d = BALIK[s[0]], b = BALIK[s[1]], h = s.slice(3); return { diri: d && d !== TANPA ? d : 'pria', bonceng: b || TANPA, helmB: s[2] === '.' && Object.hasOwn(helms, h) ? h : 'putih' }; }
