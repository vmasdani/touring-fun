// Runs tools/cek_jadwal.js without a browser, with stand-ins for the vehicles' sizes: node --import ./tools/offline/hook.mjs tools/offline/lalin.mjs "d=toba&s=900&menit=4&kasus=bareng"
import fs from 'node:fs';
globalThis.AKAR = new URL('../../jalan-desa/src/gunung/', import.meta.url).href; globalThis.CARI = process.argv[2] || ''; globalThis.document ??= { timeline: null };
const F = Object.getPrototypeOf(async () => {}).constructor, r = await new F(fs.readFileSync(new URL('../cek_jadwal.js', import.meta.url), 'utf8').replaceAll('await import(', 'await globalThis.MUAT('))
  .call(null, (globalThis.MUAT = (u) => import(u))).catch((e) => ({ salah: e.stack })); if (r.salah) console.log(r.salah); else for (const k in r) console.log(k.padEnd(8), JSON.stringify(r[k]));
process.exit(0);
