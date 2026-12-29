# Mudanza a Cloudflare

Estado: **preparada, sin ejecutar** (29-dic-2026). Se hace con Sergio, después de entregar el plan de estudio y la sección Estudiar.

## Cómo queda
- **La app** (unos 11 MB, 50 archivos) se publica como archivos de un Worker llamado `ajedrez`.
- **El audio grande** (`voz/dora`, `voz/kokoro`, `voz/lecciones`) va a un depósito R2 llamado `ajedrez-audio`.
  El Worker lo entrega por la misma dirección de la app, así que la app no cambia ninguna ruta.
- **GitHub** sigue guardando el código. La dirección vieja sigue funcionando como respaldo.

| Límite (consultado el 29-dic-2026) | Tope | Hoy |
|---|---|---|
| Tamaño de un archivo de la app | 25 MiB | El modelo de Dora pesa 88 MiB: por eso va a R2 |
| Archivos de la app, plan gratis | 20.000 | 50 (con el audio serían 6.000) |
| Peticiones al Worker, plan gratis | 100.000 al día | Solo cuentan la portada y el audio; el resto es gratis y sin tope |
| R2 gratis | 10 GB | 0,24 GB; las lecciones suman cerca de 1 MB al día |
| R2 gratis, operaciones al mes | 1 millón de escrituras, 10 millones de lecturas | 6.000 escrituras, una sola vez |

R2 se activa con un registro de compra en el panel; lo que pase de lo gratis se cobra. La dirección `r2.dev` es solo
para pruebas (tiene freno de velocidad): no se usa.

Fuentes: [límites de Workers](https://developers.cloudflare.com/workers/platform/limits/),
[costo de los archivos](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/),
[precios de R2](https://developers.cloudflare.com/r2/pricing/),
[límites de R2](https://developers.cloudflare.com/r2/platform/limits/),
[R2 público](https://developers.cloudflare.com/r2/buckets/public-buckets/),
[límites de GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits).

## Antes del día
- [ ] Los PR pendientes están unidos, y el audio de las lecciones está en `voz/lecciones/`.
- [ ] Decidido: la cuenta de Cloudflare y la dirección definitiva. **La dirección se elige una sola vez**: el progreso
      queda atado a ella, y cambiarla después obliga a repetir el paso 5.
- [ ] R2 activo en esa cuenta (lo hace Sergio).
- [ ] Una llave de API con permiso de edición en Workers Scripts y Workers R2 Storage. Sergio la guarda en los secretos
      del entorno, nunca en el chat ni en el repositorio. El entorno debe permitir `api.cloudflare.com`.

## El día de la mudanza
1. **Crear el depósito:** `npx wrangler@4 r2 bucket create ajedrez-audio`
2. **Subir el audio:** `node nube/subir-audio.mjs`. Son unos 6.000 archivos; Cloudflare admite 1.200 llamadas cada
   5 minutos, así que toma cerca de media hora. Se puede cortar y repetir: sigue donde iba, no borra nada y al final
   comprueba que todo coincida.
3. **Publicar la app:** `npx wrangler@4 deploy`. Si se usa dominio propio, agregar antes en `wrangler.jsonc`
   `"routes": [{ "pattern": "ajedrez.midominio.com", "custom_domain": true }]` y poner `workers_dev` en `false`.
4. **Probar la dirección nueva** antes de avisar: abre, `version.txt` coincide, suena Dora en una videoclase, se descarga
   la voz Dora completa, corre el análisis y vuelve a abrir en modo avión.
5. **Pasar el progreso.** Se enciende el aviso con `sh nube/activar-aviso.sh https://direccion-nueva/`, se une a `main` y
   queda en las dos direcciones. En **cada** equipo donde Sergio juega:
   1. En la app vieja, abierta desde su ícono: **Guardar copia** (en el iPhone, en Archivos).
   2. Abrir la nueva en Safari, Compartir, **Agregar a pantalla de inicio**.
   3. Abrir la nueva **desde el ícono**, tocar **Traer mi progreso** y elegir el archivo.
   4. Comprobar nivel, racha, partidas guardadas y Mi progreso. Recién entonces borrar el ícono viejo.
6. **Conectar GitHub con Cloudflare** (Workers Builds, rama `main`, comando `npx wrangler@4 deploy`), para que unir un
   cambio lo publique, como hoy. El plan gratis da 3.000 minutos al mes.
7. Cambiar la dirección en `README.md` y en la sección 0 de `DISENO.md`, y anotar la fecha aquí.

## Qué pasa con lo guardado en el teléfono
- El navegador guarda por dirección: **la app nueva empieza vacía**. En el iPhone, además, la app del ícono no comparte
  lo guardado con Safari; por eso la copia se trae desde el ícono nuevo.
- La copia lleva todas las claves `ajedrez-…`: nivel, racha, partidas y posiciones guardadas, partidas analizadas
  recientes, errores, repaso, repertorio, ajustes. No lleva el último análisis abierto, la reserva de ejercicios ni los
  cálculos del motor: se rehacen solos.
- Las voces descargadas no se copian: hay que volver a bajarlas (Dora, unos 120 MB; mejor con wifi).
- La app vieja **no salta sola** a la nueva: si lo hiciera, ya no se podría sacar el progreso.

## Volver atrás
- **Una versión salió mal:** `npx wrangler@4 rollback`. Los teléfonos vuelven solos, porque la app compara la versión.
  Después se corrige en `main`.
- **Cloudflare no convence:** la dirección de GitHub sigue viva. Se apaga el aviso con `sh nube/activar-aviso.sh ""`, se
  guarda la copia en la app nueva y se recupera en la vieja (Ejercicios, Tu nivel, Recuperar).
- **Por eso, durante 30 días** no se borra nada: ni el ícono viejo sin comprobar, ni GitHub Pages, ni el audio del
  repositorio. Las lecciones que nazcan después de la mudanza solo estarán en R2; para volver habría que bajarlas.

## Qué se probó (en un simulador de Cloudflare, sin cuenta)
La app abre y vuelve a abrir sin internet; el audio sale de R2, también por partes como lo pide el iPhone; el progreso pasa
de una dirección a la otra sin diferencias. `subir-audio.mjs` se probó contra una imitación de la API, no contra la real.
**Falta probar en un iPhone de verdad.**
