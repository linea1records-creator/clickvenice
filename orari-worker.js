// lavoratore degli orari (modulo): riceve { id, f: "actv" | "corsa", q } e risponde { id, r } oppure { id, err }
import { actv, corsa } from "./orari.js?v=1";
self.onmessage = async e => {
  const { id, f, q } = e.data;
  try { const r = await (f === "corsa" ? corsa(q) : actv(q)); postMessage({ id, r }); } catch (x) { postMessage({ id, err: String(x) }); }
};
