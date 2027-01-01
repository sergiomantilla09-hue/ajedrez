// Aviso de la mudanza. No hace nada hasta que nube/activar-aviso.sh ponga la dirección nueva y lo enganche en index.html.
// En la dirección vieja ayuda a guardar la copia del progreso; en la nueva, a traerla. Usa la copia de progreso de la app (window.__copia).
// No redirige sola: en la dirección vieja está el progreso, y si la app saltara a la nueva no se podría sacar.
(() => {
  const NUEVA = "https://ajedrez.sergiomantilla09.workers.dev/";
  if (!NUEVA) return;
  const vieja = location.hostname.endsWith(".github.io"), nueva = location.origin === new URL(NUEVA).origin;
  if (!vieja && !nueva) return;
  const leer = k => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const hayProgreso = ["ajedrez-progreso", "ajedrez-pz-hist", "ajedrez-lineas", "ajedrez-resueltos"].some(k => (leer(k) || "[]").length > 2);
  if (nueva && (hayProgreso || leer("mudanza-lista"))) return; // esta clave no entra en la copia del progreso
  const instalada = matchMedia("(display-mode:standalone)").matches || navigator.standalone;
  const enIphone = /iPhone|iPad/.test(navigator.userAgent);
  addEventListener("load", () => setTimeout(() => {
    const d = document.createElement("div");
    d.id = "mudanza"; d.setAttribute("role", "dialog"); d.setAttribute("aria-label", "Mudanza de la app");
    d.style.cssText = "position:fixed;left:12px;right:12px;bottom:calc(env(safe-area-inset-bottom) + 12px);max-width:460px;margin:auto;z-index:210;padding:16px;border-radius:18px;background:var(--panel);color:var(--ink);border:1px solid var(--line);box-shadow:0 12px 40px rgba(0,0,0,.35);font-size:15px;line-height:1.4";
    const boton = (id, t) => `<button class="btn" id="${id}" style="font-size:14px;padding:0 6px">${t}</button>`;
    d.innerHTML = vieja
      ? `<b>La app se mudó</b><p style="margin:6px 0 12px">1. Entra en «Tu cuenta» con tu correo y, por si acaso, guarda la copia.<br>2. Abre la app nueva y agrégala al inicio.<br>3. Ábrela desde su ícono y entra con el mismo correo.<br>No borres este ícono hasta ver tu progreso allá.</p><div class="row">${boton("mdGuardar", "Guardar copia")}${boton("mdAbrir", "Abrir la nueva")}${boton("mdNo", "Ahora no")}</div>`
      : enIphone && !instalada
        ? `<b>Primero, agrégala al inicio</b><p style="margin:6px 0 12px">Toca Compartir y luego «Agregar a pantalla de inicio». Ábrela desde el ícono y ahí traes tu progreso.</p><div class="row">${boton("mdNo", "Entendido")}</div>`
        : `<b>¿Vienes de la app anterior?</b><p style="margin:6px 0 12px">Entra en «Tu cuenta» con el mismo correo, o elige aquí el archivo «Ajedrez-progreso» que guardaste allá.</p><div class="row">${boton("mdTraer", "Traer mi progreso")}${boton("mdCero", "Empezar sin él")}</div><input type="file" id="mdArchivo" hidden>`;
    document.body.appendChild(d);
    d.addEventListener("click", e => {
      const id = e.target.closest("button")?.id;
      if (id === "mdGuardar") __copia.guardar();
      if (id === "mdAbrir") window.open(NUEVA, "_blank");
      if (id === "mdTraer") d.querySelector("#mdArchivo").click();
      if (id === "mdCero") { try { localStorage.setItem("mudanza-lista", "1"); } catch (e) {} }
      if (id === "mdNo" || id === "mdCero") d.remove();
    });
    d.querySelector("#mdArchivo")?.addEventListener("change", e => { const f = e.target.files[0]; e.target.value = ""; if (f) __copia.traer(f); });
  }, 800));
})();
