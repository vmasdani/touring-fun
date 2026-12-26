// First person camera: where the rider's eyes are on each motorcycle and how far down they look, so that the cockpit shows on every bike.
// Both are measured once on the rider's model (rl_<bike>.glb) when it is loaded: the helmet is the top of the model, the grips are where the hands are.
// The eye sits a little behind and above the middle of the helmet: from the real eye the grips are 60 to 75 degrees down and no screen shows them.
// The head moves with every pose of the rider (lean, crouch, braking, foot down), so `d` holds how far each shape moves it.
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
export const BACK = 0.1; // the camera is this far behind the middle of the helmet, against the direction it looks in: it swings round the head like the eyes of a turning head would, only from behind
const HELM = 0.24, EYE = 0.125, UP = 0.03, GRIP = 0.62, MIN = 0.1, MAX = 0.27; // helmet: this much of the top of the model; eyes below its top; the camera above them; grips this far below the middle of the picture (rad); least and most look down (rad)
export const KEPALA = 0.24; // the rider's and the jacket's material do not draw what is nearer than this to the middle of the head (m): helmet, visor and neck. The shoulders stay whole.
export function mata(g) { // g: the geometry of a rider; returns { y, z: middle of the head in the bike's space, d: move of the head per shape, t: look down in rad }
  if (g.userData.mata) return g.userData.mata; const p = g.attributes.position, M = g.morphAttributes.position || [], n = p.count, d = new Float32Array(M.length * 3); let top = -9, z0 = 9, z1 = -9, k = 0, hz = -9, hy = 0, hn = 0, gz = 0;
  for (let i = 0; i < n; i++) top = Math.max(top, p.getY(i));
  for (let i = 0; i < n; i++) { const y = p.getY(i), z = p.getZ(i); if (y > top - HELM) { k++; z0 = Math.min(z0, z); z1 = Math.max(z1, z); for (let j = 0; j < M.length; j++) { d[j * 3] += M[j].getX(i); d[j * 3 + 1] += M[j].getY(i); d[j * 3 + 2] += M[j].getZ(i); } } else if (Math.abs(p.getX(i)) > 0.15 && y > 0.8) hz = Math.max(hz, z); }
  for (let i = 0; i < n; i++) if (Math.abs(p.getX(i)) > 0.15 && p.getY(i) > 0.8 && p.getY(i) <= top - HELM && p.getZ(i) > hz - 0.09) { hn++; hy += p.getY(i); gz += p.getZ(i); } // the hands: the foremost 9 cm of the arms
  for (let j = 0; j < d.length; j++) d[j] /= k || 1; const y = top - EYE + UP, z = (z0 + z1) / 2;
  return (g.userData.mata = { y, z, d, t: hn ? clamp(Math.atan2(y - hy / hn, gz / hn - z + BACK) - GRIP, MIN, MAX) : MIN });
}
