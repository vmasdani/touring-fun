// The knobs of what a picture costs. DASAR = the game as it is at Rendah, Sedang and Tinggi. RINGAN = what "Ultra ringan" changes, for phones that are too slow even for Rendah.
// PONSEL = what a phone or tablet changes at every level: smaller pictures only, because its browser throws the whole game out of graphics memory (the picture goes white) when they get too many.
// H = the values in force: DASAR, then PONSEL, then RINGAN over it. They are read once, when the page loads, and never change after that: some are written into the shaders or set the number of lights, so the level is taken up or left with a reload (pilihGrafik in main.js).
// Every knob can be turned alone, at any level, by the address: ?hemat=bayangan:0,tanaman:0.4 . The words ringan, ponsel and dasar in that list force a table for that load (dasar = a desktop); nothing is stored.
// No imports: every module may use this one. It reads the stored options by itself (main.js: store, field grafik).
export const DASAR = {
  prMaks: 1.5, prMin: 0.6, // highest and lowest render scale (canvas pixels per CSS pixel) the loop in main.js may choose
  sampel: 2, // samples per pixel of the scene target (pasca.js)
  langsung: 0, // 1 = the scene is drawn straight to the canvas: no target, no samples, no sharpening, no motion blur
  tanaman: 1, dekat: 45, // share of the plant cards kept beyond `dekat` metres (veg.js). The cards that go shrink away between `dekat` and 1.4 times that: at 45 m the player sees trees grow while riding up to them, so RINGAN thins from 160 m, which costs nothing measurable (most of what goes stands farther off)
  semak: 1, // share of the low plants (grass, ferns, bushes below 1.5 m) kept at any distance
  potong: 0, // 1 = groups of plants outside the view are not sent to the graphics chip
  bayangan: 2048, halus: 2, // size of the shadow map of the sun, 0 = no shadows; filter: 2 soft, 1 plain, 0 hard
  lampu: 5, // real street lamp lights; the painted discs (tapak.js) do the rest
  cakram: 1, // strength of those discs
  jauh: 2600, // far end of the camera, metres (the ring of far mountains stands at 1,500). 1,700 saved no draw call at all, so RINGAN leaves it
  mobil: 999, orang: 240, // most vehicles (compare the 26 and 52 of the menu); metres up to which people are drawn
  aniso: 16, // most anisotropic filtering
  tekstur: 0, // longest side of a photograph in pixels, for models, ground and road (tekstur.js); 0 = as it is
  motor: 0, // the same for the bikes to ride: close to the camera, with small lettering and dials
  atlas: 1, // side of the sheets that hold many small pictures: plants (4,096 pixels) and far mountains (4,096)
  papan: 1, // the same for the sheets with writing on them: walls and road signs (2,048), shop fronts (two of 3,072)
  langit: 2048, kubus: 256, // width of the four sky pictures; size of the light maps made from them (without pantul only their dullest part is read, and that is the same at 64)
  rinci: 1, // 0 = the close-range detail of the ground (rinci.js) is not loaded; Rendah does not show it either
  pantul: 1, // 0 = no reflections of the sky: wet roads, chrome and glass turn matt
  derau: 1, // 0 = the noise of the ground and road shaders comes from the small picture of awan.js instead of being worked out per pixel
};
export const PONSEL = { tekstur: 512, motor: 1024, atlas: 0.5, papan: 0.75, langit: 1024, kubus: 128 }; // every knob named here must be in RINGAN too
export const RINGAN = { prMaks: 1, prMin: 0.5, sampel: 0, langsung: 1, tanaman: 0.4, dekat: 160, semak: 0.5, potong: 1, bayangan: 0, lampu: 0, cakram: 1.8, mobil: 14, orang: 120, aniso: 2, pantul: 0, derau: 0, tekstur: 256, motor: 512, atlas: 0.5, papan: 0.5, langit: 1024, kubus: 64, rinci: 0 };
const kata = (() => { try { return (new URLSearchParams(location.search).get('hemat') || '').split(',').filter(Boolean); } catch { return []; } })();
const simpan = () => { try { return JSON.parse(localStorage.getItem('jalan-gunung'))?.grafik; } catch { return null; } }; // private mode, or no browser at all
const tangan = () => { try { return matchMedia('(pointer: coarse)').matches || (navigator.maxTouchPoints > 0 && /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent)); } catch { return false; } };
export const uji = kata.length > 0; // the address turns knobs: nothing is measured or stored by itself
export const ringan = kata.includes('ringan') || (!kata.includes('dasar') && simpan() === 'ringan');
export const ponsel = kata.includes('ponsel') || (!kata.includes('dasar') && tangan()); // the same test as for the touch controls in main.js: phones and tablets, not a laptop with a touch screen (its main pointer is the touchpad)
export const H = { ...DASAR, ...(ponsel ? PONSEL : {}), ...(ringan ? RINGAN : {}) };
for (const k of kata) { const [n, v] = k.split(':'); if (n in DASAR && v !== undefined && isFinite(+v)) H[n] = +v; else if (!['ringan', 'ponsel', 'dasar'].includes(n)) console.warn('hemat: unknown knob', k); }
if (H.langsung) H.sampel = 0;
