// Guarda el avance de la app para que los aparatos de una persona queden emparejados (DISENO.md 5b.4).
// No entiende lo que guarda: la mezcla la hace la app (avances.js). Aquí solo se evita que dos aparatos se pisen: para escribir hay que
// traer la versión que se leyó. Se entra con el código de emparejar, del que solo se guarda su resumen (SHA-256).
import { DurableObject } from "cloudflare:workers";
const TOPE = 6e6, TROZO = 4e5, CUENTAS = 20, DIAS = 14;
const CORS = { "access-control-allow-origin": "*", "access-control-allow-methods": "GET, PUT, OPTIONS", "access-control-allow-headers": "authorization, content-type, x-version", "access-control-expose-headers": "x-version", "access-control-max-age": "86400", "cache-control": "no-store" };
const di = (s, cuerpo = null, h = {}) => new Response(cuerpo, { status: s, headers: { ...CORS, ...h } });
export default {
  async fetch(req, env) {
    if (req.method === "OPTIONS") return di(204);
    if (new URL(req.url).pathname !== "/avance") return di(404);
    const cod = /^Bearer ([0-9A-HJKMNP-TV-Z]{16})$/.exec(req.headers.get("authorization") || "");
    if (!cod) return di(401);
    if (req.method !== "GET" && req.method !== "PUT") return di(405);
    const id = [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode("ajedrez:" + cod[1])))].map(b => b.toString(16).padStart(2, "0")).join("");
    const A = env.AVANCES.get(env.AVANCES.idFromName("avances"));
    if (req.method === "GET") { const r = await A.lee(id, +req.headers.get("x-version") || 0); return r.igual ? di(304) : r.v ? di(200, r.datos, { "content-type": "application/json", "x-version": String(r.v) }) : di(404); }
    if (+req.headers.get("content-length") > TOPE) return di(413);
    const datos = await req.text(); if (datos.length > TOPE) return di(413); if (datos[0] !== "{") return di(400);
    const r = await A.escribe(id, +req.headers.get("x-version") || 0, datos);
    return r.v ? di(200, null, { "x-version": String(r.v) }) : di(r.lleno ? 507 : 409);
  }
};
export class Avances extends DurableObject {
  constructor(ctx, env) { super(ctx, env); this.q = (s, ...a) => ctx.storage.sql.exec(s, ...a).toArray();
    this.q("CREATE TABLE IF NOT EXISTS cuenta (id TEXT PRIMARY KEY, v INTEGER, dia TEXT)"); this.q("CREATE TABLE IF NOT EXISTS trozo (id TEXT, dia TEXT, n INTEGER, t TEXT, PRIMARY KEY (id, dia, n))"); }
  lee(id, v) { const c = this.q("SELECT v, dia FROM cuenta WHERE id = ?", id)[0]; if (!c) return { v: 0 }; if (c.v === v) return { igual: true };
    return { v: c.v, datos: this.q("SELECT t FROM trozo WHERE id = ? AND dia = ? ORDER BY n", id, c.dia).map(x => x.t).join("") }; }
  // cada día queda aparte y se conservan los últimos: si algo saliera mal, se puede volver a un día anterior
  escribe(id, v, datos) { return this.ctx.storage.transactionSync(() => { const c = this.q("SELECT v FROM cuenta WHERE id = ?", id)[0], dia = new Date().toISOString().slice(0, 10);
    if ((c ? c.v : 0) !== v) return { v: 0 }; if (!c && this.q("SELECT count(*) AS n FROM cuenta")[0].n >= CUENTAS) return { v: 0, lleno: true };
    this.q("DELETE FROM trozo WHERE id = ? AND dia = ?", id, dia); for (let i = 0, n = 0; i < datos.length; i += TROZO) this.q("INSERT INTO trozo VALUES (?, ?, ?, ?)", id, dia, n++, datos.slice(i, i + TROZO));
    this.q("INSERT INTO cuenta VALUES (?, ?, ?) ON CONFLICT (id) DO UPDATE SET v = excluded.v, dia = excluded.dia", id, v + 1, dia);
    this.q("DELETE FROM trozo WHERE id = ? AND dia NOT IN (SELECT DISTINCT dia FROM trozo WHERE id = ? ORDER BY dia DESC LIMIT ?)", id, id, DIAS);
    return { v: v + 1 }; }); }
}
