// Lets node load the game's modules: 'three' becomes the small stand-in beside this file. Used by jalan.mjs.
import { registerHooks } from 'node:module';
const three = new URL('./three.mjs', import.meta.url).href;
registerHooks({ resolve(s, c, n) { return s === 'three' ? { url: three, shortCircuit: true } : n(s, c); }, load(url, c, n) { return url.endsWith('.js') ? n(url, { ...c, format: 'module' }) : n(url, c); } });
