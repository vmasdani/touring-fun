// Keyboard + gamepad merged into one action state.
const keys = new Set();
const pressedOnce = new Set();
let mouseDX = 0, mouseDY = 0, dragging = false, wheel = 0;
export let lastDevice = 'keyboard';
export let anyInput = false;

function isTyping(e) {
  const t = e.target;
  return t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.tagName === 'SELECT');
}
window.addEventListener('keydown', (e) => {
  if (isTyping(e)) return;
  if (!keys.has(e.code)) pressedOnce.add(e.code);
  keys.add(e.code);
  anyInput = true; lastDevice = 'keyboard';
  if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space'].includes(e.code)) e.preventDefault();
});
window.addEventListener('keyup', (e) => keys.delete(e.code));
window.addEventListener('blur', () => keys.clear());

export function bindMouse(el) {
  el.addEventListener('mousedown', (e) => { dragging = true; anyInput = true; e.preventDefault(); });
  window.addEventListener('mouseup', () => (dragging = false));
  window.addEventListener('mousemove', (e) => { if (dragging) { mouseDX += e.movementX; mouseDY += e.movementY; } });
  el.addEventListener('wheel', (e) => { wheel += Math.sign(e.deltaY); }, { passive: true });
  el.addEventListener('contextmenu', (e) => e.preventDefault());
}

const DZ = 0.15;
const dz = (v) => (Math.abs(v) < DZ ? 0 : (v - Math.sign(v) * DZ) / (1 - DZ));

const prevPad = [];
const padPressed = new Set();

export const actions = {
  throttle: 0, brake: 0, steer: 0, camX: 0, camY: 0, mouseDX: 0, mouseDY: 0, dragging: false, wheel: 0,
  moveX: 0, moveZ: 0, moveY: 0,
  pressed: new Set(), // edge-triggered action names this frame
};

const KEYMAP = {
  interact: ['KeyE', 'Enter'], switchBike: ['KeyQ'], radioPrev: ['BracketLeft'], radioNext: ['BracketRight'],
  weather: ['KeyF'], photo: ['KeyP'], pause: ['Escape'], horn: ['KeyH'], time: ['KeyT'], map: ['KeyM'],
  radioOff: ['Backslash'], camReset: ['KeyC'], shot: ['KeyK'], hud: ['KeyU'],
};
const PADMAP = { interact: 0, switchBike: 3, radioPrev: 4, radioNext: 5, weather: 12, photo: 8, pause: 9, horn: 10, time: 13, map: 14, camReset: 11, shot: 1 };

export function pollInput() {
  const k = (c) => keys.has(c);
  let thr = (k('KeyW') || k('ArrowUp')) ? 1 : 0;
  let brk = (k('KeyS') || k('ArrowDown') || k('Space')) ? 1 : 0;
  let st = ((k('KeyD') || k('ArrowRight')) ? 1 : 0) - ((k('KeyA') || k('ArrowLeft')) ? 1 : 0);
  let camX = 0, camY = 0;
  let mvx = st, mvz = thr - brk, mvy = (k('KeyR') ? 1 : 0) - (k('KeyF') ? 1 : 0);
  actions.pressed.clear();
  for (const [name, codes] of Object.entries(KEYMAP)) if (codes.some((c) => pressedOnce.has(c))) actions.pressed.add(name);
  pressedOnce.clear();

  const pads = navigator.getGamepads ? navigator.getGamepads() : [];
  for (const gp of pads) {
    if (!gp || !gp.connected) continue;
    const b = (i) => (gp.buttons[i] ? gp.buttons[i].value : 0);
    const ax = (i) => dz(gp.axes[i] || 0);
    const t = b(7), br = b(6), sx = ax(0);
    if (t > 0.05 || br > 0.05 || Math.abs(sx) > 0 || Math.abs(ax(2)) > 0) { lastDevice = 'gamepad'; anyInput = anyInput || t > 0.05 || gp.buttons.some((x) => x.pressed); }
    thr = Math.max(thr, t); brk = Math.max(brk, br);
    if (Math.abs(sx) > Math.abs(st)) st = sx;
    camX += ax(2); camY += ax(3);
    mvx += sx; mvz += -ax(1); mvy += b(5) - b(4);
    const prev = prevPad[gp.index] || [];
    for (const [name, idx] of Object.entries(PADMAP)) {
      const now = gp.buttons[idx] && gp.buttons[idx].pressed;
      if (now && !prev[idx]) { actions.pressed.add(name); anyInput = true; }
    }
    prevPad[gp.index] = gp.buttons.map((x) => x.pressed);
  }
  actions.throttle = Math.min(1, thr);
  actions.brake = Math.min(1, brk);
  actions.steer = Math.max(-1, Math.min(1, st));
  actions.camX = camX; actions.camY = camY;
  actions.mouseDX = mouseDX; actions.mouseDY = mouseDY; mouseDX = 0; mouseDY = 0;
  actions.dragging = dragging;
  actions.wheel = wheel; wheel = 0;
  actions.moveX = Math.max(-1, Math.min(1, mvx));
  actions.moveZ = Math.max(-1, Math.min(1, mvz));
  actions.moveY = Math.max(-1, Math.min(1, mvy));
  actions.shift = k('ShiftLeft') || k('ShiftRight');
  return actions;
}
export const isDown = (code) => keys.has(code);
void padPressed;
