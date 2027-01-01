// Une el avance de varios aparatos sin que uno pise al otro (DISENO.md 5b.4). Sin pantalla ni red: solo cuentas, probadas en pruebas/avances.mjs.
// une(base, a, b): a y b son { "ajedrez-…": valor }. base es lo último en que los dos coincidieron: con ella se sabe qué cambió cada uno,
// se suman los contadores y se respetan los borrados. Sin base (la primera vez, o una copia en un archivo) no se borra nada y gana lo mejor.
(() => {
  const DAY = 864e5, obj = x => x && typeof x === "object" && !Array.isArray(x) ? x : {}, arr = x => Array.isArray(x) ? x : [];
  const orden = x => Array.isArray(x) ? x.map(orden) : x && typeof x === "object" ? Object.fromEntries(Object.keys(x).sort().map(k => [k, orden(x[k])])) : x;
  const txt = x => JSON.stringify(orden(x)), eq = (x, y) => x === y || txt(x) === txt(y);
  // tres caminos: si solo cambió uno, vale ese; si cambiaron los dos, decide f(base, a, b)
  const tres = (b, x, y, f) => eq(x, y) ? x : b !== undefined && eq(x, b) ? y : b !== undefined && eq(y, b) ? x : x === undefined ? y : y === undefined ? x : f(b, x, y);
  const num = x => +x || 0, max = (b, x, y) => Math.max(num(x), num(y));
  // si los dos sumaron desde la última vez, cuentan los dos; sin base no se sabe qué es repetido y vale el mayor
  const suma = (b, x, y) => b === undefined ? max(b, x, y) : Math.max(num(x), num(y), num(x) + num(y) - num(b));
  const fijo = (b, x, y) => txt(x) > txt(y) ? x : y; // cualquiera sirve, pero los dos aparatos eligen el mismo
  const mapa = f => (b, x, y) => { const B = b === undefined ? undefined : obj(b), X = obj(x), Y = obj(y), o = {};
    for (const k of new Set([...Object.keys(X), ...Object.keys(Y)])) { const v = tres(B && B[k], X[k], Y[k], f); if (v !== undefined) o[k] = v; } return o; };
  const lista = (id, ord, tope, f = fijo) => (b, x, y) => { const m = L => Object.fromEntries(arr(L).map(e => [id(e), e]));
    return Object.values(mapa(f)(b === undefined ? undefined : m(b), m(x), m(y))).sort((p, q) => { const u = ord(p), v = ord(q); return u < v ? -1 : u > v ? 1 : txt(p) < txt(q) ? -1 : 1; }).slice(-tope); };
  const conj = lista(e => txt(e), e => e, 1e5);
  const dia = campos => (b, x, y) => { const d = [x.d || "", y.d || ""]; if (d[0] !== d[1]) return d[0] > d[1] ? x : y;
    const B = obj(b).d === d[0] ? b : undefined, o = { ...x, ...y }; campos.forEach(k => { if (k in x || k in y) o[k] = suma(B && num(B[k]), x[k], y[k]); }); return o; };
  // un reto de El Ascenso: { ok, r repasos, due, f fallos, t, g medallas por ejercicio, v (medallas de antes), m medalla, pl, rz }. Una medalla nunca baja
  const reto = (b, x, y) => { let g; const lar = (p, q, f) => [...Array(Math.max(arr(p).length, arr(q).length)).keys()].map(i => f(arr(p)[i], arr(q)[i]));
    if (x.g || y.g) { const viejo = (p, n) => p.g || [...Array(n).keys()].map(i => p.v ? num(p.v[i]) >= 1 ? 3 : 0 : p.ok ? Math.min(3, p.m || 1) : 0), n = Math.max(arr(x.g).length, arr(y.g).length); g = lar(viejo(x, n), viejo(y, n), (p, q) => max(0, p, q)); }
    const cual = () => { if (!!x.ok !== !!y.ok && !(b && b.ok)) return x.ok ? x : y; // aprobarlo en un aparato vale en los dos
      if (b && b.ok && num(x.t) !== num(y.t)) return num(x.t) > num(y.t) ? x : y; // ya estaba aprobado: manda el último repaso, aunque se haya fallado
      for (const k of ["r", "t", "due"]) if (num(x[k]) !== num(y[k])) return num(x[k]) > num(y[k]) ? x : y; return fijo(b, x, y); };
    const W = cual(), o = { ...W }; o.f = max(0, x.f, y.f); if (g) o.g = g; if (x.v || y.v) o.v = lar(x.v, y.v, (p, q) => max(0, p, q));
    if (x.m || y.m) o.m = max(0, x.m, y.m); if (x.pl || y.pl) o.pl = max(0, x.pl, y.pl); return o; };
  // un examen: vale entero el del aparato que va más adelante (pruebas: pn planes, dv rival que se desvía, fn y tb finales, g partidas); u, lo que ya salió, se junta
  const examen = (b, x, y) => {
    // Antes, otro aparato podía reiniciar al leer el último cero, que era provisional.
    const corregido = (a, z) => b && num(a.n) === num(b.n) && num(z.n) === num(b.n) + 1 && !z.pz &&
      ["pn", "dv", "fn", "tb", "g"].some(k => { const i = arr(b[k]).length - 1; return i >= 0 && b[k][i] === 0 && arr(a[k])[i] === 1; });
    const p = e => num(e.n) * 1000 + num(e.pz) * 100 + ["pn", "dv", "fn", "tb", "g"].reduce((a, k) => a + arr(e[k]).length, 0), W = !!x.ok !== !!y.ok ? x.ok ? x : y : corregido(x, y) ? x : corregido(y, x) ? y : p(x) > p(y) ? x : p(y) > p(x) ? y : fijo(b, x, y);
    if (!x.u && !y.u) return W; const O = W === x ? y : x; return { ...W, u: [...arr(O.u).filter(k => !arr(W.u).includes(k)), ...arr(W.u)] }; };
  const camino = v2 => (b, x, y) => { const N = c => c === undefined ? undefined : { ...c, p: obj(c.p), e: c.v ? obj(c.e) : v2(c.e), n: obj(c.n) }; b = N(b); x = N(x); y = N(y); const B = b || {}, de = (k, f) => tres(B[k], x[k], y[k], f), o = { v: 2 };
    o.p = mapa(reto)(b && B.p, x.p, y.p); o.e = mapa(examen)(b && B.e, x.e, y.e); o.n = mapa(mapa(suma))(b && B.n, x.n, y.n);
    o.a = de("a", max); o.r = de("r", max); o.d = de("d", dia(["l", "j", "z"])); for (const k of ["a", "r", "d"]) if (o[k] === undefined) delete o[k]; if (x.q5 || y.q5) o.q5 = 1; return o; };
  const repaso = (b, x, y) => { const W = num(x.last) !== num(y.last) ? num(x.last) > num(y.last) ? x : y : num(x.box) !== num(y.box) ? num(x.box) > num(y.box) ? x : y : fijo(b, x, y);
    return { ...W, runs: suma(b && num(b.runs), x.runs, y.runs), ok: suma(b && num(b.ok), x.ok, y.ok), fails: mapa(suma)(b && obj(b.fails), x.fails, y.fails) }; };
  // el refuerzo: de cada tema vale lo último que se hizo; los puntos van por día y tema, así que el mismo no suma dos veces
  const refuerzo = (b, x, y) => ({ i: mapa((c, p, q) => num(p.t) !== num(q.t) ? num(p.t) > num(q.t) ? p : q : fijo(c, p, q))(b && obj(b.i), x.i, y.i), h: mapa(max)(b && obj(b.h), x.h, y.h) });
  const caja = (b, x, y) => num(x.due) !== num(y.due) ? num(x.due) > num(y.due) ? x : y : num(x.box) >= num(y.box) ? x : y;
  const racha = (b, x, y) => x.last !== y.last ? (x.last || "") > (y.last || "") ? x : y : num(x.n) >= num(y.n) ? x : y;
  const visto = (b, x, y) => Object.fromEntries(Object.entries(mapa(max)(undefined, x, y)).sort((p, q) => q[1] - p[1] || (p[0] < q[0] ? -1 : 1)).slice(0, 3000));

  const K = {
    "camino": 0, "estudio": mapa(conj), "vc-vistos": mapa(conj), "animadas": mapa(max), "videofecha": mapa(max), "trofeos": mapa(max), "refuerzo": refuerzo, "video": mapa(max), "video-preguntas": mapa((b, x, y) => ({ n: max(0, x.n, y.n), r: mapa(max)(undefined, x.r, y.r), ...(x.v || y.v ? { v: num(x.v?.t) === num(y.v?.t) ? fijo(b, x.v, y.v) : num(x.v?.t) > num(y.v?.t) ? x.v : y.v } : {}) })), "videodia": fijo,
    "hoy": dia(["rep", "vid", "ej", "gui", "est"]), "racha": racha, "repaso": mapa(repaso), "repertorio": mapa(fijo),
    "err-srs": mapa(caja), "mis-errores": lista(e => e.id, () => 0, 120), "momentos": lista(e => e.k, e => num(e.due), 60, caja),
    "progreso": lista(e => e.id, e => num(e.date), 60, (b, x, y) => num(x.date) >= num(y.date) ? x : y), "recientes": lista(e => e.start + "|" + arr(e.moves).join(" "), e => num(e.when), 8, (b, x, y) => num(x.when) >= num(y.when) ? x : y),
    "pz-hist": lista(e => e.t ? "t" + e.t : txt(e), e => num(e.t), 300), "pz-ok": conj, "pz-visto": visto, "pz-fijo": (b, x, y) => !!(x || y), "pz-rating": 0,
    "resueltos": conj, "lineas": lista(e => e.id, e => e.id, 1e4), "guardadas": 0, "usuario": (b, x, y) => x && y ? fijo(b, x, y) : x || y
  };
  // las guardadas van de la más nueva a la más vieja
  const guardadas = lista(e => e.id, e => num(e.id), 200); K.guardadas = (b, x, y) => guardadas(b, x, y).reverse();
  const P = "ajedrez-", claves = Object.keys(K).map(k => P + k);
  function une(base, a, b, v2 = e => obj(e)) {
    const o = {};
    for (const k of Object.keys(K)) {
      const c = P + k, B = base ? base[c] : undefined, f = k === "camino" ? camino(v2) : k !== "pz-rating" ? K[k]
        // el nivel: con base se suma lo que ganó o perdió cada uno; sin base vale el del aparato con más ejercicios hechos
        : (z, x, y) => { if (z !== undefined) return Math.max(400, Math.min(3000, num(x) + num(y) - num(z))); const h = d => arr(d[P + "pz-hist"]).length; return h(a) > h(b) ? x : h(b) > h(a) ? y : Math.max(x, y); };
      const v = a[c] === undefined ? b[c] : b[c] === undefined ? a[c] : tres(B, a[c], b[c], f); // una clave entera que falta no es un borrado
      if (v !== undefined) o[c] = v;
    }
    return o;
  }
  const A = { une, claves, eq };
  if (typeof module !== "undefined") module.exports = A; else window.AVANCES = A;
})();
