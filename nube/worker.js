// Cloudflare sirve solo los archivos de dist/. Aquí llega lo que no encuentra: la portada y los archivos partidos.
export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url), pide = p => env.ASSETS.fetch(new Request(new URL(p, url), { method: "GET" }));
    // con html_handling "none" la raíz no encuentra index.html sola (ver wrangler.jsonc)
    if (url.pathname === "/") { url.pathname = "/index.html"; return env.ASSETS.fetch(new Request(url, req)); }
    if (req.method !== "GET" && req.method !== "HEAD") return env.ASSETS.fetch(req);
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
