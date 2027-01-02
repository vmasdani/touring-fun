// The passenger ("bonceng") behind the rider: a figure of the people (model 2 with a helmet, wanita.js for the women) in the rider's gear, seated in code. Looks only: the bike rides the same with or without.
// Hands hold the grab rail or the edge of the seat behind the hips (on a sport bike, where that is out of reach, they rest on the thighs), the upper body leans forward towards the rider and sways with throttle and brake. The figure moves with the frame of the bike and never leans by itself.
// Every pose is three rows of bone matrices (leaning back, at rest, forward) in one picture for all bikes and kinds; the shader of people.js blends between them, so nothing is worked out per frame.
// The rows of a bike are written when it is first shown with a passenger. The same picture holds the standing clip for the time the rider is on foot.
import * as THREE from 'three';
import { material } from '../fleet.js';
import { pejalan } from './orang.js';
import { skinned } from './people.js';
import { SKALA, sosokBerdiri } from './wanita.js';
import { helmUntuk, idHelm } from './helm.js';
// The place on each bike, in the bike's space (+z forward, +x left, metres). A bike without a row carries no passenger: the delivery scooter `kurir` has a saddle for one and a load basket.
// jok: [height, z] of the seat under the hips; kaki: [x, y, z] of the foot rest under the middle of the sole; tangan: [x, y, z] of what the hand holds;
// helm: z of the back of the rider's helmet on this bike (tools/cek_kepala.js measures it); condong: how far forward the passenger would lean at rest (rad, negative; -0.14 without it), taken only as far as the helmets stay apart and the hands still reach;
// pijak: [x from, x to] of a foot peg built here for a bike whose model shows none or a folded one; bantal: [y of the underside, z of the middle, length] of a pillion pad on the carrier behind a seat for one
export const DUDUK = {
  cub: { jok: [0.745, -0.56], helm: -0.293, kaki: [0.19, 0.318, -0.37], tangan: [0.15, 0.685, -0.7], bantal: [0.675, -0.565, 0.3] },
  revo: { jok: [0.8, -0.6], helm: -0.447, kaki: [0.19, 0.385, -0.46], tangan: [0.125, 0.8, -0.76], pijak: [0.09, 0.24] },
  suprax: { jok: [0.812, -0.6], helm: -0.377, kaki: [0.2, 0.385, -0.41], tangan: [0.12, 0.83, -0.76], pijak: [0.12, 0.24] },
  kirana: { jok: [0.79, -0.6], helm: -0.397, kaki: [0.205, 0.375, -0.425], tangan: [0.12, 0.77, -0.78] },
  supragtr: { jok: [0.882, -0.62], helm: -0.387, kaki: [0.2, 0.44, -0.445], tangan: [0.122, 0.885, -0.69], pijak: [0.12, 0.24] },
  jupiterz: { jok: [0.775, -0.57], helm: -0.4, kaki: [0.2, 0.37, -0.455], tangan: [0.115, 0.765, -0.78], pijak: [0.12, 0.24] },
  grand: { jok: [0.795, -0.57], helm: -0.377, kaki: [0.185, 0.358, -0.45], tangan: [0.1, 0.77, -0.82], pijak: [0.09, 0.24] },
  mxking: { jok: [0.86, -0.54], helm: -0.309, kaki: [0.2, 0.415, -0.33], tangan: [0.125, 0.86, -0.71], pijak: [0.13, 0.25] },
  sonic: { jok: [0.825, -0.58], helm: -0.359, kaki: [0.2, 0.468, -0.42], tangan: [0.12, 0.835, -0.76], pijak: [0.125, 0.25] },
  vino: { jok: [0.775, -0.5], helm: -0.336, kaki: [0.24, 0.315, -0.1], tangan: [0.11, 0.725, -0.66], pijak: [0.15, 0.29], bantal: [0.69, -0.57, 0.24] },
  mio: { jok: [0.783, -0.52], helm: -0.329, kaki: [0.205, 0.4, -0.27], tangan: [0.13, 0.785, -0.69] },
  beat: { jok: [0.808, -0.52], helm: -0.329, kaki: [0.205, 0.4, -0.29], tangan: [0.128, 0.79, -0.67], pijak: [0.15, 0.27] },
  vario: { jok: [0.842, -0.52], helm: -0.329, kaki: [0.222, 0.44, -0.3], tangan: [0.155, 0.81, -0.67], pijak: [0.19, 0.29] },
  skywave125: { jok: [0.814, -0.53], helm: -0.329, kaki: [0.215, 0.43, -0.34], tangan: [0.14, 0.785, -0.69], pijak: [0.17, 0.285] },
  omo: { jok: [0.808, -0.6], helm: -0.416, kaki: [0.255, 0.3, -0.24], tangan: [0.168, 0.785, -0.85] },
  foxr: { jok: [0.822, -0.58], helm: -0.426, kaki: [0.255, 0.432, -0.19], tangan: [0.168, 0.79, -0.72] },
  alva: { jok: [0.888, -0.62], helm: -0.366, kaki: [0.255, 0.46, -0.27], tangan: [0.175, 0.86, -0.74] },
  fox500: { jok: [0.925, -0.62], helm: -0.366, kaki: [0.275, 0.475, -0.255], tangan: [0.215, 0.955, -0.75], pijak: [0.23, 0.33] },
  gesits: { jok: [0.838, -0.55], helm: -0.456, kaki: [0.215, 0.39, -0.27], tangan: [0.14, 0.83, -0.66] },
  raya: { jok: [0.862, -0.55], helm: -0.366, kaki: [0.215, 0.41, -0.23], tangan: [0.142, 0.85, -0.65], pijak: [0.19, 0.29] },
  cervo: { jok: [0.806, -0.55], helm: -0.391, kaki: [0.24, 0.3, -0.12], tangan: [0.2, 0.735, -0.6] },
  fox350: { jok: [0.875, -0.6], helm: -0.416, kaki: [0.285, 0.455, -0.385], tangan: [0.155, 0.845, -0.71], pijak: [0.235, 0.335] },
  tx3000: { jok: [0.898, -0.6], helm: -0.386, kaki: [0.255, 0.415, -0.2], tangan: [0.165, 0.86, -0.66], pijak: [0.215, 0.31] },
  volta: { jok: [0.862, -0.53], helm: -0.476, kaki: [0.21, 0.415, -0.36], tangan: [0.188, 0.79, -0.62] },
  forza: { jok: [0.915, -0.6], helm: -0.336, kaki: [0.265, 0.47, -0.27], tangan: [0.25, 0.872, -0.55], pijak: [0.22, 0.33] },
  ss180: { jok: [0.795, -0.49], helm: -0.323, kaki: [0.215, 0.315, -0.09], tangan: [0.095, 0.775, -0.6] },
  sprint: { jok: [0.845, -0.5], helm: -0.273, kaki: [0.23, 0.315, -0.13], tangan: [0.155, 0.8, -0.63] },
  nmax: { jok: [0.82, -0.52], helm: -0.36, kaki: [0.25, 0.375, -0.24], tangan: [0.15, 0.82, -0.68], pijak: [0.16, 0.29] },
  aerok: { jok: [0.905, -0.57], helm: -0.336, kaki: [0.262, 0.478, -0.185], tangan: [0.18, 0.85, -0.6], pijak: [0.2, 0.31] },
  pcx: { jok: [0.81, -0.51], helm: -0.336, kaki: [0.21, 0.435, -0.25], tangan: [0.145, 0.81, -0.68], pijak: [0.14, 0.25] },
  skywave: { jok: [0.895, -0.68], helm: -0.356, kaki: [0.27, 0.43, -0.24], tangan: [0.2, 0.9, -0.86] },
  srgt: { jok: [0.89, -0.54], helm: -0.336, kaki: [0.21, 0.435, -0.27], tangan: [0.16, 0.855, -0.68], pijak: [0.15, 0.27] },
  xmax: { jok: [0.915, -0.65], helm: -0.386, kaki: [0.28, 0.45, -0.3], tangan: [0.21, 0.9, -0.8], pijak: [0.24, 0.33] },
  xadv: { jok: [0.995, -0.58], helm: -0.386, kaki: [0.25, 0.5, -0.27], tangan: [0.2, 1.0, -0.76], pijak: [0.17, 0.3] },
  wing: { jok: [0.882, -0.66], helm: -0.437, kaki: [0.295, 0.446, -0.45], tangan: [0.245, 0.81, -0.68] },
  gs: { jok: [1.03, -0.62], helm: -0.417, kaki: [0.265, 0.505, -0.47], tangan: [0.2, 1.012, -0.745], pijak: [0.2, 0.32] },
  glide: { jok: [0.85, -0.66], helm: -0.456, kaki: [0.225, 0.458, -0.33], tangan: [0.14, 0.8, -0.8] },
  cb150x: { jok: [0.925, -0.6], helm: -0.437, kaki: [0.235, 0.6, -0.5], tangan: [0.125, 0.915, -0.74], pijak: [0.16, 0.27] },
  vstrom: { jok: [0.948, -0.61], helm: -0.437, kaki: [0.235, 0.6, -0.5], tangan: [0.16, 0.955, -0.8], pijak: [0.16, 0.27] },
  versys: { jok: [0.975, -0.6], helm: -0.377, kaki: [0.245, 0.535, -0.41], tangan: [0.18, 0.965, -0.7], pijak: [0.19, 0.3] },
  ola: { jok: [0.83, -0.51], helm: -0.336, kaki: [0.255, 0.32, -0.12], tangan: [0.155, 0.775, -0.645], pijak: [0.17, 0.3] },
  siam: { jok: [0.74, -0.59], helm: -0.436, kaki: [0.215, 0.345, -0.17], tangan: [0.113, 0.72, -0.73], pijak: [0.13, 0.26] },
  ybr: { jok: [0.79, -0.6], helm: -0.387, kaki: [0.185, 0.43, -0.4], tangan: [0.125, 0.8, -0.76], pijak: [0.1, 0.235] },
  win: { jok: [0.797, -0.59], helm: -0.407, kaki: [0.185, 0.41, -0.43], tangan: [0.115, 0.785, -0.765], pijak: [0.1, 0.235] },
  tiger: { jok: [0.88, -0.61], helm: -0.437, kaki: [0.19, 0.455, -0.48], tangan: [0.14, 0.86, -0.72], pijak: [0.12, 0.24] },
  thunder: { jok: [0.86, -0.61], helm: -0.417, kaki: [0.19, 0.415, -0.47], tangan: [0.118, 0.845, -0.8], pijak: [0.13, 0.24] },
  pulsar: { jok: [0.985, -0.56], helm: -0.255, condong: -0.2, kaki: [0.2, 0.49, -0.37], tangan: [0.155, 0.99, -0.74] },
  cb125: { jok: [0.775, -0.57], helm: -0.387, kaki: [0.185, 0.375, -0.38], tangan: [0.115, 0.752, -0.64], pijak: [0.1, 0.235] },
  rxk: { jok: [0.785, -0.6], helm: -0.387, kaki: [0.18, 0.435, -0.39], tangan: [0.115, 0.79, -0.76], pijak: [0.09, 0.23] },
  mt: { jok: [0.89, -0.6], helm: -0.292, condong: -0.22, kaki: [0.2, 0.505, -0.56], tangan: [0.12, 0.9, -0.73], pijak: [0.14, 0.25] },
  xsr: { jok: [0.785, -0.59], helm: -0.307, condong: -0.2, kaki: [0.2, 0.49, -0.48], tangan: [0.12, 0.785, -0.75], pijak: [0.13, 0.25] },
  cb: { jok: [0.935, -0.58], helm: -0.307, condong: -0.22, kaki: [0.205, 0.565, -0.41], tangan: [0.122, 0.915, -0.74], pijak: [0.165, 0.265] },
  naked: { jok: [0.875, -0.57], helm: -0.237, condong: -0.22, kaki: [0.2, 0.58, -0.44], tangan: [0.115, 0.875, -0.74], pijak: [0.12, 0.25] },
  r15: { jok: [0.93, -0.58], helm: -0.118, condong: -0.36, kaki: [0.225, 0.52, -0.445], tangan: [0.125, 0.925, -0.73] },
  r3: { jok: [0.935, -0.58], helm: -0.108, condong: -0.36, kaki: [0.25, 0.515, -0.43], tangan: [0.125, 0.93, -0.74] },
  cbr: { jok: [0.892, -0.58], helm: -0.128, condong: -0.36, kaki: [0.22, 0.47, -0.54], tangan: [0.13, 0.925, -0.77], pijak: [0.12, 0.25] },
  r15v2: { jok: [0.962, -0.58], helm: -0.118, condong: -0.36, kaki: [0.225, 0.56, -0.47], tangan: [0.125, 0.94, -0.74], pijak: [0.13, 0.25] },
  cbrkyj: { jok: [0.897, -0.58], helm: -0.128, condong: -0.36, kaki: [0.205, 0.47, -0.52], tangan: [0.115, 0.925, -0.76], pijak: [0.12, 0.25] },
  zx6r: { jok: [0.99, -0.68], helm: -0.108, condong: -0.36, kaki: [0.21, 0.56, -0.56], tangan: [0.13, 0.93, -0.8], pijak: [0.12, 0.25] },
  bandit: { jok: [0.9, -0.67], helm: -0.143, kaki: [0.2, 0.5, -0.54], tangan: [0.14, 0.86, -0.78], pijak: [0.13, 0.25] },
  ninjar: { jok: [0.915, -0.63], helm: -0.188, kaki: [0.205, 0.485, -0.585], tangan: [0.112, 0.89, -0.75], pijak: [0.12, 0.25] },
  ninjarr: { jok: [0.89, -0.65], helm: -0.158, condong: -0.36, kaki: [0.21, 0.485, -0.54], tangan: [0.11, 0.885, -0.78], pijak: [0.12, 0.25] },
  bros: { jok: [0.915, -0.59], helm: -0.387, kaki: [0.19, 0.445, -0.41], tangan: [0.13, 0.92, -0.76], pijak: [0.1, 0.24] },
};
export const bisaBonceng = (k) => Object.hasOwn(DUDUK, k); // does this bike have a place for a passenger
const DEK = new Set('vino mio beat vario skywave125 ss180 sprint nmax aerok pcx forza xmax skywave srgt xadv alva cervo fox350 fox500 foxr gesits glide kurir ola omo raya siam tx3000 volta'.split(' ')); for (const k in DUDUK) if (!DEK.has(k)) DUDUK[k].bola = 0.05; // on a bike with pegs the passenger stands on the balls of the feet, as the rider does (the user, 2027-01-02); DEK: the bikes with a deck, the same list as in tools/injak.py
const URUT = Object.keys(DUDUK), JENIS = Object.keys(SKALA), TULANG = 25 /* 22 of the model, then the pad, the left and the right peg */, LEBAR = TULANG * 3, TEMAN = 8;
const V = (x, y, z) => new THREE.Vector3(x, y, z), M4 = () => new THREE.Matrix4(), jepit = THREE.MathUtils.clamp;
// Joints of model 2 in its resting pose, found as the fixed points between neighbouring bones over all clips. Left side; the right one is its mirror image. SIKU, LUTUT: the axis about which elbow and knee bend.
const PANGGUL = V(0, 0.857, 0), PUNGGUNG = [V(0, 0.973, -0.002), V(0, 1.119, -0.008), V(0, 1.265, -0.019)], LEHER = V(0, 1.457, -0.012), KEPALA = V(0, 1.52, 0.008), SELANGKA = V(0.07, 1.398, -0.023), BAHU = V(0.201, 1.368, -0.024), SIKU = V(0.3984, 1.1778, -0.0184), PERGELANGAN = V(0.563, 1.001, 0.077), PAHA = V(0.085, 0.857, 0), LUTUT = V(0.105, 0.476, 0.0156), MATAKAKI = V(0.112, 0.097, -0.014);
const LIPAT_SIKU = V(-0.684, -0.715, -0.144), LIPAT_LUTUT = V(0.961, 0.04, -0.275), JARI = V(0.514, -0.822, 0.245).normalize(), PUNGGUNG_TANGAN = V(0.785, 0.566, 0.254).normalize(), GENGGAM = PERGELANGAN.clone().addScaledVector(JARI, 0.092).addScaledVector(PUNGGUNG_TANGAN, -0.024); // JARI: where the fingers point; GENGGAM: the middle of the closed hand
const HELM = V(0, 1.635, 0.038); // the middle of the helmet; its front is 0.16 before that
const TELAPAK = V(0.13, 0, 0.045); // the point of the sole that stands on the foot rest (the middle of the sole; T.bola metres further to the toes on a bike with pegs)

// The same joints of the four models of the people: how far each lies from model 2's (solved in the same way from the clips); hands and feet are turned as in model 2. Used by the passenger of a job (Pelanggan below)
const geser = (p, q) => p.clone().add(V(...q)), SENDI = [[0, 0.018, 0.021, 0.021, 0.028, 0.03, [0.001, 0.026, -0.001], [0.004, 0.027, -0.001], [-0.007, 0.007, -0.004], [0.011, 0.02, 0.002], [0.002, 0.017, 0], [0, 0.009, 0.001], [0.002, 0.002, 0]], null, [0, 0.036, 0.042, 0.043, 0.057, 0.059, [0.002, 0.053, -0.001], [0.008, 0.054, -0.001], [-0.014, 0.015, -0.007], [0.022, 0.04, 0.004], [0.004, 0.033, 0], [0, 0.019, 0.002], [0.004, 0.004, 0]], [0, -0.013, -0.014, -0.015, -0.019, -0.02, [-0.001, -0.018, 0], [-0.002, -0.018, 0], [0.005, -0.005, 0.002], [-0.008, -0.013, -0.001], [-0.001, -0.011, 0], [0, -0.006, 0], [-0.001, -0.001, 0]]].map((d) => {
  const [, a, b, c, l, k, sl, bh, sk, pg, ph, lt, mk] = d || [0, 0, 0, 0, 0, 0, [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]]; return { PANGGUL: geser(PANGGUL, [0, ph[1], 0]), PUNGGUNG: PUNGGUNG.map((p, i) => geser(p, [0, [a, b, c][i], 0])), LEHER: geser(LEHER, [0, l, 0]), KEPALA: geser(KEPALA, [0, k, 0]), SELANGKA: geser(SELANGKA, sl), BAHU: geser(BAHU, bh), SIKU: geser(SIKU, sk), PERGELANGAN: geser(PERGELANGAN, pg), PAHA: geser(PAHA, ph), LUTUT: geser(LUTUT, lt), MATAKAKI: geser(MATAKAKI, mk), GENGGAM: geser(GENGGAM, pg), HELM: geser(HELM, [0, k, 0]), naik: k };
});
const putar = (at, axis, a) => M4().makeTranslation(at.x, at.y, at.z).multiply(M4().makeRotationAxis(axis, a)).multiply(M4().makeTranslation(-at.x, -at.y, -at.z)), SX = V(1, 0, 0);
const bingkai = (d, n) => { const a = d.clone().normalize(), c = n.clone().addScaledVector(a, -n.dot(a)).normalize(); return M4().makeBasis(a, c, a.clone().cross(c)); }; // axes along d and as near to n as a right angle allows
const alih = (at, ke, d0, n0, d1, n1) => M4().makeTranslation(ke.x, ke.y, ke.z).multiply(bingkai(d1, n1).multiply(bingkai(d0, n0).transpose())).multiply(M4().makeTranslation(-at.x, -at.y, -at.z)); // the turn that takes direction d0 and side n0 to d1 and n1, with the joint `at` landing on `ke`
// two bones from A to B with lengths a and b: the middle joint, on the side of `kutub`; also how far B is out of reach
function tengah(A, B, a, b, kutub) { const d = B.clone().sub(A), L = d.length(), l = Math.min(L, (a + b) * 0.998); d.normalize(); const x = (a * a - b * b + l * l) / (2 * l), h = Math.sqrt(Math.max(0, a * a - x * x)), k = kutub.clone().addScaledVector(d, -kutub.dot(d)).normalize(); return { t: A.clone().addScaledVector(d, x).addScaledVector(k, h), ujung: A.clone().addScaledVector(d, l), kurang: L - l }; }
const cermin = (m) => { const e = m.clone().elements; for (const i of [1, 2, 4, 8, 12]) e[i] = -e[i]; return M4().fromArray(e); }; // the same turn on the other side of the body

// The bone matrices of a seated passenger. T: a row of DUDUK, s: size of the figure, rebah: how far the upper body leans back (rad). Works in the space of the figure, so all places are divided by its size.
function pose(T, s, rebah, J = SENDI[1]) { const { PANGGUL, PUNGGUNG, LEHER, KEPALA, SELANGKA, BAHU, SIKU, PERGELANGAN, PAHA, LUTUT, MATAKAKI, GENGGAM, HELM } = J; // J: the joints of the figure
  const S = [], bagi = ([x, y, z]) => V(x, y, z).divideScalar(s), H = V(0, T.jok[0] / s + 0.098, T.jok[1] / s), dasar = M4().makeTranslation(H.x - PANGGUL.x, H.y - PANGGUL.y, H.z - PANGGUL.z), P = (m, p) => p.clone().applyMatrix4(m);
  S[0] = dasar.clone().multiply(putar(PANGGUL, SX, -rebah * 0.45)); let m = S[0]; PUNGGUNG.forEach((p, i) => { m = m.clone().multiply(putar(p, SX, -rebah * [0.3, 0.25, 0][i] + [0.03, 0.06, 0.03][i])); S[i + 1] = m; }); // the back is a little round
  S[4] = S[3].clone().multiply(putar(LEHER, SX, rebah * 0.45 + 0.02)); S[5] = S[4].clone().multiply(putar(KEPALA, SX, rebah * 0.55 - 0.08)); // the head stays level
  S[6] = S[3].clone().multiply(putar(SELANGKA, V(0, 0, 1), -0.2)).multiply(putar(SELANGKA, V(0, 1, 0), 0.16)); // shoulders down and back
  const pinggul = P(S[0], PAHA), injak = bagi(T.kaki), telapak = M4().makeTranslation(injak.x, injak.y, injak.z).multiply(M4().makeRotationY(-0.12)).multiply(M4().makeRotationX(0.06)).multiply(M4().makeTranslation(-TELAPAK.x, -TELAPAK.y, -TELAPAK.z - (T.bola || 0))), kaki = tengah(pinggul, P(telapak, MATAKAKI), PAHA.distanceTo(LUTUT), LUTUT.distanceTo(MATAKAKI), V(...(T.lutut || [0.55, 0.6, 0.55])));
  { const u = kaki.t.clone().sub(pinggul), w = kaki.ujung.clone().sub(kaki.t), k = u.clone().cross(w); S[10] = alih(PAHA, pinggul, LUTUT.clone().sub(PAHA), LIPAT_LUTUT, u, k); S[11] = alih(LUTUT, kaki.t, MATAKAKI.clone().sub(LUTUT), LIPAT_LUTUT, w, k); const q = P(telapak, MATAKAKI); S[12] = S[13] = M4().makeTranslation(kaki.ujung.x - q.x, kaki.ujung.y - q.y, kaki.ujung.z - q.z).multiply(telapak); }
  const bahu = P(S[6], BAHU), paha = kaki.t.clone().sub(pinggul).normalize(), pegang = T.paha ? pinggul.clone().lerp(kaki.t, 0.5).add(V(0.012, 0.088, 0)) : bagi(T.tangan), jari = T.paha ? paha.clone().add(V(-0.25, -0.1, 0)).normalize() : pegang.clone().sub(bahu).normalize().add(V(-0.12, -0.5, 0)).normalize(), balik = T.paha ? V(0.35, 1, 0) : V(1, -0.28, 0.12), /* paha: the fists rest on the thighs */ tangan = alih(GENGGAM, pegang, JARI, PUNGGUNG_TANGAN, jari, balik), lengan = tengah(bahu, P(tangan, PERGELANGAN), BAHU.distanceTo(SIKU), SIKU.distanceTo(PERGELANGAN), V(0.42, 0, -1));
  { const u = lengan.t.clone().sub(bahu), w = lengan.ujung.clone().sub(lengan.t), k = u.clone().cross(w); if (k.lengthSq() < 1e-6) k.set(-1, 0, 0); S[7] = alih(BAHU, bahu, SIKU.clone().sub(BAHU), LIPAT_SIKU, u, k); S[8] = alih(SIKU, lengan.t, PERGELANGAN.clone().sub(SIKU), LIPAT_SIKU, w, k); const q = P(tangan, PERGELANGAN); S[9] = M4().makeTranslation(lengan.ujung.x - q.x, lengan.ujung.y - q.y, lengan.ujung.z - q.z).multiply(tangan); }
  for (let i = 6; i < 14; i++) S[i + 8] = cermin(S[i]); for (const q of bagian(T)) S.push(M4().makeScale(1 / s, 1 / s, 1 / s).multiply(q)); return { S, kurang: Math.max(lengan.kurang, kaki.kurang), muka: (P(S[5], HELM).z + 0.16) * s - (T.helm ?? 9), lutut: kaki.t, tangan: lengan.kurang * s, kaki: kaki.kurang * s };
}
export { pose as poseDuduk }; // also the rider who is carried on somebody's back (adegan.js)
const NIHIL = M4().makeScale(0, 0, 0);
function bagian(T) { const p = T.pijak, L = p ? [1, -1].map((s) => M4().makeTranslation(s * p[0], T.kaki[1] - 0.013, T.kaki[2]).multiply(M4().makeScale(s * (p[1] - p[0]), 1, 1))) : [NIHIL, NIHIL], b = T.bantal; return [b ? M4().makeTranslation(0, b[0], b[1]).multiply(M4().makeScale(1, 1, b[2])) : NIHIL, ...L]; } // pad and pegs, in the space of the bike

// The figure made ready to sit: fingers closed round the rail, and the pad and the two pegs added as bones 22, 23 and 24, so that all is one draw call
function siapkan(g, { PERGELANGAN } = SENDI[1]) {
  const p = g.attributes.position, nn = g.attributes.normal, si = g.attributes.skinIndex, sw = g.attributes.skinWeight, q = V(0, 0, 0), n = V(0, 0, 0), sisi = JARI.clone().cross(PUNGGUNG_TANGAN), L = 0.075, K = 2.1 / L;
  for (let i = 0; i < p.count; i++) { let b = si.getX(i), w = sw.getX(i); if (sw.getY(i) > w) b = si.getY(i); if (b !== 9 && b !== 17) continue; const s = b === 9 ? 1 : -1; q.fromBufferAttribute(p, i); q.x *= s; q.sub(PERGELANGAN); n.fromBufferAttribute(nn, i); n.x *= s; const f = q.dot(JARI) - 0.078, h = q.dot(PUNGGUNG_TANGAN), a = q.dot(sisi); if (f <= 0) continue;
    const t = Math.min(f, L), o = K * t, r = f - t, c = Math.cos(o), e = Math.sin(o), F = 0.078 + e / K + r * c + h * e, N = -(1 - c) / K - r * e + h * c, nf = n.dot(JARI), nh = n.dot(PUNGGUNG_TANGAN), na = n.dot(sisi); // bent like a strip towards the palm
    q.copy(PERGELANGAN).addScaledVector(JARI, F).addScaledVector(PUNGGUNG_TANGAN, N).addScaledVector(sisi, a); n.set(0, 0, 0).addScaledVector(JARI, nf * c + nh * e).addScaledVector(PUNGGUNG_TANGAN, nh * c - nf * e).addScaledVector(sisi, na); p.setXYZ(i, q.x * s, q.y, q.z); nn.setXYZ(i, n.x * s, n.y, n.z); }
  const D = [], I = [], sudut = (x, y, z, nx, ny, nz, b, rm) => D.push([x, y, z, nx, ny, nz, b, rm]);
  { const w = 0.25, h = 0.075, r = 0.03, l = 1, rl = 0.1, G = new THREE.BoxGeometry(w, h, l, 8, 4, 8), a = G.attributes.position; for (let i = 0; i < a.count; i++) { const x = a.getX(i), y = a.getY(i), z = a.getZ(i), cx = jepit(x, r - w / 2, w / 2 - r), cy = jepit(y, r - h / 2, h / 2 - r), cz = jepit(z, rl - l / 2, l / 2 - rl), d = V((x - cx) / r, (y - cy) / r, (z - cz) / rl), k = d.length() || 1; d.divideScalar(k); const u = Math.min(k, 1), bulat = 0.006 * (1 - (2 * x / w) ** 2) * (y > 0 ? 1 : 0); sudut(cx + d.x * r * u, cy + d.y * r * u + h / 2 + bulat, cz + d.z * rl * u, d.x, d.y, d.z, 22, 0.6); } I.push(...G.index.array); }
  for (const b of [23, 24]) { const G = new THREE.CylinderGeometry(0.012, 0.0135, 1, 8).rotateZ(-Math.PI / 2).translate(0.5, 0, 0), a = G.attributes.position, c = G.attributes.normal, n0 = D.length; for (let i = 0; i < a.count; i++) sudut(a.getX(i), a.getY(i), a.getZ(i), c.getX(i), c.getY(i), c.getZ(i), b, 0.7); const J = [...G.index.array]; for (let i = 0; i < J.length; i += 3) b === 23 ? I.push(J[i] + n0, J[i + 1] + n0, J[i + 2] + n0) : I.push(J[i] + n0, J[i + 2] + n0, J[i + 1] + n0); } // the right one is mirrored by its matrix
  const n0 = p.count, m = D.length, o = new THREE.BufferGeometry(), isi = { position: (d, j) => d[j], normal: (d, j) => d[3 + j], uv: (d, j) => (j ? 0.75 : 0.25), color: (d, j) => (j < 3 ? 0.018 : 1), uv1: (d, j) => (j ? 0 : d[7]), skinIndex: (d, j) => (j ? 0 : d[6]), skinWeight: (d, j) => (j ? 0 : 1) };
  for (const k in isi) { const A = g.attributes[k], z = A.itemSize, a = new A.array.constructor((n0 + m) * z), satu = !A.normalized || k === 'skinIndex' ? 1 : a.BYTES_PER_ELEMENT === 1 ? 255 : 65535; a.set(A.array.subarray(0, n0 * z)); D.forEach((d, i) => { for (let j = 0; j < z; j++) a[(n0 + i) * z + j] = isi[k](d, j) * satu; }); o.setAttribute(k, new THREE.BufferAttribute(a, z, A.normalized)); }
  o.setIndex([...g.index.array, ...I.map((i) => i + n0)]); return o;
}

const _m = M4(), _s = M4(), _b = M4();
export class Bonceng {
  constructor(scene, people) { this.scene = scene; this.people = people; this.geo = {}; this.punya = {}; this.teman = new Map(); this.ada = new Set(); this.goyang = { v: 0, a: 0 }; this.f = 40; this.kini = null; this.parkir = ''; }
  // the picture of all bone matrices: first the standing clip of the people, then three rows for each bike and kind
  tabel() {
    if (this.pal) return this.pal; const a = this.people.asal[1].pal.image, c = this.people.clips.idle, B = a.width, rows = c.n + URUT.length * JENIS.length * 3; this.diri = c; this.data = new Float32Array(LEBAR * rows * 4); for (let r = 0; r < c.n; r++) this.data.set(a.data.subarray((c.row + r) * B * 4, (c.row + r + 1) * B * 4), r * LEBAR * 4);
    this.pal = new THREE.DataTexture(this.data, LEBAR, rows, THREE.RGBAFormat, THREE.FloatType); this.pal.needsUpdate = true; return this.pal;
  }
  tulis(row, b, m) { const e = m.elements, D = this.data, o = (row * LEBAR + b * 3) * 4; for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) D[o + i * 4 + j] = e[j * 4 + i]; }
  // first row of the pose of a kind on a bike
  baris(k, kind) {
    this.tabel(); const s = SKALA[kind], id = URUT.indexOf(k) * JENIS.length + JENIS.indexOf(kind), row = this.diri.n + id * 3; if (this.ada.has(id)) return row; this.ada.add(id);
    let T = DUDUK[k], R = T.condong ?? -0.14; while (R < 0.3 && pose(T, s, R).muka > -0.04) R += 0.02; /* forward, but the helmet stays 4 cm behind the rider's */ if (pose(T, s, R).tangan > 0.012) { if (T.condong) T = { ...T, paha: 1 }; else while (R < 0.3 && pose(T, s, R).tangan > 0.012) R += 0.02; } /* the rail is out of reach that far forward: on a bike made for leaning the hands go to the thighs, on the others the passenger sits up */
    [0.12, 0, -0.07].forEach((d, i) => { let p = pose(T, s, R + d), t = 0; while (d && (p.tangan > 0.012 || (d < 0 && p.muka > -0.005)) && t++ < 6) p = pose(T, s, R + (d *= 0.6)); /* no farther than the arms reach, and not into the rider's helmet */ p.S.forEach((m, b) => this.tulis(row + i, b, m)); if (i === 1) this.ukuran = { k, kind, paha: !!T.paha, rebah: +R.toFixed(2), muka: +p.muka.toFixed(3), tangan: p.tangan, kaki: p.kaki, lutut: p.lutut.toArray() }; }); this.pal.needsUpdate = true; return row;
  }
  helmnya(o) { const p = this.people; return helmUntuk(o.helmJ, o.kind, p.helm, p.asal[1].L[0]); } // the helmet of passenger o (o.helmJ: a key of HELM, helm.js); the full face while the other is on its way
  bentuk(kind, H) { const p = this.people; return (this.geo[kind + idHelm(H)] ||= siapkan(H ? sosokBerdiri(p.asal[1].L[0], H, kind) : p.asal[1].L[0].clone())); }
  buat(kind, H, map, n, tajam, g = this.bentuk(kind, H)) {
    const o = new THREE.BufferGeometry(); for (const k in g.attributes) o.setAttribute(k, g.attributes[k]); o.setIndex(g.index); o.setAttribute('aTint', new THREE.InstancedBufferAttribute(new Float32Array(n * 3).fill(1), 3)); o.setAttribute('aA', new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(THREE.DynamicDrawUsage));
    const pal = this.tabel(), m = skinned(material(map, this.people.asal[1].side), pal, 'people'); if (tajam) m.defines = { ...m.defines, SHARP: 1 }; /* left out of the motion blur, like the bike it sits on */ const q = new THREE.InstancedMesh(o, m, n); q.customDepthMaterial = skinned(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }), pal, 'people-depth'); q.castShadow = q.receiveShadow = true; q.frustumCulled = false; q.count = 0; this.scene.add(q); return q;
  }
  // leaning back on throttle, forward on the brake: follows how fast the speed changes. o: the state { v, a } of one rider. Returns the frame between the three rows
  ayun(o, v, dt) { if (dt > 0) { const a = jepit((v - o.v) / dt, -9, 9); o.v = v; o.a += (jepit(-a / (a > 0 ? 5 : 7), -1, 1) - o.a) * (1 - Math.exp(-3.2 * Math.min(dt, 0.1))); } return jepit(1 + o.a, 0, 1.999); }
  pasang(q, i, mat, s, c, row, n, f) { q.setMatrixAt(i, _m.multiplyMatrices(mat, _s.makeScale(s, s, s))); const A = q.geometry.attributes; A.aA.setXYZW(i, row, n, f, 0); A.aA.needsUpdate = true; A.aTint.setXYZ(i, c.r, c.g, c.b); A.aTint.needsUpdate = true; q.instanceMatrix.needsUpdate = true; q.count = Math.max(q.count, i + 1); }
  mulai() { if (this.kini) this.kini.count = 0; for (const q of this.teman.values()) q.count = 0; } // once per picture, before the two below
  punyaku(o) { const H = this.helmnya(o); return (this.punya[o.kind + idHelm(H)] ||= this.buat(o.kind, H, o.map, 1, true)); }
  // the player's own passenger. o: { k bike, kind, helmJ kind of helmet, map picture of the clothes, warna helmet, mat matrix of the seat, v speed, tutup: not in the picture, only its shadow (first person) }
  sendiri(o, dt) {
    const q = (this.kini = this.punyaku(o)), m = q.material; if (m.map !== o.map) m.map = o.map; m.colorWrite = m.depthWrite = !o.tutup; this.parkir = ''; this.pasang(q, 0, o.mat, SKALA[o.kind], o.warna, this.baris(o.k, o.kind), 3, this.ayun(this.goyang, o.v, dt));
  }
  // off the bike, beside it: mat is the place of the feet, motor the matrix of the parked bike, on which pad and pegs stay
  berdiri(o, dt) {
    const q = (this.kini = this.punyaku(o)), m = q.material, s = SKALA[o.kind], c = (this.tabel(), this.diri); if (m.map !== o.map) m.map = o.map; m.colorWrite = m.depthWrite = true; const id = o.k + o.kind + o.mat.elements[12].toFixed(2) + o.mat.elements[14].toFixed(2);
    if (id !== this.parkir) { this.parkir = id; _b.multiplyMatrices(o.mat, _s.makeScale(s, s, s)).invert().multiply(o.motor); bagian(DUDUK[o.k]).forEach((p, i) => { _m.multiplyMatrices(_b, p); for (let r = 0; r < c.n; r++) this.tulis(r, 22 + i, _m); }); this.pal.needsUpdate = true; }
    this.goyang.v = this.goyang.a = 0; this.f = (this.f + dt * c.fps * 0.93) % c.n; this.pasang(q, 0, o.mat, s, o.warna, 0, c.n, this.f);
  }
  // the passenger of another rider: one mesh for each kind, helmet and jacket among them. r keeps the sway
  milik(o, r) {
    const H = this.helmnya(o), id = o.kind + idHelm(H) + o.jaket; let q = this.teman.get(id); if (!q) this.teman.set(id, (q = this.buat(o.kind, H, o.map(), TEMAN, false))); if (q.count >= TEMAN) return; const t = performance.now(), g = (r.goyang ||= { v: r.v, a: 0, t }), dt = (t - g.t) / 1000; g.t = t; this.pasang(q, q.count, o.mat, SKALA[o.kind], o.warna, this.baris(o.k, o.kind), 3, this.ayun(g, r.v, dt));
  }
}
// The passenger of a job (setOjek in main.js): one of the six people of people.js in the clothes of their own picture, with a helmet on. Everything else is the passenger above: the same seat, hands, feet and sway, one instanced mesh of one.
// The pictures of the people have no white pixel for helmet, pegs and pad as the rider's has: those corners get u = -1, which the shader takes as white. So no picture is copied.
const PUTIH_GLSL = '#ifdef USE_MAP\nvec4 sampledDiffuseColor=vMapUv.x<-.5?vec4(1.):texture2D(map,vMapUv); diffuseColor*=sampledDiffuseColor;\n#endif', ASAL = [0, 1, 2, 3, 3, 1]; // ASAL: the model each kind is made of (TURUNAN in orang.js)
const diDalam = (y, z, buka) => y > (buka ? (z > 0.06 ? 1.66 : 1.6) : 1.5); // what of the head the helmet hides: hair of another cut would stand through the shell. Under an open helmet the face stays
export const PELANGGAN = [0, 1, 2, 3, 4, 5]; // the kinds a customer can be
export class Pelanggan extends Bonceng {
  ke(sosok, warna, jenis = 'penuh') { this.sosok = sosok; this.warnaH = warna; this.jenisH = jenis; this.parkir = ''; }
  get asli() { return ASAL[this.sosok]; }
  // one small picture of bone matrices of its own for each model: the standing clip, then the three rows of the bike of the moment
  tabel() { const a = this.asli, T = (this.tabel1 ||= {}), c = (this.diri = this.people.clips.idle); if (!T[a]) { const im = this.people.asal[a].pal.image, B = im.width, rows = c.n + 3, data = new Float32Array(LEBAR * rows * 4); for (let r = 0; r < c.n; r++) data.set(im.data.subarray((c.row + r) * B * 4, (c.row + r + 1) * B * 4), r * LEBAR * 4); const t = new THREE.DataTexture(data, LEBAR, rows, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; T[a] = { data, t, k: '' }; } this.data = T[a].data; return (this.pal = T[a].t); }
  baris(k) {
    this.tabel(); const row = this.diri.n, t = this.tabel1[this.asli]; if (t.k === k) return row; t.k = k; const J = SENDI[this.asli]; let T = DUDUK[k], R = T.condong ?? -0.14; while (R < 0.3 && pose(T, 1, R, J).muka > -0.04) R += 0.02; if (pose(T, 1, R, J).tangan > 0.012) { if (T.condong) T = { ...T, paha: 1 }; else while (R < 0.3 && pose(T, 1, R, J).tangan > 0.012) R += 0.02; } // as in the class above
    [0.12, 0, -0.07].forEach((d, i) => { let p = pose(T, 1, R + d, J), n = 0; while (d && (p.tangan > 0.012 || (d < 0 && p.muka > -0.005)) && n++ < 6) p = pose(T, 1, R + (d *= 0.6), J); p.S.forEach((m, b) => this.tulis(row + i, b, m)); if (i === 1) this.ukuran = { k, sosok: this.sosok, rebah: +R.toFixed(2), muka: +p.muka.toFixed(3), tangan: p.tangan, kaki: p.kaki }; }); this.pal.needsUpdate = true; return row;
  }
  orangnya(H0) {
    const G = (this.geo1 ||= {}), id = this.sosok + idHelm(H0); if (G[id]) return G[id]; const p = this.people, L = p.kinds[this.sosok][0].geometry, A = L.attributes, J = SENDI[this.asli], n = A.position.count, B = new THREE.BufferGeometry(); for (const k in A) if (k[0] !== 'a') B.setAttribute(k, A[k]); B.setIndex(L.index); let g = B; // without the instance attributes
    if (H0) { const P = H0.p.slice(), tutup = new Uint8Array(n); for (let i = 1; i < P.length; i += 3) P[i] += J.naik; for (let i = 0; i < n; i++) tutup[i] = A.skinIndex.getX(i) === 5 && A.skinWeight.getX(i) > 0.95 && diDalam(A.position.getY(i) - J.naik, A.position.getZ(i), H0.buka) ? 1 : 0; g = pejalan(B, { ...H0, p: P, buka: true, tutup }); } else g = B.clone();
    g = siapkan(g, J); const uv = g.attributes.uv; for (let i = n; i < uv.count; i++) uv.setXY(i, -1, -1); return (G[id] = g);
  }
  punyaku() { // the mesh of this figure, made when it is first wanted
    const p = this.people, H = helmUntuk(this.jenisH, 'pria', p.helm, p.asal[1].L[0]), M = (this.punya1 ||= {}), id = this.sosok + idHelm(H); if (M[id]) return M[id]; const q = this.buat('pria', null, p.kinds[this.sosok][0].material.map, 1, true, this.orangnya(H)), m = q.material, base = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { base.call(m, s, r); s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', PUTIH_GLSL); }; m.customProgramCacheKey = () => 'people-ojek'; return (M[id] = q);
  }
  contoh() { if (this.sosok === undefined) this.ke(0, new THREE.Color(1, 1, 1), 'half'); return this.punyaku(); } // the first figure, to make its shader ahead of time
  gambar(o, dt, berdiri) { o.kind = 'pria'; o.map = this.people.kinds[this.sosok][0].material.map; o.warna = this.warnaH; berdiri ? this.berdiri(o, dt) : this.sendiri(o, dt); }
}
// How far back a top box has to stand so that the back of the passenger is clear of it (z of the middle of the box)
export const batasBoks = (k) => DUDUK[k].jok[1] - 0.36;
// How far the side cases move back on a bike whose foot rests sit far behind, for the heels
export const mundurSamping = (k) => (DUDUK[k].kaki[2] < -0.41 ? -0.05 : 0);
