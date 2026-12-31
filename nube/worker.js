// Cloudflare sirve solo los archivos de dist/. Aquí llega lo que no encuentra: la portada, los materiales y los archivos partidos.
const TIPOS = { m4a: "audio/mp4", mp3: "audio/mpeg", mp4: "video/mp4", webp: "image/webp", png: "image/png", jpg: "image/jpeg", svg: "image/svg+xml", json: "application/json", pdf: "application/pdf" };
async function material(req, env, ruta) {
  const tipo = TIPOS[ruta.split(".").pop()];
  if (!env.MATERIALES || !tipo) return null;
  // el iPhone pide los audios por trozos (Range) y no los reproduce si no se le responde así
  const rango = /^bytes=(\d+-\d*|-\d+)$/.test(req.headers.get("range") || "");
  let o;
  try { o = req.method === "HEAD" ? await env.MATERIALES.head(ruta) : await env.MATERIALES.get(ruta, rango ? { range: req.headers } : {}); }
  catch (e) { if (!rango) throw e; return new Response(null, { status: 416 }); } // un trozo fuera del archivo
  if (!o) return null;
  // el nombre cambia con el contenido, así que se guarda un año; la dirección vieja también puede pedirlo
  const headers = { "content-type": tipo, "cache-control": "public, max-age=31536000, immutable", "access-control-allow-origin": "*", "accept-ranges": "bytes", etag: o.httpEtag };
  if (req.method === "HEAD") return new Response(null, { headers: { ...headers, "content-length": String(o.size) } });
  if (!rango) return new Response(o.body, { headers: { ...headers, "content-length": String(o.size) } });
  const { suffix, offset = Math.max(0, o.size - suffix), length = o.size - offset } = o.range, n = Math.min(length, o.size - offset);
  return new Response(o.body, { status: 206, headers: { ...headers, "content-length": String(n), "content-range": `bytes ${offset}-${offset + n - 1}/${o.size}` } });
}
export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url), pide = p => env.ASSETS.fetch(new Request(new URL(p, url), { method: "GET" }));
    // con html_handling "none" la raíz no encuentra index.html sola (ver wrangler.jsonc)
    if (url.pathname === "/") { url.pathname = "/index.html"; return env.ASSETS.fetch(new Request(url, req)); }
    if (req.method !== "GET" && req.method !== "HEAD") return env.ASSETS.fetch(req);
    // lo pesado (lecciones, voces, materiales) vive en MATERIALES (R2), no en GitHub: lo sube nube/subir.sh con la misma ruta que pide la app
    const m = await material(req, env, decodeURIComponent(url.pathname.slice(1)));
    if (m) return m;
    // lo que pasa de 25 MiB (el modelo de Dora) está en partes: se entrega entero, con su tamaño para la barra de descarga
    const info = await pide(url.pathname + ".partes.json");
    if (!info.ok) return new Response("No existe", { status: 404, headers: { "cache-control": "no-store" } });
    const { total, partes } = await info.json();
    const headers = { "content-type": "application/octet-stream", "content-length": String(total), "cache-control": "no-cache" };
    if (req.method === "HEAD") return new Response(null, { headers });
    const { readable, writable } = new FixedLengthStream(total);
    ctx.waitUntil((async () => {
      try {
        for (let i = 0; i < partes; i++) {
          const r = await pide(`${url.pathname}.parte-${String(i).padStart(2, "0")}`);
          if (!r.ok) throw new Error("falta una parte");
          await r.body.pipeTo(writable, { preventClose: true, preventAbort: true });
        }
        await writable.close();
      } catch (e) { await writable.abort(e).catch(() => {}); } // la app ve la descarga incompleta y la repite
    })());
    return new Response(readable, { headers });
  }
};
