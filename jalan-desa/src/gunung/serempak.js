// Shared clock of online mode: every device counts the same milliseconds, so that the time of day, the rain and the traffic can be worked out alike on every device, without the server sending any of them.
// net.js calls setel() when a message of the server carries its time; until then, and offline, the device's own clock counts (geser = 0). Nothing here knows about drawing or about the network.
let geser = 0, tepat = false; // ms added to the device's clock; whether a server time was heard
export const kini = () => Date.now() + geser; // shared time: ms since 1970, UTC
export function setel(serverMs, pergiPulang = 0) { if (!(serverMs > 1e12)) return; geser = serverMs + pergiPulang / 2 - Date.now(); tepat = true; } // pergiPulang: ms the question and its answer took together, if known
export const tersetel = () => tepat, selisih = () => geser;
// A number from 0 up to (not including) 1 out of whole numbers, the same on every device: undi(seed, area, slot, ...). Not for secrets.
export function undi(...n) { let h = 2166136261 >>> 0; for (const v of n) { h ^= v | 0; h = Math.imul(h, 16777619); h ^= h >>> 15; h = Math.imul(h, 2246822519); h ^= h >>> 13; } h = Math.imul(h ^ (h >>> 16), 3266489917); return ((h ^ (h >>> 15)) >>> 0) / 4294967296; }
export const bibit = (teks) => { let h = 2166136261 >>> 0; for (let i = 0; i < teks.length; i++) h = Math.imul(h ^ teks.charCodeAt(i), 16777619); return h | 0; }; // a whole number out of a text (a region id), for undi()
