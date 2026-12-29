// Cloudflare sirve solo los archivos de dist/. Aquí llega lo que no está ahí: la raíz y el audio grande, que vive en R2.
// Sale por la misma dirección de la app, así que la app sigue usando rutas relativas (voz/dora/…).
const AUDIO = /^\/(voz\/(?:dora|kokoro|lecciones)\/[\w./-]+)$/; // igual que nube/audio.txt
const TIPOS = { mp3: "audio/mpeg", m4a: "audio/mp4", wav: "audio/wav", json: "application/json", mjs: "text/javascript", js: "text/javascript", wasm: "application/wasm" };
export default {
  async fetch(req, env) {
    const url = new URL(req.url), m = AUDIO.exec(url.pathname);
    // con html_handling "none" la raíz no encuentra index.html sola (ver wrangler.jsonc)
    if (url.pathname === "/") { url.pathname = "/index.html"; return env.ASSETS.fetch(new Request(url, req)); }
    if (!m) return env.ASSETS.fetch(req);
    if (req.method !== "GET" && req.method !== "HEAD") return new Response("Método no permitido", { status: 405, headers: { allow: "GET, HEAD" } });
    const clave = m[1], ext = clave.split(".").pop();
    let o;
    try {
      o = req.method === "HEAD" ? await env.AUDIO.head(clave) : await env.AUDIO.get(clave, { range: req.headers, onlyIf: req.headers });
    } catch (e) { return new Response("Rango no válido", { status: 416 }); }
    if (!o) return new Response("No existe", { status: 404, headers: { "cache-control": "no-store" } });
    const h = new Headers({ etag: o.httpEtag, "accept-ranges": "bytes", "content-type": TIPOS[ext] || "application/octet-stream",
      // los audios (mp3, m4a) llevan el resumen del contenido en el nombre: no cambian nunca. Índices y modelos se vuelven a comprobar.
      "cache-control": ext === "mp3" || ext === "m4a" ? "public, max-age=31536000, immutable" : "no-cache" });
    if (req.method === "HEAD") { h.set("content-length", o.size); return new Response(null, { headers: h }); }
    if (!o.body) return new Response(null, { status: 304, headers: h });
    if (req.headers.has("range") && o.range) {
      const de = o.range.suffix != null ? Math.max(0, o.size - o.range.suffix) : o.range.offset || 0;
      const n = o.range.suffix != null ? o.size - de : Math.min(o.range.length ?? o.size - de, o.size - de);
      h.set("content-range", `bytes ${de}-${de + n - 1}/${o.size}`); h.set("content-length", n); return new Response(o.body, { status: 206, headers: h });
    }
    h.set("content-length", o.size); // la app lo usa para la barra de descarga y para saber si llegó completo
    return new Response(o.body, { headers: h });
  }
};
