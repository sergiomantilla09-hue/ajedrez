// Prueba la unión de avances: node pruebas/avances.mjs
import assert from "node:assert/strict"; import { createRequire } from "node:module";
const { une, eq } = createRequire(import.meta.url)("../avances.js"), k = o => Object.fromEntries(Object.entries(o).map(([a, b]) => ["ajedrez-" + a, b]));
const T = (n, f) => { f(); console.log("ok", n); };
const par = (b, x, y) => { b = b && k(b); x = k(x); y = k(y); const u = une(b, x, y), w = une(b, y, x); assert(eq(u, w), "el orden cambia el resultado"); assert(eq(une(b && x, u, u), u));
  assert(eq(une(null, u, x), une(null, x, u))); return Object.fromEntries(Object.entries(u).map(([a, c]) => [a.slice(8), c])); };
const cam = (p, m = {}) => ({ camino: { v: 2, p, e: {}, n: {}, a: 1, r: 0, d: { d: "2026-12-30", l: 0, j: 0, z: 0 }, ...m } });
T("la primera vez queda lo mejor de cada aparato", () => { const u = par(null, cam({ a: { ok: 1, r: 1, f: 0, t: 5, g: [3, 1, 2] }, b: { f: 2, r: 0 } }), cam({ a: { r: 0, f: 1, t: 9, g: [1, 3, 0] }, c: { ok: 1, r: 0, g: [3] } }));
  assert.deepEqual(u.camino.p.a.g, [3, 3, 2]); assert.equal(u.camino.p.a.ok, 1); assert.equal(u.camino.p.a.r, 1); assert(u.camino.p.b && u.camino.p.c.ok); });
T("medallas de antes contra medallas nuevas", () => { assert.deepEqual(par(null, cam({ a: { ok: 1, r: 0, m: 3 } }), cam({ a: { r: 0, f: 0, g: [1, 0] } })).camino.p.a.g, [3, 3]); assert.deepEqual(par(null, cam({ a: { v: [1, 0], r: 0 } }), cam({ a: { r: 0, g: [0, 2] } })).camino.p.a.g, [3, 2]); });
T("el platino no baja", () => assert.equal(par(cam({ a: { ok: 1, r: 1, t: 1, m: 3 } }), cam({ a: { ok: 1, r: 1, t: 2, m: 4 } }), cam({ a: { ok: 0, r: 0, f: 1, t: 3, m: 3 } })).camino.p.a.m, 4));
T("un repaso fallado después manda", () => { const p = par(cam({ a: { ok: 1, r: 1, t: 1 } }), cam({ a: { ok: 1, r: 2, t: 2 } }), cam({ a: { ok: 0, r: 0, f: 1, t: 3 } })).camino.p.a; assert.equal(p.ok, 0); });
T("los contadores suman lo de los dos, sin repetir", () => { const h = (ej, o = {}) => ({ hoy: { d: "2026-12-30", ej, rep: 0, ...o } }); assert.equal(par(h(3), h(5), h(4)).hoy.ej, 6); assert.equal(par(null, h(5), h(4)).hoy.ej, 5); assert.equal(par(h(3), h(3), h(4)).hoy.ej, 4);
  const n = z => cam({}, { n: { 1: { z } } }); assert.equal(par(n(10), n(12), n(11)).camino.n[1].z, 13); assert.equal(par(n(10), n(12), cam({}, { n: { 1: { z: 11 }, 2: { j: 1 } } })).camino.n[2].j, 1); });
T("otro día empieza de cero", () => assert.equal(par({ hoy: { d: "2026-12-29", ej: 9 } }, { hoy: { d: "2026-12-29", ej: 10 } }, { hoy: { d: "2026-12-30", ej: 1 } }).hoy.ej, 1));
T("lo borrado se queda borrado, lo nuevo entra", () => { const g = (...i) => ({ guardadas: i.map(id => ({ id, n: "p" + id })) }); assert.deepEqual(par(g(2, 1), g(2), g(3, 2, 1)).guardadas.map(x => x.id), [3, 2]); assert.deepEqual(par(null, g(2), g(3, 1)).guardadas.map(x => x.id), [3, 2, 1]); });
T("nivel", () => { const n = (r, h) => ({ "pz-rating": r, "pz-hist": [...Array(h)].map((_, i) => ({ t: r * 1000 + i, w: 1 })) }); assert.equal(par(n(1200, 1), n(1230, 2), n(1190, 3))["pz-rating"], 1220); const u = par(null, n(1300, 5), n(1180, 40)); assert.equal(u["pz-rating"], 1180); assert.equal(u["pz-hist"].length, 45); });
T("un aparato recién instalado no borra nada", () => { const x = { ...cam({ a: { ok: 1, r: 0 } }), guardadas: [{ id: 1 }], racha: { n: 5, last: "2026-12-30" } }; assert(eq(par(x, {}, x), x)); assert(eq(par(null, {}, x), x)); });
T("racha, videos, líneas vistas", () => { const u = par(null, { racha: { n: 9, last: "2026-12-20" }, animadas: { pensar: 2 }, videofecha: { pensar: 20261230 }, video: { colle: 30 }, estudio: { colle: [0, 2] } }, { racha: { n: 2, last: "2026-12-30" }, animadas: { pensar: 1, seguras: 1 }, video: { colle: 200 }, estudio: { colle: [1] } });
  assert.equal(u.racha.n, 2); assert.deepEqual(u.animadas, { pensar: 2, seguras: 1 }); assert.deepEqual(u.videofecha, { pensar: 20261230 }); assert.equal(u.video.colle, 200); assert.deepEqual(u.estudio.colle, [0, 1, 2]); });
T("los trofeos de los dos aparatos se juntan y ninguno baja", () => { const v = (x) => ({ trofeos: x }); assert.deepEqual(par(null, v({ pensar: 2040, "tab-nogal": 1 }), v({ pensar: 1080, seguras: 40 })).trofeos, { pensar: 2040, seguras: 40, "tab-nogal": 1 }); assert.equal(par(v({ pensar: 2040 }), v({ pensar: 3000 }), v({ pensar: 2090 })).trofeos.pensar, 3000); });
T("el refuerzo se junta sin contar dos veces", () => { const v = (i, h) => ({ refuerzo: { i, h } }); const u = par(null, v({ a: { b: 2, t: 9 } }, { "2026-12-30|a": 10, "2026-12-30|b": 5 }), v({ a: { b: 1, t: 5 }, c: { b: 0, t: 1 } }, { "2026-12-30|a": 5, "2026-12-29|a": 10 })).refuerzo; assert.equal(u.i.a.b, 2); assert(u.i.c); assert.deepEqual(Object.values(u.h).reduce((p, q) => p + q), 25); });
T("examen del plan viejo", () => assert.equal(une(null, { "ajedrez-camino": { p: {}, e: { 1: { ok: 1 } } } }, { "ajedrez-camino": { v: 2, p: {}, e: {} } }, e => e ? { 1: e[1], 2: e[1] } : {})["ajedrez-camino"].e[2].ok, 1));
T("examen: manda el que va más adelante y no se olvida lo que ya salió", () => { const e = x => cam({}, { e: { 1: x } }), u = par(null, e({ pz: 1, pn: [1, 1], u: ["a", "b"] }), e({ pz: 1, pn: [1], u: ["c"] })).camino.e[1];
  assert.deepEqual(u.pn, [1, 1]); assert.deepEqual([...u.u].sort(), ["a", "b", "c"]); });
T("la prueba del plan que llegó después no se pierde al juntar", () => { const u = par(null, cam({ "pa-pensar": { r: 0, f: 0, lib: 1 } }, { q5: 1 }), cam({})).camino; assert.equal(u.q5, 1); assert.equal(u.p["pa-pensar"].lib, 1); });
T("las preguntas de las videoclases se juntan: lo acertado en un aparato vale en los dos", () => { const v = x => ({ "video-preguntas": x }), u = par(null, v({ castiga: { n: 1, r: { 0: 1, 1: 0 } } }), v({ castiga: { n: 0, r: { 1: 1, 2: 0 } }, pensar: { n: 2, r: {} } }))["video-preguntas"]; assert.deepEqual(u, { castiga: { n: 1, r: { 0: 1, 1: 1, 2: 0 } }, pensar: { n: 2, r: {} } }); });
T("al repetir la videoclase no vuelven las respuestas de la vuelta anterior", () => {
  const v = (t, r) => ({ "video-preguntas": { pensar: { n: 1, r: { 0: 1 }, v: { t, r } } } });
  assert.deepEqual(par(null, v(1, { 0: 1 }), v(2, {}))["video-preguntas"].pensar.v.r, {});
});
T("examen: el acierto sobrevive al reinicio causado por un cero provisional antiguo", () => {
  const e = x => cam({}, { e: { 1: x } });
  assert.deepEqual(par(e({ pn: [0, 0] }), e({ pn: [0, 1] }), e({ n: 1, u: [] })).camino.e[1].pn, [0, 1]);
  assert.equal(par(e({ pn: [0, 0] }), e({ pn: [0, 0], u: ["a"] }), e({ n: 1 })).camino.e[1].n, 1);
});
