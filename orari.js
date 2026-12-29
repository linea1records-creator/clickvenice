// Orari di battelli e autobus calcolati sul telefono, dai file in dati/ (prima: funzioni Supabase «actv» e «corsa»; stesso codice, stesse risposte).
// Gira in un lavoratore a parte (orari-worker.js) così la mappa non si ferma. Vedi «Orari e acqua senza server» in CLAUDE.md.
const FILE = { orari: "./dati/orari-battelli.json?v=1", bus: "./dati/actv-bus.json", tratte: "./dati/tratte-battelli.json?v=1" };
let leggi = async (u) => {
  const r = await fetch(new URL(u, import.meta.url));
  if (!r.ok) throw new Error(u + " " + r.status);
  return r.json();
};
export const usaFile = (f) => {
  leggi = f;
};
const inCorso = {};
const file = (u) => inCorso[u] || (inCorso[u] = leggi(u).catch((e) => {
  delete inCorso[u];
  throw e;
}));
const json = (b, _s) => b;
const base = (n) => n.replace(/\s*"[^"]*"\s*$/, "").replace(/\s*\((fermata[^)]*|[A-Z]{1,2}|ex [^)]*)\)\s*$/i, "").replace(/\s+[A-Z]\d?$/, "").trim();
const lettera = (n) => (String(n).match(/"([^"]+)"\s*$/) || String(n).match(/\(([A-Z]\d?)\)\s*$/) || String(n).match(/\s([A-Z]\d?)$/) || [])[1] || "";
const norm = (s) => (" " + s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9]+/g, " ") + " ").replace(/ (fondamente|fondamenta|f te|fte) /g, " fte ").replace(/ (piazzale|p le|ple) /g, " ple ").replace(/ (san|santa|santo|sant|ss|s) /g, " s ").replace(/ (stazione|santa lucia) /g, " ferrovia ").replace(/\s+/g, " ").trim();
const hav = (a, b, c, d) => Math.hypot((a - c) * 111e3, (b - d) * 78e3);
const isBusTrip = (t) => String(t[1]).startsWith("B:");
const GR = {};
async function load(bus) {
  const k = bus ? "bus" : "solo";
  if (!GR[k]) GR[k] = costruisci(bus).catch((e) => {
    GR[k] = null;
    throw e;
  });
  return GR[k];
}
async function costruisci(bus) {
  const d = await file(FILE.orari), rows = Object.entries(d).map(([key, pack]) => ({ key, pack }));
  if (bus) rows.push({ key: "actv_aut_gtfs", pack: await file(FILE.bus) });
  const p = { stops: [], routes: [], heads: [], services: {}, trips: [], busFrom: -1 };
  for (const key of ["actv_gtfs", "alilaguna_gtfs", "actv_aut_gtfs"]) {
    const row = rows.find((r) => r.key === key);
    if (!row) continue;
    const q = row.pack, ali = key === "alilaguna_gtfs", eBus = key === "actv_aut_gtfs", so = p.stops.length, ro = p.routes.length, ho = p.heads.length, sp = ali ? "A:" : eBus ? "B:" : "";
    if (eBus) p.busFrom = so;
    q.stops.forEach((x) => p.stops.push(x));
    q.routes.forEach((x) => {
      if (eBus) {
        p.routes.push([x[0], x[1], x[2] || "0B5CAD", "Bus"]);
        return;
      }
      if (!ali) {
        p.routes.push([x[0], x[1], x[2], "ACTV"]);
        return;
      }
      const nm = String(x[3] || x[1]).toLowerCase(), nice = nm.charAt(0).toUpperCase() + nm.slice(1);
      p.routes.push([x[0], "Alilaguna " + nice, x[2] || (/aranc/.test(nm) ? "F28C28" : /ross/.test(nm) ? "D7263D" : /verd/.test(nm) ? "2E9E4F" : "1F5FBF"), "Alilaguna"]);
    });
    q.heads.forEach((h) => p.heads.push(h));
    Object.entries(q.services).forEach(([k, v]) => p.services[sp + k] = v);
    q.trips.forEach((t) => {
      const f = t[3].slice();
      for (let k = 0; k < f.length; k += 3) f[k] += so;
      p.trips.push([t[0] + ro, sp + t[1], t[2] + ho, f]);
    });
  }
  const isBusStop = (i) => p.busFrom >= 0 && i >= p.busFrom;
  const groups = [], byKey = /* @__PURE__ */ new Map(), stopGroup = [];
  p.stops.forEach((s, i) => {
    const b = base(s[1]), kk = norm(b), L = byKey.get(kk) || [];
    let g = L.find((x) => hav(x.lat0, x.lng0, s[2], s[3]) < 400);
    if (!g) {
      g = { n: b, k: kk, st: [], lat: 0, lng: 0, lat0: s[2], lng0: s[3], bus: true };
      L.push(g);
      byKey.set(kk, L);
      groups.push(g);
    }
    g.st.push(i);
    g.lat += s[2];
    g.lng += s[3];
    if (!isBusStop(i)) g.bus = false;
  });
  const glist = groups;
  glist.forEach((g, gi) => {
    g.lat /= g.st.length;
    g.lng /= g.st.length;
    g.i = gi;
    g.st.forEach((s) => stopGroup[s] = gi);
  });
  const walk = glist.map(() => []);
  glist.forEach((a, i) => glist.forEach((b, j) => {
    if (i === j) return;
    const d2 = hav(a.lat, a.lng, b.lat, b.lng);
    if (d2 < 350) walk[i].push([j, Math.ceil(d2 / 80) + 1]);
  }));
  const linesAt = /* @__PURE__ */ new Map();
  p.trips.forEach((t) => {
    if (isBusTrip(t)) return;
    const f = t[3], nm = p.routes[t[0]][1];
    for (let k = 0; k + 3 < f.length; k += 3) {
      let S = linesAt.get(f[k]);
      if (!S) {
        S = /* @__PURE__ */ new Set();
        linesAt.set(f[k], S);
      }
      S.add(nm);
    }
  });
  return { p, glist, stopGroup, walk, linesAt, isBusStop };
}
function romeNow() {
  const f = new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Rome", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hour12: false, weekday: "short" });
  const parts = Object.fromEntries(f.formatToParts(/* @__PURE__ */ new Date()).map((x) => [x.type, x.value]));
  const ymd = parts.year + parts.month + parts.day, wd = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].indexOf(parts.weekday);
  return { ymd, wd, min: +parts.hour % 24 * 60 + +parts.minute };
}
function prevDay(ymd, wd) {
  const d = new Date(Date.UTC(+ymd.slice(0, 4), +ymd.slice(4, 6) - 1, +ymd.slice(6, 8)) - 864e5);
  return { ymd: d.toISOString().slice(0, 10).replace(/-/g, ""), wd: (wd + 6) % 7 };
}
function nextDay(ymd, wd) {
  const d = new Date(Date.UTC(+ymd.slice(0, 4), +ymd.slice(4, 6) - 1, +ymd.slice(6, 8)) + 864e5);
  return { ymd: d.toISOString().slice(0, 10).replace(/-/g, ""), wd: (wd + 1) % 7 };
}
function active(sv, ymd, wd) {
  if (!sv) return false;
  if (sv.meno.includes(ymd)) return false;
  if (sv.piu.includes(ymd)) return true;
  return sv.da && sv.da <= ymd && ymd <= sv.a && sv.g[wd] === 1;
}
const PFX = ["", "A:", "B:"];
const pfxOf = (k) => k.startsWith("A:") ? 1 : k.startsWith("B:") ? 2 : 0;
function equivDay(g, ymd, wd, pi) {
  const sv = Object.entries(g.p.services).filter(([k]) => pfxOf(k) === pi).map(([, v]) => v);
  if (!sv.length || sv.some((x) => active(x, ymd, wd))) return { ymd, wd };
  const starts = sv.map((x) => x.da).filter(Boolean).sort(), first = starts[0];
  if (!first) return { ymd, wd };
  let d = new Date(Date.UTC(+first.slice(0, 4), +first.slice(4, 6) - 1, +first.slice(6, 8)));
  for (let i = 0; i < 7; i++) {
    if ((d.getUTCDay() + 6) % 7 === wd) break;
    d = new Date(d.getTime() + 864e5);
  }
  return { ymd: d.toISOString().slice(0, 10).replace(/-/g, ""), wd };
}
function serviceDay(g, pi) {
  const now = romeNow(), sv = Object.entries(g.p.services).filter(([k]) => pi === void 0 || pfxOf(k) === pi).map(([, v]) => v);
  if (!sv.length || sv.some((x) => active(x, now.ymd, now.wd))) return { ...now, equivalente: null };
  const starts = sv.map((x) => x.da).filter(Boolean).sort(), first = starts[0];
  if (!first) return { ...now, equivalente: null };
  let d = new Date(Date.UTC(+first.slice(0, 4), +first.slice(4, 6) - 1, +first.slice(6, 8)));
  for (let i = 0; i < 7; i++) {
    const wd = (d.getUTCDay() + 6) % 7;
    if (wd === now.wd) break;
    d = new Date(d.getTime() + 864e5);
  }
  const ymd = d.toISOString().slice(0, 10).replace(/-/g, "");
  return { ...now, ymd, equivalente: ymd };
}
function threeDays(g) {
  return PFX.map((_, pi) => {
    const d = serviceDay(g, pi), p = prevDay(d.ymd, d.wd);
    const x = nextDay(d.ymd, d.wd);
    return { d, y: equivDay(g, p.ymd, p.wd, pi), x: equivDay(g, x.ymd, x.wd, pi) };
  });
}
function connections(g, fromMin, toMin, conBus) {
  const days = threeDays(g);
  const now = days[0].d, out = [];
  g.p.trips.forEach((t, ti) => {
    if (!conBus && isBusTrip(t)) return;
    const { d, y, x } = days[pfxOf(String(t[1]))];
    for (const [ymd, wd, off] of [[d.ymd, d.wd, 0], [y.ymd, y.wd, -1440], [x.ymd, x.wd, 1440]]) {
      if (off > 0 && toMin < 1440) continue;
      if (!active(g.p.services[t[1]], ymd, wd)) continue;
      const f = t[3];
      for (let k = 0; k + 3 < f.length; k += 3) {
        const dep = f[k + 2] + off, arr = f[k + 4] + off;
        if (dep < fromMin || dep > toMin) continue;
        out.push([dep, arr, f[k], f[k + 3], ti, off]);
      }
    }
  });
  out.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  return { now, conns: out };
}
function findGroup(g, q) {
  if (!q) return null;
  const L = g.glist.filter((x) => !x.bus);
  if (/^-?\d+\.\d+,-?\d+\.\d+$/.test(q)) {
    const [la, lo] = q.split(",").map(Number);
    let bi = -1, bd = 1e9;
    g.p.stops.forEach((s, i) => {
      if (g.isBusStop(i)) return;
      const d = hav(la, lo, s[2], s[3]);
      if (d < bd) {
        bd = d;
        bi = i;
      }
    });
    if (bi >= 0 && bd < 150) {
      const x = g.glist[g.stopGroup[bi]];
      if (x && !x.bus) return x;
    }
    let best = null;
    bd = 1e9;
    for (const x of L) {
      const d = hav(la, lo, x.lat, x.lng);
      if (d < bd) {
        bd = d;
        best = x;
      }
    }
    return best;
  }
  const k = norm(q);
  return L.find((x) => x.k === k) || L.find((x) => x.k.startsWith(k)) || L.find((x) => x.k.includes(k)) || null;
}
const hhmm = (m) => {
  const x = (m % 1440 + 1440) % 1440;
  return String(Math.floor(x / 60)).padStart(2, "0") + ":" + String(x % 60).padStart(2, "0");
};
function places(g, q, maxM, wl) {
  if (!q) return [];
  if (wl) {
    const out = [];
    for (const it of wl.split("|")) {
      const [n, m] = it.split("~");
      const k = norm(n || ""), x2 = g.glist.find((y) => y.k === k && !y.bus);
      if (x2 && isFinite(+m)) out.push({ g: x2, w: Math.max(0, Math.round(+m)) });
    }
    if (out.length) return out;
  }
  if (/^-?\d+\.\d+,-?\d+\.\d+$/.test(q)) {
    const [la, lo] = q.split(",").map(Number);
    const l = g.glist.map((x2) => ({ x: x2, d: hav(la, lo, x2.lat, x2.lng) })).sort((p, r) => p.d - r.d);
    const near = l.filter((o, k) => k === 0 || o.d <= maxM).slice(0, 16);
    return near.map((o) => ({ g: o.x, w: o.d < 40 ? 0 : Math.ceil(o.d * 1.3 / 80) }));
  }
  const x = findGroup(g, q);
  return x ? [{ g: x, w: 0 }] : [];
}
function csa(g, conns, from, to, t0, maxCorse) {
  const N = g.glist.length, best = new Array(N).fill(Infinity), inTrip = /* @__PURE__ */ new Map(), via = new Array(N).fill(null), rides = new Array(N).fill(99), wk = new Array(N).fill(0);
  const rb = new Array(N).fill(Infinity), rv = new Array(N).fill(null), rn = new Array(N).fill(99), rw = new Array(N).fill(0);
  const tw = /* @__PURE__ */ new Map();
  to.forEach((t) => tw.set(t.g.i, t.w));
  const goal = () => {
    let m = Infinity;
    tw.forEach((w, i) => {
      if (rb[i] + w < m) m = rb[i] + w;
    });
    return m;
  };
  for (const s of from) if (t0 + s.w < best[s.g.i]) {
    best[s.g.i] = t0 + s.w;
    rides[s.g.i] = 0;
    wk[s.g.i] = s.w;
    via[s.g.i] = s.w ? { walk: true, from: -1, dep: t0, arr: t0 + s.w } : null;
  }
  let lim = Infinity;
  const better = (t, n, w, T, N2, W) => t < T || t === T && (n < N2 || n === N2 && w < W);
  for (const c of conns) {
    const [dep, arr, s1, s2, ti] = c, g1 = g.stopGroup[s1], g2 = g.stopGroup[s2];
    if (dep > lim) break;
    const key = ti * 3 + Math.round(c[5] / 1440) + 1;
    let ride = inTrip.get(key);
    const ready = best[g1] + (via[g1] && !via[g1].walk ? 2 : 0), canBoard = ready <= dep && rides[g1] < maxCorse;
    if (!ride) {
      if (canBoard) {
        ride = { board: g1, dep, ti, n: rides[g1] + 1, wk: wk[g1], nx: s2, s1 };
        inTrip.set(key, ride);
      }
    } else if (canBoard && g1 !== ride.board && (rides[g1] + 1 < ride.n || rides[g1] + 1 === ride.n && wk[g1] < ride.wk)) {
      ride = { board: g1, dep, ti, n: rides[g1] + 1, wk: wk[g1], nx: s2, s1 };
      inTrip.set(key, ride);
    }
    if (!ride) continue;
    const leg = { ti: ride.ti, from: ride.board, dep: ride.dep, arr, off: c[5], nx: ride.nx, s1: ride.s1, s2 };
    if (better(arr, ride.n, ride.wk, rb[g2], rn[g2], rw[g2])) {
      rb[g2] = arr;
      rn[g2] = ride.n;
      rw[g2] = ride.wk;
      rv[g2] = leg;
      for (const [j, w] of g.walk[g2]) if (better(arr + w, ride.n, ride.wk + w, rb[j], rn[j], rw[j])) {
        rb[j] = arr + w;
        rn[j] = ride.n;
        rw[j] = ride.wk + w;
        rv[j] = { walk: true, from: g2, dep: arr, arr: arr + w };
      }
      lim = goal();
    }
    if (better(arr, ride.n, ride.wk, best[g2], rides[g2], wk[g2])) {
      best[g2] = arr;
      rides[g2] = ride.n;
      wk[g2] = ride.wk;
      via[g2] = leg;
      for (const [j, w] of g.walk[g2]) if (better(arr + w, ride.n, ride.wk + w, best[j], rides[j], wk[j])) {
        best[j] = arr + w;
        via[j] = { walk: true, from: g2, dep: arr, arr: arr + w };
        rides[j] = ride.n;
        wk[j] = ride.wk + w;
      }
    }
  }
  let end = -1, endT = Infinity;
  tw.forEach((w, i) => {
    if (rb[i] === Infinity) return;
    const t = rb[i] + w;
    if (t < endT || t === endT && end >= 0 && (rn[i] < rn[end] || rn[i] === rn[end] && rw[i] + w < rw[end] + tw.get(end))) {
      endT = t;
      end = i;
    }
  });
  if (end < 0) return null;
  const legs = [];
  let cur = end, guard = 0, v = rv[end];
  if (v && v.walk) {
    legs.unshift({ ...v, to: cur });
    cur = v.from;
    v = rv[cur];
  }
  if (v) {
    legs.unshift({ ...v, to: cur });
    cur = v.from;
  }
  while (cur >= 0 && via[cur] && guard++ < 20) {
    const x = via[cur];
    legs.unshift({ ...x, to: cur });
    cur = x.from;
  }
  const nm = (i) => i < 0 ? "partenza" : g.glist[i].n;
  return {
    arrivo: rb[end],
    fine: endT,
    fine_min: tw.get(end) || 0,
    da: nm(legs.find((l) => !l.walk)?.from ?? end),
    a: g.glist[end].n,
    legs: legs.map((l) => {
      if (l.walk) return { tipo: "piedi", da: nm(l.from), a: g.glist[l.to].n, min: l.arr - l.dep, parte: hhmm(l.dep), lat: g.glist[l.to].lat, lng: g.glist[l.to].lng };
      const tr = g.p.trips[l.ti], ro = g.p.routes[tr[0]], f = tr[3];
      const ferm = [];
      let on = false;
      for (let k = 0; k < f.length; k += 3) {
        const gi = g.stopGroup[f[k]];
        if (gi === l.from) on = true;
        if (on) {
          const s = g.p.stops[f[k]];
          ferm.push([+(+s[2]).toFixed(5), +(+s[3]).toFixed(5)]);
        }
        if (on && gi === l.to) break;
      }
      return {
        tipo: ro[3] === "Bus" ? "bus" : "linea",
        linea: ro[1],
        colore: ro[2],
        azienda: ro[3],
        direzione: g.p.heads[tr[2]],
        prossima: g.p.stops[l.nx] ? base(String(g.p.stops[l.nx][1])) : "",
        da: g.glist[l.from].n,
        a: g.glist[l.to].n,
        parte: hhmm(l.dep),
        arriva: hhmm(l.arr),
        min: l.arr - l.dep,
        ferm,
        da_imb: l.s1 != null && g.p.stops[l.s1] ? lettera(g.p.stops[l.s1][1]) : "",
        a_imb: l.s2 != null && g.p.stops[l.s2] ? lettera(g.p.stops[l.s2][1]) : "",
        da_lat: g.glist[l.from].lat,
        da_lng: g.glist[l.from].lng,
        a_lat: g.glist[l.to].lat,
        a_lng: g.glist[l.to].lng
      };
    })
  };
}
// tabellone dei bus e dei tram a Piazzale Roma, Mestre Centro o Lido (prossime 3 ore), stessa forma della funzione Supabase «stazioni»
async function tabelloneBus(q) {
  const pk = await file(FILE.bus), lu = q.get("luogo") || "proma", arr = q.get("verso") === "arrivi", g = { p: pk };
  const d = serviceDay(g, 0), qui = pk.stops.map((s) => lu === "mestre" ? /^mestre centro/i.test(s[1]) : lu === "lido" ? /elisabetta/i.test(s[1]) && hav(+s[2], +s[3], 45.4176, 12.3689) < 350 : /^(venezia|piazzale roma)/i.test(s[1]) && hav(+s[2], +s[3], 45.438, 12.3188) < 250);
  if (!qui.some(Boolean)) throw new Error("fermata senza orari");
  const y0 = prevDay(d.ymd, d.wd), x0 = nextDay(d.ymd, d.wd), y = equivDay(g, y0.ymd, y0.wd, 0), x = equivDay(g, x0.ymd, x0.wd, 0), out = [], visti = /* @__PURE__ */ new Set();
  for (const t of pk.trips) {
    const f = t[3], n = f.length / 3;
    for (const [day, off] of [[d, 0], [y, -1440], [x, 1440]]) {
      if (!active(pk.services[t[1]], day.ymd, day.wd)) continue;
      for (let i = 0; i < n; i++) {
        const k = arr ? n - 1 - i : i;
        if (!qui[f[k * 3]] || (arr ? k === 0 : k === n - 1)) continue;
        const m = f[k * 3 + (arr ? 1 : 2)] + off;
        if (m < d.min || m > d.min + 180) break;
        const linea = pk.routes[t[0]][1], luogo = arr ? pk.stops[f[0]][1] : pk.heads[t[2]], id = linea + luogo + m;
        if (!visti.has(id)) out.push({ linea, luogo, m, ora: hhmm(m), tra_min: m - d.min, fermata: pk.stops[f[k * 3]][1], tram: /^T\d/i.test(linea) });
        visti.add(id);
        break;
      }
    }
  }
  return { corse: out.sort((a, b) => a.m - b.m), orario_del: d.equivalente };
}
export async function actv(testo) {
  const q = new URLSearchParams(testo), az = q.get("azione") || "partenze";
  if (az === "bus") return tabelloneBus(q);
  try {
    const g = await load(az === "viaggio" && q.get("bus") !== "0");
    if (az === "fermate") return json({ pontili: g.glist.filter((x) => !x.bus).map((x) => [x.n, +x.lat.toFixed(6), +x.lng.toFixed(6), [...new Set(x.st.flatMap((i) => [...g.linesAt.get(i) || []]))]]), linee: g.p.routes.filter((r) => r[3] !== "Bus").map((r) => [r[1], r[2], r[3]]) });
    const now = romeNow();
    if (az === "posizioni") {
      const days = threeDays(g);
      const t = now.min, out = [];
      g.p.trips.forEach((tr) => {
        if (isBusTrip(tr)) return;
        const { d, y } = days[pfxOf(String(tr[1]))], f = tr[3], n = f.length / 3;
        for (const [ymd, wd, off] of [[d.ymd, d.wd, 0], [y.ymd, y.wd, -1440]]) {
          if (t < f[1] + off - 1 || t >= f[f.length - 2] + off) continue;
          if (!active(g.p.services[tr[1]], ymd, wd)) continue;
          let i0 = 0;
          for (let k = 0; k < n; k++) if (f[k * 3 + 2] + off <= t) i0 = k;
          let i1 = n - 1;
          for (let k = n - 1; k >= 0; k--) if (f[k * 3 + 1] + off >= t + 5) i1 = k;
          if (i1 <= i0) i1 = Math.min(n - 1, i0 + 1);
          const st = [];
          for (let k = i0; k <= i1; k++) {
            const s = g.p.stops[f[k * 3]];
            st.push([+(+s[2]).toFixed(5), +(+s[3]).toFixed(5), f[k * 3 + 1] + off, f[k * 3 + 2] + off]);
          }
          const r = g.p.routes[tr[0]];
          out.push([r[1], r[2], g.p.heads[tr[2]] || "", r[3], st, base(g.p.stops[f[(i0 + 1 < n ? i0 + 1 : i0) * 3]][1])]);
        }
      });
      return json({ adesso: now.min, battelli: out, orario_del: serviceDay(g, 0).equivalente });
    }
    if (az === "partenze") {
      const st = findGroup(g, q.get("pontile") || "");
      if (!st) return json({ errore: "pontile_non_trovato" }, 404);
      const ore = Math.max(1, Math.min(24, +(q.get("ore") || 4))), n = Math.min(1500, +(q.get("n") || 12));
      const { conns } = connections(g, now.min - 1, now.min + ore * 60, false);
      const seen = /* @__PURE__ */ new Set(), out = [];
      for (const c of conns) {
        if (g.stopGroup[c[2]] !== st.i) continue;
        const t = g.p.trips[c[4]], k = c[4] + ":" + c[5];
        if (seen.has(k)) continue;
        seen.add(k);
        out.push({
          linea: g.p.routes[t[0]][1],
          colore: g.p.routes[t[0]][2],
          azienda: g.p.routes[t[0]][3],
          direzione: g.p.heads[t[2]],
          prossima: base(g.p.stops[c[3]][1]),
          ora: hhmm(c[0]),
          tra_min: c[0] - now.min,
          banchina: lettera(g.p.stops[c[2]][1]),
          imb_lat: +(+g.p.stops[c[2]][2]).toFixed(6),
          imb_lng: +(+g.p.stops[c[2]][3]).toFixed(6)
        });
        if (out.length >= n) break;
      }
      const imb = /* @__PURE__ */ new Map();
      st.st.forEach((i) => {
        if (g.isBusStop(i)) return;
        const s = g.p.stops[i], L = g.linesAt.get(i);
        if (!L || !L.size) return;
        const l = lettera(s[1]) || "·";
        const o = imb.get(l) || { l, lat: +s[2], lng: +s[3], linee: /* @__PURE__ */ new Set() };
        L.forEach((x) => o.linee.add(x));
        imb.set(l, o);
      });
      const imbarcaderi = [...imb.values()].sort((a, b) => a.l.localeCompare(b.l)).map((o) => ({
        l: o.l,
        lat: +o.lat.toFixed(6),
        lng: +o.lng.toFixed(6),
        linee: [...o.linee].sort((a, b) => a.localeCompare(b, "it", { numeric: true }))
      }));
      return json({ pontile: st.n, adesso: hhmm(now.min), partenze: out, imbarcaderi, orario_del: serviceDay(g, 0).equivalente });
    }
    if (az === "viaggio") {
      const A = places(g, q.get("da") || "", 1e3, q.get("dw")), B = places(g, q.get("a") || "", 800, q.get("aw"));
      if (!A.length || !B.length) return json({ errore: "pontile_non_trovato", da: A[0]?.g.n, a: B[0]?.g.n }, 404);
      if (A.length === 1 && B.length === 1 && A[0].g.i === B[0].g.i) return json({ errore: "stesso_pontile" }, 400);
      const t0 = now.min + Math.max(0, Math.min(1440, +(q.get("fra") || 0)));
      const conBus = q.get("bus") !== "0";
      const { conns } = connections(g, t0, t0 + 60 * Math.max(1, Math.min(24, +(q.get("ore") || 5))), conBus);
      const veloce = csa(g, conns, A, B, t0, 5), diretto = csa(g, conns, A, B, t0, 1);
      if (!veloce && !diretto && A.some((x) => B.some((y) => y.g.i === x.g.i))) return json({ errore: "stesso_pontile" }, 400);
      const opz = (diretto && veloce && diretto.fine <= veloce.fine + 4 ? [diretto] : [veloce, diretto]).filter(Boolean).map((o) => ({ arrivo: hhmm(o.arrivo), durata_min: o.arrivo - now.min, fine_min: o.fine_min, da: o.da, a: o.a, cambi: Math.max(0, o.legs.filter((l) => l.tipo !== "piedi").length - 1), bus: o.legs.some((l) => l.tipo === "bus"), tappe: o.legs }));
      const o0 = opz[0];
      return json({ da: o0 ? o0.da : A[0].g.n, a: o0 ? o0.a : B[0].g.n, fine_min: o0 ? o0.fine_min : 0, adesso: hhmm(now.min), opzioni: opz, orario_del: serviceDay(g, 0).equivalente });
    }
    return json({ errore: "azione_sconosciuta" }, 400);
  } catch (e) {
    throw e;
  }
}
export const corsa = /* @__PURE__ */ (() => {
  const base2 = (n) => n.replace(/\s*"[^"]*"\s*$/, "").replace(/\s*\((fermata[^)]*|[A-Z]{1,2}|ex [^)]*)\)\s*$/i, "").replace(/\s+[A-Z]\d?$/, "").trim();
  const norm2 = (s) => s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9]+/g, " ").trim();
  const hav2 = (a, b, c, d) => Math.hypot((a - c) * 111e3, (b - d) * 78e3);
  const hhmm2 = (m) => {
    const x = (Math.round(m) % 1440 + 1440) % 1440;
    return String(Math.floor(x / 60)).padStart(2, "0") + ":" + String(x % 60).padStart(2, "0");
  };
  let D = null;
  async function load2() {
    if (D) return D;
    const pk = await file(FILE.orari), stops = [], trips = [];
    for (const key of ["actv_gtfs", "alilaguna_gtfs"]) {
      if (!pk[key]) continue;
      const q = pk[key], ali = key === "alilaguna_gtfs", so = stops.length;
      q.stops.forEach((x) => stops.push(x));
      const names = q.routes.map((x) => {
        if (!ali) return String(x[1]);
        const nm = String(x[3] || x[1]).toLowerCase();
        return "Alilaguna " + nm.charAt(0).toUpperCase() + nm.slice(1);
      });
      q.trips.forEach((t) => {
        const f = t[3].slice();
        for (let k = 0; k < f.length; k += 3) f[k] += so;
        trips.push({ linea: names[t[0]], dir: q.heads[t[2]] || "", f });
      });
    }
    return D = { stops, trips };
  }
  return async function corsa2(testo) {
    const q = new URLSearchParams(testo);
    const linea = q.get("linea") || "", dir = q.get("dir") || "", la = +(q.get("la") || 0), lo = +(q.get("lo") || 0), t = +(q.get("t") || NaN), tol = Math.min(600, +(q.get("tol") || 60)), nx = norm2(q.get("nx") || ""), tutto = q.get("tutto") === "1";
    if (!linea || !la || !lo || isNaN(t)) return json({ errore: "parametri" }, 400);
    try {
      const d = await load2();
      let best = null;
      for (const tr of d.trips) {
        if (tr.linea !== linea || dir && tr.dir !== dir) continue;
        const f2 = tr.f, n2 = f2.length / 3;
        for (let k = 0; k < n2; k++) {
          const dep = f2[k * 3 + 2], diff = ((dep - t) % 1440 + 1440) % 1440;
          if (diff > 0.5 && diff < 1439.5) continue;
          const s = d.stops[f2[k * 3]], dist = hav2(la, lo, +s[2], +s[3]);
          if (dist > tol) continue;
          const okNx = !nx || k + 1 < n2 && norm2(base2(String(d.stops[f2[(k + 1) * 3]][1]))) === nx;
          const sc = dist + (okNx ? 0 : 1e5);
          if (!best || sc < best.sc) best = { tr, k, dist, sc, off: t - dep };
        }
      }
      if (!best) return json({ errore: "corsa_non_trovata" }, 404);
      const f = best.tr.f, n = f.length / 3, out = [];
      for (let k = tutto ? 0 : best.k; k < n; k++) {
        const s = d.stops[f[k * 3]], ar = f[k * 3 + 1] + best.off, dp = f[k * 3 + 2] + best.off;
        out.push({ n: base2(String(s[1])), lat: +(+s[2]).toFixed(5), lng: +(+s[3]).toFixed(5), arr: hhmm2(ar), dep: Math.round(dp * 10) / 10, ar: Math.round(ar * 10) / 10 });
      }
      let tratti = null;
      if (tutto) {
        const k5 = (x) => x.toFixed(5), F = out, keys = [];
        for (let i = 1; i < F.length; i++) keys.push(`${k5(F[i - 1].lat)},${k5(F[i - 1].lng)}>${k5(F[i].lat)},${k5(F[i].lng)}`);
        try {
          const m = await file(FILE.tratte);
          tratti = keys.map((k) => m[k] || null);
        } catch (_) {
          tratti = null;
        }
      }
      return json({ linea, dir: best.tr.dir, fermate: out, qui: tutto ? best.k : 0, tratti });
    } catch (e) {
      throw e;
    }
  };
})();
