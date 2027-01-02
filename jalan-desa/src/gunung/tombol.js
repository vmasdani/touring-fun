import { simpul } from './bahasa.js';
// Button prompts: which device was used last, and texts that show the button as a drawn key.
// The body class pad-on means a gamepad was used last. A prompt holds the texts for keyboard, gamepad and finger side by side and the CSS (index.html, .kb .gp .nj .jr) shows one of them, so a change of device needs no new text.
const LAKU = { pakai: ['E', 'A', 'Ketuk'], kembali: ['R', 'LB', 'Ketuk Jalan'], peta: ['M', 'Start', 'Ketuk Menu'], turun: ['T', 'L3', 'Ketuk'], hp: ['I', 'Select', 'Ketuk HP'] }; // what to do: key, gamepad button, words for a finger (names of the buttons on the screen)
let nama = 'R3'; const kelas = document.body.classList, buat = (tag, c, ...isi) => { const e = document.createElement(tag); e.className = c; e.append(...isi); return e; };
export function alat(pad) { if (pad) kelas.add('pad-pernah'); /* a gamepad was used: the controls page of a phone shows its column too */ if (kelas.contains('pad-on') !== pad) kelas.toggle('pad-on', pad); }
addEventListener('keydown', (e) => { if (e.code && !e.repeat) alat(false); }, true); addEventListener('pointerdown', () => alat(false), true); // mouse and finger too; some phones send gamepad buttons as keys without a code
addEventListener('gamepaddisconnected', () => { if (![...(navigator.getGamepads?.() || [])].some((p) => p && p.connected !== false)) { alat(false); kelas.remove('pad-pernah'); } });
// fills an element with "Tekan [E] text" or, on a phone, "Ketuk text"; only text nodes, because names and online texts pass through here; they follow a change of language (bahasa.js)
export function ajak(el, laku, text) { const [k, p, j] = LAKU[laku]; el.replaceChildren(buat('span', 'nj', simpul('Tekan'), ' ', buat('kbd', 'kb', k), p === 'L3' ? buat('kbd', 'gp l3', nama.replace('R', 'L')) : buat('kbd', 'gp ' + p, p)), buat('span', 'jr', simpul(j)), ' ', simpul(text)); }
// the same keys without words, for a button on the screen that has one: the phone (hp.js). tahan: the gamepad button is held, which the CSS shows as a bar that fills
export const tanda = (laku, tahan = true) => [buat('kbd', 'kb', LAKU[laku][0]), buat('kbd', 'gp' + (tahan ? ' tahan' : ''), LAKU[laku][1])];
// a stick moved clearly counts as the gamepad, once per move: an axis that rests far out or is held while a key is pressed does not
let jauh = []; export function stik(pad) { for (let i = 0; i < pad.axes.length && i < 4; i++) { const v = Math.abs(pad.axes[i]); if (v < 0.3) jauh[i] = false; else if (v > 0.5 && jauh[i] === false) { jauh[i] = true; tombol(pad); } } }
// a gamepad button was pressed; the stick buttons are called RS and LS on an Xbox pad, R3 and L3 elsewhere
export function tombol(pad) { alat(true); const n = /xbox|xinput/i.test(pad.id) ? 'RS' : 'R3'; if (n === nama) return; nama = n; for (const e of document.querySelectorAll('.r3')) e.textContent = n; for (const e of document.querySelectorAll('.l3')) e.textContent = n.replace('R', 'L'); }
