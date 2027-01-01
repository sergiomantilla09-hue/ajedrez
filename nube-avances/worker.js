// Guarda el avance de cada persona, asociado a su cuenta de Google (DISENO.md 5b.4).
// No entiende lo que guarda: la mezcla la hace la app (avances.js). Aquí solo se evita que dos aparatos se pisen: para escribir hay que
// traer la versión que se leyó.
// Entrar: el aparato inventa un secreto y manda a Google su resumen (nonce). Google devuelve una credencial firmada con el correo y ese
// resumen; entrar.html la trae aquí, y solo el aparato que conoce el secreto recoge la sesión. Nada se guarda en claro: ni secretos ni sesiones.
import { DurableObject } from "cloudflare:workers";
const TOPE = 3e6, TROZO = 4e5, CUENTAS = 200, DIAS = 7, BOLETO = 6e5, SESION = 400 * 864e5, LLENO = 4e9;
const CORS = { "access-control-allow-origin": "*", "access-control-allow-methods": "GET, PUT, POST, DELETE, OPTIONS", "access-control-allow-headers": "authorization, content-type, x-version", "access-control-expose-headers": "x-version", "access-control-max-age": "86400", "cache-control": "no-store" };
const di = (s, cuerpo = null, h = {}) => new Response(cuerpo, { status: s, headers: { ...CORS, ...h } }), js = (s, o) => di(s, JSON.stringify(o), { "content-type": "application/json" });
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, "0")).join(""), suma = async t => hex(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(t)));
const b64 = t => Uint8Array.from(atob(t.replace(/-/g, "+").replace(/_/g, "/")), c => c.charCodeAt(0)), parte = t => JSON.parse(new TextDecoder().decode(b64(t)));
let llaves = { t: 0, k: [] };
async function llave(kid, env) {
  const hay = () => llaves.k.find(k => k.kid === kid);
  // las llaves de Google cambian cada tanto: se vuelven a pedir cada hora, o si llega una que no se conoce (como mucho una vez por minuto)
  if (Date.now() - llaves.t > 36e5 || !hay() && Date.now() - llaves.t > 6e4) { const r = await fetch(env.GOOGLE_LLAVES || "https://www.googleapis.com/oauth2/v3/certs"); if (!r.ok) throw Error("llaves"); llaves = { t: Date.now(), k: (await r.json()).keys }; }
  return hay();
}
// null si la credencial no es de Google, no es para esta app, no trae un correo confirmado o ya es vieja
async function google(token, env) {
  const p = String(token).split("."); if (p.length !== 3 || !env.GOOGLE_CLIENTE) return null;
  let c, d, f; try { c = parte(p[0]); d = parte(p[1]); f = b64(p[2]); } catch (e) { return null; }
  if (c.alg !== "RS256") return null; const k = await llave(c.kid, env); if (!k) return null;
  const K = await crypto.subtle.importKey("jwk", { kty: k.kty, n: k.n, e: k.e }, { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["verify"]);
  if (!await crypto.subtle.verify("RSASSA-PKCS1-v1_5", K, f, new TextEncoder().encode(p[0] + "." + p[1]))) return null;
  const ya = Date.now() / 1000;
  if (d.aud !== env.GOOGLE_CLIENTE || !["https://accounts.google.com", "accounts.google.com"].includes(d.iss) || !(d.exp > ya) || !(d.iat > ya - 600) || !d.sub || !d.email || d.email_verified !== true || !/^[0-9a-f]{64}$/.test(d.nonce || "")) return null;
  return d;
}
export default {
  async fetch(req, env) {
    if (req.method === "OPTIONS") return di(204);
    const ruta = new URL(req.url).pathname, A = env.AVANCES.get(env.AVANCES.idFromName("avances")), cuerpo = async () => { const t = await req.text(); try { return t.length < 8000 && JSON.parse(t) || {}; } catch (e) { return {}; } };
    if (req.method === "POST" && ruta === "/entrar") { const d = await google((await cuerpo()).credencial, env); if (!d) return di(401); const r = await A.entra(d.nonce, await suma("google:" + d.sub), d.email); return r === "ok" ? js(200, { correo: d.email }) : di(r === "lleno" ? 507 : 409); }
    if (req.method === "POST" && ruta === "/boleto") { const s = (await cuerpo()).secreto; if (!/^[\w-]{43}$/.test(s || "")) return di(400);
      const c = btoa(String.fromCharCode(...crypto.getRandomValues(new Uint8Array(32)))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=/g, ""), r = await A.recoge(await suma(s), await suma(c)); return r ? js(200, { c, m: r.correo, u: r.cuenta }) : di(204); }
    if (ruta !== "/avance" && ruta !== "/salir" && ruta !== "/cuenta") return di(404);
    const t = /^Bearer ([\w-]{43})$/.exec(req.headers.get("authorization") || ""); if (!t) return di(401); const h = await suma(t[1]);
    if (ruta === "/salir") { if (req.method !== "POST") return di(405); await A.sale(h); return di(204); }
    if (ruta === "/cuenta") return req.method !== "DELETE" ? di(405) : di(await A.borra(h) ? 204 : 401);
    if (req.method !== "GET" && req.method !== "PUT") return di(405);
    const v = +req.headers.get("x-version") || 0;
    if (req.method === "GET") { const r = await A.lee(h, v); return !r ? di(401) : r.igual ? di(304) : r.v ? di(200, r.datos, { "content-type": "application/json", "x-version": String(r.v) }) : di(404); }
    if (+req.headers.get("content-length") > TOPE) return di(413);
    const datos = await req.text(); if (datos.length > TOPE) return di(413); if (datos[0] !== "{") return di(400);
    const r = await A.escribe(h, v, datos); return !r ? di(401) : r.v ? di(200, null, { "x-version": String(r.v) }) : di(r.lleno ? 507 : 409);
  }
};
export class Avances extends DurableObject {
  constructor(ctx, env) { super(ctx, env); this.q = (s, ...a) => ctx.storage.sql.exec(s, ...a).toArray();
    ["cuenta (id TEXT PRIMARY KEY, v INTEGER, dia TEXT)", "trozo (id TEXT, dia TEXT, n INTEGER, t TEXT, PRIMARY KEY (id, dia, n))", "boleto (b TEXT PRIMARY KEY, id TEXT, correo TEXT, vence INTEGER)", "sesion (h TEXT PRIMARY KEY, id TEXT, vence INTEGER)"].forEach(t => this.q("CREATE TABLE IF NOT EXISTS " + t)); }
  limpia() { this.q("DELETE FROM boleto WHERE vence < ?", Date.now()); this.q("DELETE FROM sesion WHERE vence < ?", Date.now()); }
  // el correo solo vive en el boleto: si nadie lo recoge, se borra solo
  alarm() { this.limpia(); }
  entra(b, id, correo) { this.limpia(); this.ctx.storage.setAlarm(Date.now() + BOLETO + 1000);
    if (this.q("SELECT 1 FROM boleto WHERE b = ?", b).length) return "usado";
    if (!this.q("SELECT 1 FROM cuenta WHERE id = ?", id).length) { if (this.q("SELECT count(*) AS n FROM cuenta")[0].n >= CUENTAS) return "lleno"; this.q("INSERT INTO cuenta VALUES (?, 0, '')", id); }
    this.q("INSERT INTO boleto VALUES (?, ?, ?, ?)", b, id, correo, Date.now() + BOLETO); return "ok"; }
  // se recoge una sola vez; el boleto queda vacío hasta que vence para que la misma credencial no sirva de nuevo
  recoge(b, h) { const x = this.q("SELECT id, correo FROM boleto WHERE b = ? AND vence > ? AND id <> ''", b, Date.now())[0]; if (!x) return null;
    this.q("UPDATE boleto SET id = '', correo = '' WHERE b = ?", b); this.q("INSERT INTO sesion VALUES (?, ?, ?)", h, x.id, Date.now() + SESION); return { cuenta: x.id, correo: x.correo }; }
  sale(h) { this.q("DELETE FROM sesion WHERE h = ?", h); }
  // borra todo lo de la persona, también las copias de otros días, y cierra la sesión en todos sus aparatos
  borra(h) { const id = this.de(h); if (!id) return false; return this.ctx.storage.transactionSync(() => { for (const t of ["trozo", "cuenta", "sesion", "boleto"]) this.q("DELETE FROM " + t + " WHERE id = ?", id); return true; }); }
  de(h) { const s = this.q("SELECT id, vence FROM sesion WHERE h = ? AND vence > ?", h, Date.now())[0]; if (s && s.vence < Date.now() + SESION - 7 * 864e5) this.q("UPDATE sesion SET vence = ? WHERE h = ?", Date.now() + SESION, h); return s && s.id; }
  lee(h, v) { const id = this.de(h); if (!id) return null; const c = this.q("SELECT v, dia FROM cuenta WHERE id = ?", id)[0]; if (!c || !c.v) return { v: 0 }; if (c.v === v) return { igual: true };
    return { v: c.v, datos: this.q("SELECT t FROM trozo WHERE id = ? AND dia = ? ORDER BY n", id, c.dia).map(x => x.t).join("") }; }
  // cada día queda aparte y se conservan los últimos: si algo saliera mal, se puede volver a un día anterior
  escribe(h, v, datos) { const id = this.de(h); if (!id) return null; if (this.ctx.storage.sql.databaseSize > LLENO) return { v: 0, lleno: true };
    return this.ctx.storage.transactionSync(() => { const c = this.q("SELECT v FROM cuenta WHERE id = ?", id)[0], dia = new Date().toISOString().slice(0, 10); if (!c || c.v !== v) return { v: 0 };
      this.q("DELETE FROM trozo WHERE id = ? AND dia = ?", id, dia); for (let i = 0, n = 0; i < datos.length; i += TROZO) this.q("INSERT INTO trozo VALUES (?, ?, ?, ?)", id, dia, n++, datos.slice(i, i + TROZO));
      this.q("UPDATE cuenta SET v = ?, dia = ? WHERE id = ?", v + 1, dia, id);
      this.q("DELETE FROM trozo WHERE id = ? AND dia NOT IN (SELECT DISTINCT dia FROM trozo WHERE id = ? ORDER BY dia DESC LIMIT ?)", id, id, DIAS); return { v: v + 1 }; }); }
}
