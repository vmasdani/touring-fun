import * as THREE from 'three';

const jacket = new THREE.MeshLambertMaterial({ color: 0x2b2f36 });
const jacket2 = new THREE.MeshLambertMaterial({ color: 0x8a2b22 });
const jeans = new THREE.MeshLambertMaterial({ color: 0x3b5a8a });
const glove = new THREE.MeshLambertMaterial({ color: 0x151515 });
const shoe = new THREE.MeshLambertMaterial({ color: 0x1d1d1d });
const helmet = new THREE.MeshPhongMaterial({ color: 0xe9e9e6, shininess: 80, specular: 0x888888 });
const visor = new THREE.MeshPhongMaterial({ color: 0x07080b, shininess: 120, specular: 0xbbbbbb });

const cylGeo = new THREE.CylinderGeometry(0.5, 0.5, 1, 7);
const boxGeo = new THREE.BoxGeometry(1, 1, 1);
const Y = new THREE.Vector3(0, 1, 0);
const _d = new THREE.Vector3();

function limb(mat, geo = cylGeo) {
  const m = new THREE.Mesh(geo, mat);
  m.castShadow = true;
  return m;
}
function place(m, a, b, w, d = w) {
  _d.subVectors(b, a);
  const len = _d.length();
  m.position.addVectors(a, b).multiplyScalar(0.5);
  m.quaternion.setFromUnitVectors(Y, _d.normalize());
  m.scale.set(w, len, d);
}
const V = (x, y, z) => new THREE.Vector3(x, y, z);

export class Rider {
  constructor() {
    this.group = new THREE.Group();
    const g = this.group;
    this.torso = limb(jacket, boxGeo);
    this.stripe = limb(jacket2, boxGeo);
    this.neck = limb(jacket);
    this.uarm = [limb(jacket), limb(jacket)];
    this.farm = [limb(jacket), limb(jacket)];
    this.hand = [limb(glove, boxGeo), limb(glove, boxGeo)];
    this.thigh = [limb(jeans), limb(jeans)];
    this.shin = [limb(jeans), limb(jeans)];
    this.foot = [limb(shoe, boxGeo), limb(shoe, boxGeo)];
    this.fingers = [limb(glove, boxGeo), limb(glove, boxGeo)];
    this.head = new THREE.Group();
    const hm = new THREE.Mesh(new THREE.SphereGeometry(0.155, 14, 10), helmet); hm.castShadow = true;
    const vm = new THREE.Mesh(new THREE.SphereGeometry(0.159, 14, 8, Math.PI / 2 - 0.95, 1.9, 1.05, 0.72), visor);
    const chin = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.08, 0.1), helmet); chin.position.set(0, -0.12, 0.08);
    this.head.add(hm, vm, chin);
    g.add(this.torso, this.stripe, this.neck, ...this.uarm, ...this.farm, ...this.hand, ...this.thigh, ...this.shin, ...this.foot, ...this.fingers, this.head);
    this.fingers.forEach((f) => (f.visible = false));
  }
  pose(name, spec) {
    let hip, neck, hands, knees, feet, elbows, fingers = null;
    if (name === 'ride') {
      hip = V(0, spec.seatY + 0.1, spec.seatZ + 0.02);
      const a = spec.torsoLean;
      neck = V(0, hip.y + Math.cos(a) * 0.52, hip.z + Math.sin(a) * 0.52);
      hands = [V(spec.hand[0], spec.hand[1], spec.hand[2]), V(-spec.hand[0], spec.hand[1], spec.hand[2])];
      knees = [V(spec.knee[0], spec.knee[1], spec.knee[2]), V(-spec.knee[0], spec.knee[1], spec.knee[2])];
      feet = [V(spec.foot[0], spec.foot[1], spec.foot[2]), V(-spec.foot[0], spec.foot[1], spec.foot[2])];
    } else {
      const ox = -0.85, oz = 0.1;
      hip = V(ox, 0.95, oz);
      neck = V(ox, 1.48, oz);
      hands = [V(ox + 0.27, 0.93, oz + 0.04), V(ox - 0.27, 0.93, oz + 0.04)];
      knees = [V(ox + 0.11, 0.5, oz + 0.04), V(ox - 0.11, 0.5, oz + 0.04)];
      feet = [V(ox + 0.12, 0.06, oz + 0.06), V(ox - 0.12, 0.06, oz + 0.06)];
      if (name === 'peace') {
        hands[1] = V(ox - 0.3, 1.8, oz + 0.14);
        fingers = hands[1];
      }
      if (name === 'lean') { // leaning on the bike, one hand on seat
        hands[0] = V(ox + 0.55, 0.88, oz - 0.1);
      }
    }
    const sh = [V(neck.x + 0.21, neck.y - 0.06, neck.z - 0.02), V(neck.x - 0.21, neck.y - 0.06, neck.z - 0.02)];
    elbows = [0, 1].map((k) => {
      const s = k ? -1 : 1;
      const m = sh[k].clone().add(hands[k]).multiplyScalar(0.5);
      if (fingers && k === 1) return V(neck.x - 0.36, neck.y + 0.0, neck.z + 0.12);
      m.x += s * 0.07; m.y -= 0.07;
      return m;
    });
    place(this.torso, hip, V(neck.x, neck.y - 0.04, neck.z), 0.4, 0.25);
    place(this.stripe, V(hip.x, hip.y + 0.2, hip.z), V(neck.x, neck.y - 0.25, neck.z), 0.41, 0.255);
    this.stripe.scale.y *= 0.25;
    place(this.neck, V(neck.x, neck.y - 0.05, neck.z), V(neck.x, neck.y + 0.06, neck.z), 0.1);
    this.head.position.set(neck.x, neck.y + 0.2, neck.z + 0.02);
    for (let k = 0; k < 2; k++) {
      place(this.uarm[k], sh[k], elbows[k], 0.1);
      place(this.farm[k], elbows[k], hands[k], 0.085);
      this.hand[k].position.copy(hands[k]); this.hand[k].scale.set(0.08, 0.1, 0.1);
      const hk = V(hip.x + (k ? -0.11 : 0.11), hip.y, hip.z);
      place(this.thigh[k], hk, knees[k], 0.15);
      place(this.shin[k], knees[k], feet[k], 0.11);
      this.foot[k].position.set(feet[k].x, feet[k].y - 0.02, feet[k].z + 0.05); this.foot[k].scale.set(0.1, 0.08, 0.24);
    }
    this.fingers.forEach((f) => (f.visible = !!fingers));
    if (fingers) {
      place(this.fingers[0], fingers, V(fingers.x - 0.04, fingers.y + 0.12, fingers.z), 0.022);
      place(this.fingers[1], fingers, V(fingers.x + 0.03, fingers.y + 0.12, fingers.z), 0.022);
    }
    this.group.rotation.y = name === 'ride' ? 0 : -0.5;
  }
}
