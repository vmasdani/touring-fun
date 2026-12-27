// Leaning by tilting the phone (user's wish; switched like auto steer, main.js setGyro). The phone is held in landscape and turned like a handlebar, about the line from the eye into the screen.
// The input is the angle between "down" and the bottom of the picture. Down is worked out from beta and gamma of deviceorientation (W3C: R = Rz(alpha) Rx(beta) Ry(gamma), so down in the phone's own axes,
// x to its right and y to its top when held upright, is [cos b sin g, -sin b, -cos b cos g]). Not from devicemotion: iOS and Android give gravity there with opposite signs.
// The angle is absolute, so there is nothing to calibrate, and it does not matter how far the phone is tipped back, as long as it does not lie flat.
const R = Math.PI / 180, MATI = 2, PENUH = 30; // degrees: nothing below MATI, full lean at PENUH
export class Gyro {
  constructor() { this.x = 0; this.ok = false; this.on = false; this.h = (e) => this.baca(e); }
  // turned by the angle of the screen (90: the phone's top is at the left), down becomes [sx, sy] in the picture: x to the right, y up
  baca(e) {
    if (e.beta == null || e.gamma == null) return; this.ok = true; const b = e.beta * R, g = e.gamma * R, dx = Math.cos(b) * Math.sin(g), dy = -Math.sin(b), a = (screen.orientation?.angle ?? window.orientation ?? 0) * R, sx = dx * Math.cos(a) - dy * Math.sin(a), sy = dx * Math.sin(a) + dy * Math.cos(a);
    if (Math.hypot(sx, sy) < 0.2) { this.x *= 0.85; return; } /* lying almost flat: the angle means nothing, the bike comes upright */ const d = Math.atan2(sx, -sy) / R /* clockwise is positive: lean right */, v = Math.sign(d) * Math.min(1, Math.max(0, (Math.abs(d) - MATI) / (PENUH - MATI))); this.x += (v - this.x) * 0.4; // a little smoothing: the sensor jitters
  }
  // must be called from a tap: an iPhone asks the rider for leave there. false: no sensor, or leave refused
  async nyala() { if (this.on) return true; const D = window.DeviceOrientationEvent; if (!D) return false; if (D.requestPermission) { try { if ((await D.requestPermission()) !== 'granted') return false; } catch { return false; } } addEventListener('deviceorientation', this.h); this.on = true; return true; }
  mati() { removeEventListener('deviceorientation', this.h); this.on = this.ok = false; this.x = 0; }
}
