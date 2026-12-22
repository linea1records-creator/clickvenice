/* lavoratore di GTVenice: unione e differenza dei poligoni di terra e acqua (acqua-poligoni.js) fuori dal filo del gioco */
import { vecClip } from "./acqua-poligoni.js?v=1";
onmessage = e => { const { id, polys, greens, M } = e.data; let r = null, err = null; try{ r = vecClip(polys, greens, M); }catch(x){ err = String(x); } postMessage({ id, r, err }); };
