# Mudanza a Cloudflare

Estado: **publicada el 31-dic-2026** en <https://ajedrez.sergiomantilla09.workers.dev/>. Falta pasar el progreso en cada equipo (paso 6) y probar en el iPhone.
Hechos: pasos 1, 2, 3, 5 y 7, y el aviso del paso 6 encendido. Probado en la cuenta real, desde un computador: abre, la versión coincide,
el modelo de Dora llega idéntico y el motor responde.

## Cómo queda
- **La app con todo su audio** se publica como archivos de un Worker llamado `ajedrez`. No usa R2 ni ningún otro servicio,
  así que esa parte no pide medio de pago.
- `nube/preparar.sh` arma la carpeta que se publica. Lo que pasa de 25 MiB (hoy solo el modelo de Dora, 88 MiB) se parte, y
  `nube/worker.js` lo entrega entero en la misma ruta. La app no cambia.
- **Los materiales pesados nuevos** van en R2, en el almacén `ajedrez-materiales`, y no en GitHub: se suben con `nube/subir.sh` y los entrega
  `nube/worker.js` en la misma ruta (DISENO.md 0.2). Sergio lo eligió el 31-dic-2026; R2 pide un medio de pago aunque no se pase de lo gratis.
  **Para encenderlo:** crear el almacén, quitar las barras de `r2_buckets` en `wrangler.jsonc`, unir y probar `subir.sh`.
- **GitHub** guarda solo el código. Unir a `main` publica en Cloudflare y también en la dirección vieja.
- El guardado de «Tu cuenta» (`nube-avances/`) es otro Worker y no se toca.

| Límite del plan gratis | Tope | Hoy (v129) |
|---|---|---|
| Tamaño de un archivo | 25 MiB | El modelo de Dora va en 5 partes |
| Archivos | 20.000 | 6.373 |
| Peticiones a los archivos | Gratis y sin tope | |
| Peticiones al código del Worker | 100.000 al día | Solo la portada, el modelo de Dora y lo que no existe |
| Almacén de materiales (R2) | 10 GB | Sin encender |
| Minutos de publicación | 3.000 al mes, 20 por vez | Falta medir |

Fuentes: [límites](https://developers.cloudflare.com/workers/platform/limits/),
[costo de los archivos](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/),
[minutos](https://developers.cloudflare.com/workers/ci-cd/builds/limits-and-pricing/),
[conectar GitHub](https://developers.cloudflare.com/workers/ci-cd/builds/).

## Pasos
1. **Publicar antes «Tu cuenta»** (PR 37), para que el avance pase con el correo.
2. **Unir el PR 7.** No cambia la app.
3. **Conectar GitHub con Cloudflare:** Workers & Pages, Create application, GitHub, repositorio `ajedrez`. Nombre `ajedrez`,
   rama `main`, sin comando de construcción, comando de publicación `npx wrangler@4 deploy`, sin publicar otras ramas.
   Dar acceso solo a este repositorio.
4. **Probar la dirección nueva** antes de avisar: abre, `version.txt` coincide, suena Dora en una videoclase, suenan las
   muestras de voces en el iPhone, se descarga Dora completa, corre el análisis y abre en modo avión.
5. **Google:** agregar `https://direccion-nueva/entrar.html` al cliente de «Tu cuenta», sin quitar la vieja.
6. **Pasar el progreso en cada equipo.** Se enciende el aviso con `sh nube/activar-aviso.sh https://direccion-nueva/` y se une.
   1. En la app vieja: entrar en «Tu cuenta» y, por si acaso, **Guardar copia**.
   2. Abrir la nueva en Safari, Compartir, **Agregar a pantalla de inicio**, y abrirla **desde el ícono**.
   3. Entrar con el mismo correo, o tocar **Traer mi progreso** y elegir la copia.
   4. Comprobar nivel, racha, partidas guardadas y Mi progreso. Recién entonces borrar el ícono viejo.
7. Cambiar la dirección en `README.md` y en la sección 0 de `DISENO.md`, y anotar la fecha aquí.

## Qué pasa con lo guardado en el teléfono
- El navegador guarda por dirección: **la app nueva empieza vacía**. En el iPhone, además, la app del ícono no comparte lo
  guardado con Safari; por eso el progreso se trae desde el ícono nuevo.
- La copia lleva las claves `ajedrez-…`. No lleva el último análisis abierto, la reserva de ejercicios ni los cálculos del
  motor: se rehacen solos.
- Las voces descargadas no se copian: hay que bajarlas otra vez (Dora, unos 120 MB; mejor con wifi).
- La app vieja **no salta sola** a la nueva: si lo hiciera, ya no se podría sacar el progreso.

## Volver atrás
- **Una versión salió mal:** en Cloudflare, Deployments, Rollback (o `npx wrangler@4 rollback`). Los teléfonos vuelven solos,
  porque la app compara la versión. Después se corrige en `main`.
- **Cloudflare no convence:** la dirección de GitHub sigue viva y al día. Se apaga el aviso con `sh nube/activar-aviso.sh ""` y
  se vuelve a la vieja con el mismo correo o con la copia.
- **Durante 30 días no se borra nada:** ni GitHub Pages ni el ícono viejo sin comprobar.
- GitHub Pages admite 1 GB por sitio: cuando la app se acerque, se deja de publicar allá.

## Qué se probó (en un simulador de Cloudflare, sin cuenta)
La app abre; el modelo de Dora, unido de sus partes, es idéntico al original; el progreso pasa de una dirección a la otra sin
diferencias y la app reabre sin internet (estas dos, con la v82). **Falta probar en la cuenta real y en un iPhone.**
