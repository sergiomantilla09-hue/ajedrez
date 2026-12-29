// Sube a R2 el audio de nube/audio.txt que falte o haya cambiado. Nunca borra nada.
//   node nube/subir-audio.mjs            sube y al final comprueba
//   node nube/subir-audio.mjs --revisar  solo dice qué falta
// Necesita CLOUDFLARE_ACCOUNT_ID y CLOUDFLARE_API_TOKEN en el entorno (nunca en el repositorio ni en el chat).
import { readFileSync, readdirSync, existsSync, statSync } from "node:fs";
import { createHash } from "node:crypto";
import { fileURLToPath } from "node:url";
process.chdir(fileURLToPath(new URL("..", import.meta.url)));
const { CLOUDFLARE_ACCOUNT_ID: cuenta, CLOUDFLARE_API_TOKEN: llave, R2_BUCKET = "ajedrez-audio", CF_API = "https://api.cloudflare.com/client/v4" } = process.env;
if (!cuenta || !llave) { console.error("Faltan CLOUDFLARE_ACCOUNT_ID y CLOUDFLARE_API_TOKEN en el entorno"); process.exit(1); }
const base = `${CF_API}/accounts/${cuenta}/r2/buckets/${R2_BUCKET}/objects`, espera = ms => new Promise(r => setTimeout(r, ms));
async function api(url, op = {}) {
  for (let i = 0; ; i++) {
    let r, falla;
    try { r = await fetch(url, { ...op, headers: { authorization: `Bearer ${llave}`, ...op.headers } }); } catch (e) { falla = e; }
    if (r?.ok) return r.json();
    // Cloudflare admite 1.200 llamadas cada 5 minutos: al llegar al tope se espera y se sigue
    if (i < 8 && (!r || r.status === 429 || r.status >= 500)) { await espera((+r?.headers.get("retry-after") || Math.min(60, 2 ** i)) * 1000); continue; }
    throw falla || new Error(`Cloudflare respondió ${r.status}: ${(await r.text()).slice(0, 300)}`);
  }
}
const md5 = f => createHash("md5").update(readFileSync(f)).digest("hex");
const carpetas = readFileSync("nube/audio.txt", "utf8").split("\n").filter(Boolean);
const locales = carpetas.filter(existsSync).flatMap(c => readdirSync(c, { recursive: true, withFileTypes: true }).filter(e => e.isFile()).map(e => `${e.parentPath}/${e.name}`));
async function pendientes() {
  const hay = new Map();
  for (const c of carpetas) for (let cursor = ""; ;) {
    const j = await api(`${base}?per_page=1000&prefix=${encodeURIComponent(c + "/")}${cursor && "&cursor=" + encodeURIComponent(cursor)}`);
    for (const o of j.result) hay.set(o.key, { t: +o.size, e: String(o.etag).replace(/"/g, "") });
    if (!j.result_info?.is_truncated) break;
    cursor = j.result_info.cursor;
  }
  // el etag de R2 es el md5 del archivo, salvo si se subió por partes: ahí solo se compara el tamaño
  return locales.filter(f => { const o = hay.get(f); return !o || o.t !== statSync(f).size || (/^[0-9a-f]{32}$/.test(o.e) && o.e !== md5(f)); });
}
let falta = await pendientes();
console.log(`${locales.length} archivos de audio, ${falta.length} por subir`);
if (process.argv.includes("--revisar")) process.exit(falta.length ? 1 : 0);
// los índices van al final: así la app nunca anuncia un audio que todavía no está
const indice = f => f.endsWith(".json"), tandas = [falta.filter(f => !indice(f)), falta.filter(indice)];
let n = 0;
for (const t of tandas) await Promise.all(Array.from({ length: 6 }, async () => {
  for (let f; (f = t.shift());) {
    await api(`${base}/${f.split("/").map(encodeURIComponent).join("/")}`, { method: "PUT", body: readFileSync(f), headers: { "content-type": "application/octet-stream" } });
    if (++n % 200 === 0) console.log(`${n} de ${falta.length}`);
  }
}));
if (n) falta = await pendientes();
if (falta.length) { console.error(`No quedaron bien ${falta.length}: ${falta.slice(0, 5).join(", ")}`); process.exit(1); }
console.log("Todo el audio está en R2 y coincide");
