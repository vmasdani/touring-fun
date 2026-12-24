// flatten pads for stops / landmarks / piers (also used to keep scatter away)
export const pads = [];
export function addPad(x, z, r, h, fall = 18) { pads.push({ x, z, r, h, fall }); }
export function inPad(x, z, extra = 0) {
  for (const p of pads) {
    const dx = x - p.x, dz = z - p.z, R = p.r + extra;
    if (dx * dx + dz * dz < R * R) return true;
  }
  return false;
}
