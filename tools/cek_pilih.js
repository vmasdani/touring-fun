// Probe for the bike selection screen (pilih.js) with its tabs Warna, Modifikasi and Bagasi: opens it from the start menu and presses keys.
//   python tools/shot.py --port 8101 --place kelok --path "/?motor=cb&tekan=KeyC,ArrowDown,ArrowRight,ArrowRight" --js @tools/cek_pilih.js --out .work/shots/pilih.png
// tekan: key codes pressed one after another once the screen is open (KeyC opens the tabs, Escape leaves them, Enter presses the chosen button);
//        pad0..pad15 presses that button of a made-up gamepad instead (3 = Y, 1 = B, 0 = A, 4 and 5 = LB and RB, 12..15 = D-pad up, down, left, right).
// motor: the bike to begin with. jeda: ms between the keys (250). en=1: in English. Returns what is open, chosen and stored after every key.
const g = window.__g, q = new URLSearchParams(location.search), tunggu = (ms) => new Promise((r) => setTimeout(r, ms)), $ = (id) => document.getElementById(id);
if (q.get('motor')) await g.setBike(q.get('motor')); if (q.get('en') && document.documentElement.lang !== 'en') $('bhs').click();
g.toMenu(); await tunggu(600); $('motorGo').click(); await tunggu(900);
const pad = { connected: true, mapping: 'standard', axes: [0, 0, 0, 0], buttons: Array.from({ length: 17 }, () => ({ pressed: false, value: 0 })) }; let pakaiPad = false;
const kini = () => { const e = document.querySelector('button.sel'), p = $('pilih'); return { tab: p.dataset.t || null, di: e ? (e.id || e.parentElement.id) + ':' + (e.dataset.k || e.value || e.textContent.trim()) : null, bike: g.opt.bike, modif: JSON.stringify(g.modifOf(g.opt.bike)), boks: g.opt.boks, samping: g.opt.samping, state: g.G.state }; };
const L = [kini()];
for (const c of (q.get('tekan') || '').split(',').filter(Boolean)) {
  if (c.startsWith('pad')) { if (!pakaiPad) { pakaiPad = true; navigator.getGamepads = () => [pad]; await tunggu(120); } const b = pad.buttons[+c.slice(3)]; b.pressed = true; b.value = 1; await tunggu(90); b.pressed = false; b.value = 0; }
  else if (c === 'Enter') document.querySelector('button.sel')?.click(); else { dispatchEvent(new KeyboardEvent('keydown', { code: c, bubbles: true })); dispatchEvent(new KeyboardEvent('keyup', { code: c })); }
  await tunggu(+q.get('jeda') || 250); L.push({ key: c, ...kini() });
}
await tunggu(900); return L.map((o) => JSON.stringify(o)).join('\n');
