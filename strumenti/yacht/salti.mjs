// Prova dei salti tra i ponti dello yacht: cp ../../yacht.js yacht.mjs && node salti.mjs → quanti salti per coppia di ponti, e nessun atterraggio dove si resta bloccati.
import { YA, yFloor, yBlocked, yacSalto } from "./yacht.mjs";
const n = {}; let fermi = 0, tot = 0;
for (const P of YA.ponti) for (const y of new Set(P.c.map(c => c.y))) for (let x = -45; x < 44; x += .3) for (let z = -7; z <= 7; z += .3){ const f = yFloor(x, z, y); if (f === null || Math.abs(f - y) > .05 || yBlocked(x, z, y, y, true)) continue;
  for (let k = 0; k < 16; k++){ const s = yacSalto(x, z, y, k * Math.PI / 8, true); if (!s) continue; tot++; const q = y + (s.giu ? " giù a " : " su a ") + s.y; n[q] = (n[q] || 0) + 1;
    let ok = false; for (let j = 0; j < 16; j++){ const b = j * Math.PI / 8; if (!yBlocked(s.x + Math.cos(b) * .09, s.z + Math.sin(b) * .09, s.y, s.y, true) && !yBlocked(s.x + Math.cos(b) * .59, s.z + Math.sin(b) * .59, s.y, s.y, true)) ok = true; } if (!ok) fermi++; } }
console.log(n, "salti", tot, "bloccati", fermi);
