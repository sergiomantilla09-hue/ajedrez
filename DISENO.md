# Reto 2200: hoja de ruta

Este documento es la referencia de cómo debe verse y comportarse la app.

**Cómo se usa:** cada vez que Sergio pide un cambio o encuentra un error:
1. Se escribe la regla en la sección que le corresponde (no al final ni suelta).
2. Si fue un error, se anota en "Errores aprendidos" con su causa.
3. Se agrega una línea al "Registro de cambios".
4. Antes de publicar se recorre la "Lista de comprobación" (sección 6).

Así no hace falta volver a revisar todas las pantallas a mano: las reglas dicen qué mirar.

---

## El nombre: «Reto 2200» (regla de Sergio, 1-ene-2027)
- El juego se llama **Reto 2200**. Así sale en la pestaña, bajo el ícono del teléfono, en el inicio (sobre la lección), en la entrada con Google, en la página de
  privacidad, en las partidas que se guardan (PGN) y en el archivo de la copia del progreso. «Ajedrez» a secas queda solo para hablar del juego de ajedrez.
- **No cambian los nombres técnicos**: la dirección, el repositorio, `start_url`, el almacén, las claves `ajedrez-…` y la marca `app:"ajedrez-progreso"` de las copias.
  Cambiarlos borraría el avance o dejaría sin servir las copias viejas.
- «Reto» a secas sigue siendo la práctica de cada escaque; el nombre del juego se escribe siempre completo, con el número.

## 0. Publicar: que el cambio llegue al teléfono

- **Cada cambio se publica con `./publicar.sh`**: sube el número de versión a la vez en
  `sw.js` (CACHE), `index.html` (APPV) y `version.txt`. Sin eso el teléfono no se entera.
- La app **revisa sola si hay versión nueva** al abrirse, al volver a ella y cada 5 min
  (`version.txt` sin caché). Si la hay: en el inicio se actualiza sola; en otra pantalla sale
  la barra "Hay una versión nueva · Toca para actualizar".
- El service worker pide la página **sin la caché del navegador** (GitHub Pages la guarda 10
  min y antes llegaba la versión vieja aunque ya estuviera subida la nueva).
- **Los datos y los programas se piden siempre con la versión** (`DV("archivo.json")`, `src="x.js?v=N"`; `publicar.sh` la sube). El 1-ene-2027 a Sergio no le
  salió «Castiga errores» aunque estaba publicada: la página nueva se abría con la lista de videoclases guardada de la versión anterior, y como la página ya
  decía 140 tampoco avisaba. Un archivo nuevo de datos se pide con `DV`. Lo comprueba `pruebas/actualiza.py`.
- **Solo un número cuenta como versión nueva**, y sin internet lo que no está guardado falla (`sw.js`): solo las páginas caen en `index.html`. Lo comprueba `pruebas/sin-internet.mjs`.
- Después de subir, **se comprueba en la dirección pública** que `version.txt` ya diga el
  número nuevo; recién ahí se avisa que está listo.

### 0.1 La app vive en Cloudflare (desde el 31-dic-2026)
**La dirección oficial es <https://ajedrez.sergiomantilla09.workers.dev/>.** Todo lo que se actualiza debe quedar ahí, se comprueba ahí
y es la única que se le da a Sergio. La de GitHub Pages queda de respaldo hasta que Sergio confirme que pasó su progreso (mínimo hasta el
30-ene-2027): no se anuncia ni se prueba en ella, y no se apaga sin su permiso. El plan y la vuelta atrás están en `nube/MUDANZA.md`.
- **Un archivo puede pasar de 25 MiB solo si la app lo pide entero con `fetch`**: `nube/preparar.sh` lo parte y
  `nube/worker.js` lo une. Un audio o video que se reproduce directo no puede pasar de ese tope.
- **Lo que solo sirve para construir la app no se publica**: una carpeta nueva de herramientas se agrega a la lista de
  `nube/preparar.sh`. En total caben 20.000 archivos.
- **Rutas siempre relativas** (`voz/dora/…`), nunca con el dominio escrito: la app debe abrir igual en cualquier dirección.
  Única excepción: `OFICIAL` en `animadas/motor.js`, para que la dirección vieja encuentre las videoclases nuevas.
- **Un audio no cambia de contenido con el mismo nombre**: el nombre lleva el resumen del contenido, porque el teléfono
  lo guarda y no lo vuelve a pedir. Si cambia la frase, cambia el nombre.
- **Lo que guarda la app empieza por `ajedrez-`**. Con otro nombre no entra en la copia del progreso y se perdería al mudar.
- **La dirección no se cambia sin pasar antes el progreso** (copia en la vieja, recuperar en la nueva) y la vieja no
  redirige sola. El ícono viejo se borra solo después de ver el progreso en la nueva.
- **Ninguna llave en el repositorio ni en el chat**: van en los secretos del entorno.

Publicar una versión es:
1. `./publicar.sh`, como siempre.
2. Unir a `main`: Cloudflare publica solo. `nube/preparar.sh` se detiene si algo pasa de los límites, si la versión no
   coincide o si quedó un archivo sin agregar a git.
3. Comprobar `version.txt` en la dirección oficial. Si salió mal: `npx wrangler@4 rollback`.

### 0.2 GitHub, solo lo mínimo; lo pesado va en Cloudflare (regla de Sergio, 31-dic-2026)
- **A GitHub va solo el código**: programa, reglas, guiones, listas y dibujos livianos. **Todo audio, video, imagen o documento nuevo
  de más de 200 KB, y toda tanda de archivos que sume más de 1 MB, va a R2, el almacén de Cloudflare** (`ajedrez-materiales`).
- **Cómo se guarda**: `sh nube/subir.sh voz/lecciones/tema-resumen.m4a` antes del commit. Lo sube, lo baja, comprueba que quedó idéntico,
  lo anota en `materiales.txt` (ese sí va a GitHub) y lo saca de git. La app lo pide con la misma ruta de siempre.
- **Si `subir.sh` no tiene acceso** (falta la llave en el entorno), el archivo va a GitHub como antes, para no frenar la publicación, y se avisa.
- **El nombre lleva el resumen del contenido** y nunca se reusa: el teléfono lo guarda un año.
- **Topes**: 10 GB gratis, unas 1.800 videoclases; las descargas no se cobran. `subir.sh` se detiene antes de pasarlos, porque desde ahí
  se paga (cerca de 0,015 dólares al mes por GB) y eso lo decide Sergio. **Al llegar a 7 GB se le avisa con urgencia** (lo pidió él):
  `subir.sh` lo grita y quien esté subiendo se lo dice en el chat ese mismo momento. Por eso nada entra al almacén por otro camino. Cada archivo, hasta 25 MiB.
- **Materiales de trabajo** (tomas de voz, borradores, originales): en los archivos del proyecto, no en GitHub ni en el almacén.
- Lo pesado que ya estaba (Dora, su modelo y las tres primeras videoclases, unos 250 MB) sigue en GitHub. Sacarlo, o reescribir la historia
  para que pese menos, solo con permiso de Sergio.

### 0.3 Quién hace qué: Claude y Codex (regla de Sergio, 1-ene-2027)
Codex está para lo que hace mejor o más rápido, o para no gastar cupo de Claude sin necesidad. Antes de empezar una tarea se mira esta tabla.

| Tarea | La hace | La revisa |
|---|---|---|
| Ilustraciones y escenas | Codex | Claude |
| Buscar fallos en el código antes de publicar | Codex | Claude comprueba cada hallazgo |
| Arreglos cerrados y trabajo repetitivo, con una prueba que diga si quedó bien | Codex, en copia aparte | Claude |
| Plan, guiones, explicaciones de ajedrez, voz y estas reglas | Claude | Sergio |
| Unir las piezas y preparar la publicación | Claude | Sergio decide |

- **Lo corto lo hace quien ya está en eso**: si explicar el encargo cuesta más que hacerlo, no se pasa.
- **Nadie repite el trabajo del otro.** Un encargo lleva qué se quiere, qué archivos toca y cómo se comprueba. Si Codex falla dos veces en lo mismo, lo toma Claude.
- **Cupo de Codex**: se mira antes y después de cada encargo. Al llegar al 80 % de la semana se le avisa a Sergio. No se compran créditos. Cada imagen de más se pregunta.
- **La tabla se corrige con lo que se mida.** Hasta hoy solo se ha probado con una imagen (3 minutos, 2 % del cupo de 5 horas); lo demás es el reparto de partida.
- **Tableros en dibujos**: h1 es blanca y hay 8 por 8 casillas. Se cuentan las columnas y se mira la esquina ampliada antes de mostrar la imagen. Si la posición importa, va el tablero real, no el dibujado.

## 1. Pantallas: celular y computador

### 1.1 Nada se desliza y nada queda escondido
- Ninguna pantalla obliga a deslizar. Si algo no cabe: se compacta, se pasa a iconos, se
  reparte en pestañas o se pagina (‹ 1/3 ›). Única excepción: la planilla, que corre de lado
  en su propia franja, la franja de niveles de Estudiar, que corre de lado, y sus lecciones, que bajan (5.4p).
- **Ningún botón queda cortado abajo.** Una pantalla puede "no deslizar" y aun así esconder
  botones: la auditoría lo revisa con las opciones que más ocupan (p. ej. Jugar contra la
  máquina, que agrega el selector de nivel).
- **Prioridad: el tablero ocupa el ancho del teléfono.** Lo demás (planilla, paneles, botones)
  se compacta a su alrededor; nunca se achica el tablero para hacer espacio.
- Excepción: en Safari con sus barras (pantallas de menos de ~700 px de alto) lo que está debajo
  del tablero puede deslizar dentro de su franja. Con la app instalada (icono en la pantalla de
  inicio) todo cabe sin deslizar.
- **Cómo se hace caber un texto largo:** se compacta por pasos (`cabe()` en index.html). Si ni así
  entra, la pantalla se reparte en pestañas o se pagina. Nunca se deja deslizando.
- **Una hoja nunca desliza ni esconde nada, en ninguna medida** (salvo las lecciones de Estudiar), tampoco en Safari con sus barras. Listas largas:
  por páginas con `pgGrid()` (también las de los videos, con `vcLista()`, que abre en la página de lo que sigue).
  Hojas con varios temas: en pestañas. Mi progreso tiene cuatro: Estudio, Errores, Aperturas y Repertorio.
- Con la voz encendida, en el teléfono se guarda el selector de nivel para que todo quepa; al apagarla vuelve.
- Medidas de prueba: **390×674, el iPhone de Sergio dentro de Chrome** (así la usa a veces; desde la v137), iPhone **390×844** con sus bordes reales (47 px arriba, 34 abajo), 375×812,
  430×932, 375×667 y computador 1440×900, **siempre en claro y en oscuro**.
  `auditoria-pantallas.py` hace unas 130 revisiones en cada una; todas deben salir `OK`. Corre sola en
  GitHub con cada cambio (`.github/workflows/pantallas.yml`). Los detalles de diseño que ya se conocían
  están en `PENDIENTES`, dentro del archivo: se muestran siempre y se borran de ahí al arreglarlos.
- **Pantalla o ventana nueva = se agrega a la auditoría en el mismo cambio.** Si no está ahí, no
  está revisada.

### 1.2 Celular
- Textos que no se corten (nombres, etiquetas, anillos), nada encimado (leyendas sobre
  gráficas), sin elementos sueltos que no digan nada (p. ej. una barra con un solo dato).
- El modo compacto se activa en pantallas de hasta 820 px de alto (cubre los iPhone con la
  app instalada).
- **Lo que se usa va primero, lo que se configura va aparte.** Debajo del tablero van el
  estado ("Juegan blancas…") y los botones de acción; las opciones que se cambian poco (fuente
  y tema de los ejercicios, etc.) van en un botón ⚙ que abre una hoja. Ejemplo: Ejercicios.
- **Un botón que ya no sirve deja su lugar.** Al resolver un ejercicio, Pista y Solución
  desaparecen y en su sitio queda Explícamelo, en la misma fila que Siguiente y Analizar:
  Siguiente siempre se ve sin deslizar.

### 1.3 Computador: se aprovecha todo el espacio
Nada de una columna de celular en el medio de la pantalla:
- Inicio con tarjetas grandes, cuatro por fila en dos filas (Analizar ocupa dos lugares).
- Resumen de partida en dos columnas, con la gráfica grande y los "Momentos clave".
- Listas (Aperturas, Castígalos) en hojas anchas de tres columnas.
- Pantallas sin tablero (Mi plan, Analizar) repartidas en dos columnas.
- Junto al tablero, panel más ancho y planilla completa.

### 1.4 Gráficas y figuras
- Nunca se estiran: se dibujan con el tamaño real de la pantalla. Los círculos siguen
  redondos y las letras no se ensanchan. Una partida corta se ve tan bien como una larga.
  Se prueba siempre con una partida corta (8–10 jugadas) y una larga (40+).
- El espacio que sobra se llena con información útil, no con aire.

### 1.5 Estilo general
- El tablero siempre se ve completo: tarjetas, barras de voz y explicaciones van debajo
  (celular) o al lado (computador), nunca encima.
- **La mesa** (31-dic, v139, pedido de Sergio: "toda la aplicación con esos estilos, desde el logo en adelante"): toda la app tiene la luz del inicio (1.8d).
  Detrás de cada pantalla va la misma mesa, desenfocada (`inicio/fondo-….webp`); encima, tarjetas y hojas de **cristal** con borde fino. Un solo acento, **ámbar**, para
  lo que sigue, lo activo y el avance (quién lleva el relleno y quién no: 1.5b). El tablero lleva marco de madera y las piezas luz de madera torneada (`#gw`, `#gb`).
  Todo sale de las variables de la capa "la mesa", al final de los estilos de index.html: `--acc`, `--sac`, `--pri`, `--spri`, `--hoja`, `--bor`, `--marco`, `--fondo`. Una
  pantalla nueva las usa y no escribe colores propios. El verde, el amarillo y el rojo quedan solo para calificar jugadas.
- Cada menú arranca limpio; para retomar está "Seguir donde iba". "Jugar" arranca con el
  usuario moviendo las dos piezas.
- "Sorpresa" no repite una opción hasta haberlas mostrado todas.
- Sorpresa no repite **familia** de apertura hasta haber pasado por 10 distintas (ni la que estás
  practicando), mezclando las líneas escritas y las de la base. "Videoclase al azar" y "Otra al
  azar" usan una bolsa barajada (7 de cada 10 veces, una de las videoclases con ideas).
- El botón Sorpresa (dado) **siempre está presente**: en la lista de aperturas y también mientras
  practicas una línea (en Aperturas y en Castígalos), para sacar otra línea al azar en cualquier
  momento.

### 1.5b Jerarquía: qué se ve primero (pedido de Sergio, 1-ene-2027, v151)
Pedido suyo, con la captura de un reto donde «Hacer el reto» y «Volver al estudio» se veían iguales: "el botón que más llama la atención, leyes de los colores".
Reemplaza lo anterior (principal claro, y ámbar solo en Estudiar).

**Los botones, de más a menos fuerza:**

| Papel | Cómo se ve | Cómo se hace |
|---|---|---|
| **Lo que sigue** (Hacer el reto, Siguiente, Analizar) | Relleno ámbar | `btn`, o `btn k … main` |
| Otra opción útil (Ver la videoclase, Pista) | Cristal con borde fino | `btn k k-…` |
| Salir o dejarlo (Volver, Más tarde, Cancelar) | Solo texto, sin caja | `btn k … calla` |
| Borrar, rendirse o salir de la cuenta, en la pregunta que lo confirma | Relleno rojo | `preguntar({k:"borrar"})` |

- **Una sola acción llena por pantalla.** Nunca dos. Si dudas cuál es, es la que hace avanzar a quien estudia.
- **Ninguna, si la acción está en el tablero o es elegir entre iguales**: mientras se resuelve un ejercicio, «Siguiente» va en cristal y se llena al terminarlo; las
  respuestas de una pregunta se ven todas iguales, para no dar pistas.
- Si la principal está apagada, el relleno pasa a la que sí sirve (reto cerrado: la videoclase).
- En la ficha de un reto, la principal va primero: arriba en el celular, a la izquierda y más ancha en el computador. La de salir va de última.

**Cada color dice una sola cosa:**
- **Ámbar lleno**: tócame, esto sigue. **Ámbar en borde con tinte** (`--eleg`, `--elegb`): lo elegido o dónde vas (pestaña, filtro, jugada actual, lección en curso). **Ámbar en
  letra o barra**: avance y premios.
- **Rojo**: borrar, rendirse o error. **Verde, amarillo y rojo** en las jugadas: solo su calificación. Oro, plata y bronce: solo medallas.
- Todo lo demás, en el color del texto: fuerte (`--ink`) lo que se lee, suave (`--soft`) lo que acompaña.
- El relleno de Día es `--pri` (#b8500a), un poco más oscuro que su ámbar, para que la letra blanca se lea bien.

**Lo que no se toca no parece botón**: reglas, notas y datos van sin borde, y si son texto corrido, sin caja. Los estados («Aprobada») no llevan relleno.

**El texto, en cuatro pasos**: título de la ventana; qué vas a hacer (18, negrita); cómo se hace (15); notas (13 a 13,5, suave). Lo que va junto se pega y entre grupos se
deja más aire. Una ventana con poco texto no se estira: la ficha de un reto mide 700 como máximo.

Lo revisa la auditoría en cada pantalla: falla si hay dos rellenos o si destaca un botón de salir o una pestaña.

### 1.6 Botones e íconos: un solo sistema
Referencia: la fila de Deshacer, Girar, Pista, Voz y Sonido que va debajo del tablero.
- **Íconos siempre de línea**, del mismo juego (los `<symbol id="i-…">` al comienzo de index.html).
  **Nunca emojis ni dibujos realistas** (cámara, lupa, disquete, carpeta, dado…) en botones,
  títulos, listas o avisos.
- **Un solo color** (desde la v139): ícono y nombre en el color del texto sobre cristal. Solo lo que borra o rinde va en rojo. Las clases `k-…` de la tabla se
  siguen poniendo, porque dicen qué hace el botón; el color que nombra la tabla es el de antes.
- Solo hay tres formas:
  1. *Herramienta*: solo el ícono (fila debajo del tablero, flechas).
  2. *Acción*: ícono arriba y nombre abajo (Foto, Editar, Guardar, Pista, Solución…). Si va sola a
     lo ancho, ícono a la izquierda y nombre a la derecha.
  3. *Principal*: ámbar lleno, una por pantalla, para lo que sigue (1.5b).
- **La misma acción tiene el mismo ícono y el mismo color en todas las pantallas:**

| Acción | Ícono | Clase |
|---|---|---|
| Anterior, siguiente, inicio, final, reiniciar | flechas `‹ ›` | `k-paso` azul |
| Deshacer | flecha que regresa | `k-deshacer` naranja |
| Girar el tablero | dos flechas | `k-girar` celeste |
| Volver atrás (arriba, junto al caballo) | flecha a la izquierda | `mbtn` `#bAtras` (1.12c) |
| Pista | bombillo | `k-pista` amarillo |
| Solución | ojo | `k-solucion` violeta |
| Jugar con la voz | micrófono | `k-mic` rojo |
| Sonido | parlante | `k-sonido` rosado |
| Analizar | lupa | `k-analizar` turquesa |
| Explicar con voz | audífonos | `k-explica` verde azulado |
| Voz del entrenador, reproducir | globo de voz, triángulo | `k-voz` ámbar |
| Foto | cámara | `k-foto` azul |
| Editar, corregir | lápiz | `k-editar` índigo |
| Guardar | disquete de línea | `k-guardar` verde |
| Guardadas, estudiar, aperturas | carpeta, libro | `k-estudio` café |
| Otra de la lista | lista | `k-lista` violeta |
| Sorpresa | dado de línea | `k-sorpresa` morado |
| Borrar | caneca | `k-borrar` rojo |
| Partida (reloj, PGN, rendirse) | deslizadores | `k-jugar` azul |
| Rendirse | bandera | `k-borrar` rojo |
| Copiar PGN | dos hojas | `k-lista` violeta |
| Guardar PGN en un archivo | flecha hacia abajo | `k-guardar` verde |
| Ir al inicio (y volver) | el caballo | `CAB` (1.12b) |
| Cerrar y volver al menú anterior, cancelar | equis | `k-cerrar` gris (1.12c) |

- `‹ ›` avanza una jugada; el triángulo reproduce solo. No se usan uno por otro.
- En el computador, las flechas ← y → del teclado tocan el `‹ ›` de lo que se está viendo (partida, análisis, línea guiada,
  explicación o videoclase). No hacen nada al escribir ni con una ventana encima. Las revisa el tramo `flechas`.
- Un botón nuevo se hace con `bt(id, ícono, nombre, color)` o la clase `btn k k-…`; no se inventan
  degradados ni colores sueltos.
- El texto nunca se sale de su botón.
- Preguntas (nombre al guardar, confirmar un borrado) con `preguntar()`: la ventana de la app, no la
  del navegador.
- El título de arriba dice en qué pantalla estás (Jugar, Editar, Analizar…); no se repite abajo.
- La planilla en el teléfono es siempre una franja de una línea.

---

- **El inicio tiene vida.** La mascota es un **caballo Staunton** (la pieza clásica de
  torneo), color marfil, delgado y elegante: nada de caricatura, ni ojos grandes, ni panza.
  Respira despacio. Cada pocos segundos aparece una pieza negra en otra casilla (casi siempre
  un peón; a veces un alfil o una torre); el caballo **se voltea para mirarla**, salta en L
  (arriba y al lado) y **se la come**: la pieza se aplasta y sale volando, saltan chispas y la
  casilla se ilumina. Nunca salta de espaldas. Detrás se mueven manchas de color y piezas que
  suben despacio; las medias lunas de las tarjetas se mueven, un brillo las cruza y el título
  tiene un destello. Solo se anima con transform/opacity (fluido en el iPhone), se pausa
  fuera del inicio y se apaga si el teléfono pide "reducir movimiento".
- **Sonidos de la mascota** (de acción, hechos con Web Audio + golpes de madera grabados):
  "pop" cuando aparece la pieza, un zumbido corto al voltearse, un "whoosh" que sube en el
  salto, y al caer **el aplastón**: golpe grave que cae, crujido de la pieza y golpe de
  madera pesado; luego un brillo de campanitas con las chispas. Solo suenan después del primer
  toque en la pantalla (regla del iPhone), con el Sonido encendido y en el inicio.
- El ícono de la app (icon-180/192/512.png) es el caballo 3D de la mesa (1.12b).
- La mascota no copia a nadie (ni Duolingo ni otras): es una pieza de caballo con cara.

### 1.6b Botones "a punto" (30-dic, v114)
- Pedido de Sergio: al pasar el mouse, los botones se ven **como que están a punto de activarse**; no "marcados" ni elegidos. Por eso **no
  llevan borde**: el botón toma impulso (crece apenas), se aclara y le sale un resplandor. Al pulsarlo se hunde.
- **En el celular**, lo mismo mientras el dedo está encima: se enciende, **se hunde** (pedido de Sergio, 30-dic) y al soltar vuelve y se apaga despacio. Nunca se queda pegado.
- El color es el de cada estilo: en Clásico, el de la acción; en Suave y Noche, el morado; en la videoclase, el de Clásico, Neón, Madera o Libro.
- Es **una sola regla** al final de los estilos de index.html y ya cubre todo `button`, `select`, `summary` y `[role=button]`. Un botón nuevo no
  escribe su propio `:hover`: si necesita otro color define `--hv`, y si es muy ancho, `--hve:1.01`. Algo que se toca y no es `button` lleva
  `role="button"`.
- Los apagados no responden. Con "reducir movimiento" solo cambia la luz. Lo revisa el tramo `a-punto` de la auditoría.

### 1.7 Tableros: el mismo verde en todas partes
- **Todos los tableros usan los mismos colores**: los de las variables `--lt` (claro) y `--dk`
  (oscuro). Jugar, Aperturas, Castígalos, Ejercicios, Análisis, las videoclases, las
  miniaturas, la foto y la mascota del inicio. Nunca un color de tablero escrito a mano.
- Las piezas también usan variables (`--pw`, `--pb`, `--po`…), así cada estilo las cambia
  todas de una vez.

### 1.8 Estilos de la app (botón "Estilo" en el inicio, y también en el menú +)
- **Desde la v139 son las tres horas de la misma mesa: Tarde** (clásico; fondo #10150d, ámbar #ffbe6e), **Día** (suave; cristal claro, naranja quemado #c75a0c) y **Noche**
  (noche; azul #080b18, ámbar claro #ffd08a). Por dentro conservan su nombre (`clasico`, `suave`, `noche`) para no perder lo elegido. El relieve y el morado de antes se retiraron:
  lo que sigue sobre ellos, aquí y en 1.8b, es historia.
- **Clásico** (antes): el verde de siempre.
- En Suave las piezas llevan **contorno oscuro y nítido** (#24221f): el gris claro de antes se
  veía borroso sobre el tablero.
- **Suave** (el del video de referencia, estilo "soft UI"): todo en un gris casi blanco
  (#d8d6d3, gris cálido tomado del video; tarjetas #d3d1ce). Tarjetas y botones **salen de la superficie** con dos sombras suaves (luz
  arriba-izquierda, sombra abajo-derecha) y **se hunden al tocarlos**. Íconos gris grafito;
  **un solo acento morado** (#6c5ce7) para lo activo. Tablero en grises cálidos (#e6e4e1 /
  #b9b5b0), piezas blancas con borde gris y negras en grafito. El inicio, las hojas, las
  videoclases y la mascota siguen el mismo estilo.
- Los colores salen medidos del video de referencia (no inventados): fondo #d8d6d3, superficie
  #d3d1ce, texto #2f2e2c, sombras #b3afa9 y luces #f3f1ee.
- **El botón para cambiarlo está en la pantalla principal**, arriba a la derecha, junto al +. En el teléfono parado es solo
  el círculo con el ojo; con más ancho dice "Estilo clásico" / "Estilo suave". También está en el menú +.
- El estilo cambia **toda** la app, no solo el tablero, y se guarda.

### 1.8c Tu cuenta y el menú + en el inicio (pedido de Sergio, 31-dic, v135)
- **El nombre de la cuenta se ve en la pantalla principal**, junto al caballo: su inicial y lo que va antes de la @. Sin entrar dice
  "Entrar". Tocarlo abre "Tu cuenta" y la equis vuelve al inicio. Lo pinta `nbNombre()`, que corre cada vez que cambia la sesión.
- **El + del inicio abre el mismo menú del tablero** (no una copia). Desde ahí cada sección se abre igual que con su tarjeta, "Inicio" solo
  lo cierra, y tocar fuera o Esc también.

### 1.8d El inicio: la mesa de juego (31-dic, v138)
- Pedido de Sergio: que no se vea «muy de IA» ni plástica. Mandó un video de referencia y aclaró que era un ejemplo: **la app es de ajedrez**, así que el fondo es
  ajedrez, no un paisaje. Del video se toman las ideas: una sola nota protagonista, tarjetas de cristal sobre una escena, nada aparece de golpe y el avance se ve.
- **La escena es propia**, hecha en 3D con `inicio/construir.py` (Blender): un tablero con los colores de la app y las piezas negras al fondo. Tres luces, una por
  estilo: tarde (clásico), día (suave) y noche. Dos encuadres: teléfono y ancho (desde 700 px).
- **El caballo es tu avance**: 11 saltos legales, uno por nivel, y el último cae en la casilla del rey. La casilla en que estás va llena, las ganadas quedan
  encendidas, la siguiente con borde, y el arco se llena con lo que llevas del nivel. Las casillas salen de la cámara (`MESA` en index.html, con `puntos=`): si se
  cambia la cámara, se vuelven a sacar.
- **Jerarquía**: arriba, el nombre del juego en letra pequeña y la lección; en la tarjeta, el anillo con el porcentaje del nivel y sus partes (la que sigue, en ámbar lleno); abajo, las ocho entradas,
  todas iguales, con ícono de línea de un solo color. Aquí no va un color por botón: esa regla (1.6) sigue en el resto de la app.
- Nada de degradados decorativos, brillos que pasan, círculos en las esquinas ni piezas flotando.
- Al abrir, el caballo salta, el anillo crece y el número corre, una vez. Con "reducir movimiento" aparece en su sitio.

### 1.10 Pantalla siempre encendida
- Mientras la app está abierta, el teléfono **no apaga la pantalla** (Screen Wake Lock; en el iPhone
  funciona en la app instalada desde iOS 18.4). Se vuelve a pedir al regresar a la app y con cada
  toque, porque el sistema lo suelta al salir.
- Menú + → **"Pantalla: siempre encendida / se apaga sola"** para cambiarlo; se guarda. Si el
  teléfono no lo permite, el botón lo dice.

### 1.8b Estilo "noche" (modelo: video de app de casa inteligente que mandó Sergio, 27-dic)
- Tercer estilo, solo como modelo visual: el mismo relieve suave, pero **oscuro** (fondo #20222b,
  paneles #272a35, texto #e3e4f4) con **acento violeta** (#8b6cff, con brillo en lo activo) y un
  resplandor violeta arriba a la izquierda. Tablero gris azulado (#696d83 / #3c3f4f).
- El botón de estilo (inicio y menú +) ahora rota: clásico → suave → noche. Se guarda y se aplica
  antes de pintar la página.

### 1.11 Piezas que se mueven como en un videojuego (28-dic)
- Toda jugada (tablero principal y videos) se anima con cadencia: la pieza **se agacha** un poco,
  **se levanta** (crece ×1,2 con sombra), **viaja** con aceleración suave y **aterriza** con un
  pequeño rebote. Duración 0,33–0,62 s según la distancia (en los videos, según la velocidad).
- **El caballo salta en L**: primero el tramo de 2 casillas y luego el de 1, nunca en diagonal.
- **Estela**: detrás de la pieza viajan 3 a 6 copias cada vez más tenues y borrosas, con un brillo
  suave, siguiendo el mismo camino (también la L del caballo), como el viento en los videojuegos.
- **Pieza tocada**: se levanta dentro de su casilla (sube un poco y crece ×1,12 con sombra). Ojo:
  la escala va dentro de `transform`, después del translate; con la propiedad `scale` suelta la
  pieza se salía de la casilla.
- La pieza capturada espera a que llegue la otra y desaparece al aterrizar (gira y se achica en el
  tablero; destello en los videos).
- Si el teléfono pide "reducir movimiento", se mueve sin la animación.

### 1.12 Detalles que se sienten (28-dic)
- **Captura con impacto**: al aterrizar, anillo de luz, chispas que salen volando y un sacudón corto
  del tablero; si cae una torre o la dama, todo más fuerte (anillo rojo, más chispas, más sacudón).
  La pieza capturada se infla, gira y desaparece en su casilla.
- **Polvo al aterrizar**: dos nubecitas bajo la pieza en cada jugada.
- **Pieza clavada que tiembla**: si la jugada clava una pieza contra su rey (o un caballo/alfil
  contra la dama), esa pieza tiembla y su casilla parpadea en rojo.
- **Jaque**: el rey se sacude un instante. **Mate**: el rey se cae de lado.
- **Pieza tocada se levanta** (crece y hace sombra) y los puntos de jugadas posibles aparecen con
  un pequeño rebote.
- **Barra de evaluación** brilla cuando la ventaja cambia mucho (1,5 peones o más).
- El sacudón del tablero es a propósito: la prueba de "video quieto" puede ver 1 px de diferencia.
- Con "reducir movimiento" en el teléfono, nada de esto se anima.

### 1.9 Celular en horizontal (revisión obligatoria)
- Al voltear el celular, **todas** las pantallas usan dos columnas: el tablero a la izquierda a
  toda la altura y el resto (título, planilla, tarjetas, botones) a la derecha, con su propio
  desplazamiento. Nada cortado ni escondido.
- El inicio cabe sin deslizar (tarjetas de a cuatro por fila en horizontal, mascota pequeña; en pantallas muy
  bajas se esconde la mascota y las descripciones).
- Las videoclases y Castígalos en video: tablero a la izquierda; rótulo, texto y controles a la
  derecha. La lista de variantes ocupa la columna derecha.
- **Regla**: en cada cambio se corre la auditoría también en horizontal
  (`audit.py 844 390` y `audit.py 667 375`), para **todas** las secciones y los videos. Si algo
  sale cortado, no se publica.
- Regla para lo nuevo: nada de colores sueltos; todo con las variables, para que funcione en
  los dos estilos.

### 1.12b El caballo: el botón de siempre (29-dic)
- El cuadro con el caballo es la **marca de la app y el camino al inicio**. Está **en todas las pantallas y
  ventanas**: tablero, hojas (Aperturas, Castígalos, Guardadas, Voz, Foto, Partida, Mi progreso, preguntas),
  resumen de partida, videos e inicio. Siempre arriba a la izquierda, primero en el encabezado; la equis va a la
  derecha. Única excepción: el aviso de Sorpresa, que dura dos segundos.
- **Qué hace:** cierra lo que esté abierto (como si tocaras la equis) y va al inicio, sin perder la partida.
  Desde el inicio, regresa a donde ibas. Al tocarlo, el caballo da un saltico.
- **Tamaño:** 46 px en el teléfono, 56 en el computador, 42 en las hojas y 38 en los videos. Nunca menos de 36.
- **Es el caballo 3D de la mesa** (v139): `mesa/logo.webp`, hecho con `mesa/trofeos.py`, igual en los tres estilos y en el ícono del teléfono. En una pantalla nueva se pone con
  `${CAB}`; no se dibuja otro.
- La auditoría falla si en alguna pantalla falta, queda tapado, o no tiene la imagen.

### 1.12c La equis: siempre al menú anterior (29-dic)
- **Cerrar algo con la equis deja en la pantalla desde donde se abrió**, nunca en un tablero que no se estaba usando.
  Tocar fuera de la ventana hace lo mismo. El caballo es distinto: cierra todo y va al inicio (1.12b).
- **Un nivel a la vez.** En Estudiar y Ejercicios: práctica → estudio → El Ascenso → inicio, por donde se bajó y sin
  perder el punto del camino.
- Abierta desde el inicio, vuelve al inicio; desde el tablero o el menú +, al tablero como estaba.
- Un video vuelve a la ventana donde se tocó: Castígalos, Aperturas, Lecciones, la ficha del estudio, Mi progreso u Hoy.
- El Resumen de una partida vuelve a Analizar, con su lista; el análisis guiado, al Resumen; Esquinas y Otra foto, a
  «¿Quién mueve?»; Cancelar al grabar una línea, a Aperturas; «El reto», abierto en pleno reto, al reto.
- **En toda pantalla con tablero hay una flecha de volver** (`#bAtras`), arriba, al lado del caballo; nunca se queda uno sin
  salida (30-dic). Lleva al menú de donde sale lo que se está jugando: el reto, a su ficha; una apertura, a Aperturas; una trampa,
  a Castígalos; un ejercicio, a Ejercicios; la línea guiada, a su apertura; el editor y el análisis, a la partida tal como
  estaba; jugar y el juego guiado, al inicio. Después, la equis sigue subiendo hasta el inicio, sin regresar al tablero.
  Dejar una partida o una prueba del examen pregunta antes, porque cuenta como perdida. Un modo nuevo se agrega en `atras()`.
- **La tecla Esc** (computador, 30-dic) sube un solo paso: hace lo mismo que la equis de lo que esté encima y, si no hay nada
  encima, que la flecha de volver. Repetida, siempre llega al inicio; en el inicio no hace nada. Con texto a medio escribir,
  el primer Esc suelta el cuadro (el buscador se limpia); coronando, cancela la coronación; con una pieza en la mano, la devuelve.
  Está en `escGo()`; la videoclase la atiende en `animadas/motor.js`. Una capa nueva sin `.shh .close` se agrega ahí y al tramo `esc`.
- En el teléfono el turno se abrevia («Blancas») para que quepan la flecha y el título completo.
- La tarjeta «Qué plantea esta línea» se cierra sola al salir de su línea.
- **Cómo se hace:** si lo anterior quedó abierto debajo, basta cerrar. Si no, quien abre la ventana guarda en
  `DE[ventana]` cómo volver (o `null` si viene del tablero), y la equis termina en `equis(ventana)` o `hojaX(ventana)`.
  En Estudiar se baja de nivel con `cmBaja(id)`. Una ventana nueva hace lo mismo y se agrega al tramo `equis` de la auditoría.

### 1.13 Cadencias al azar, piezas que se rompen y nada se queda pegado (29-dic)
- **Cadencias:** cada jugada elige al azar una de cuatro formas de moverse: *deslizar*
  (rápida, se pasa un poquito y vuelve), *salto* (arco alto), *flotar* (lenta y suave)
  y *golpe* (rápida, aterriza con fuerza). El caballo siempre hace la L.
- **Captura que rompe:** la pieza tomada se parte en 7 a 9 pedazos de su propio dibujo
  que salen volando, giran, caen con gravedad y se desvanecen (`fxShatter`). Pasa igual en el
  tablero y en los videos. Si el teléfono pide menos movimiento, solo desaparece.
- **Regla: ningún efecto sobrevive a la partida.** El rey que cae en el mate y los
  temblores usan animaciones que se quedan puestas; al empezar otra partida, rehacer el tablero
  o saltar en un video, `fxReset` las cancela y limpia los pedazos. (Error: el rey quedaba
  "tildado" en la partida siguiente.)

## 2. Explicaciones y análisis (el entrenador)

### 2.1 Todo movimiento que se menciona se juega en el tablero
- Vale para el análisis guiado, "Explícamela", los ejercicios, las tarjetas de apertura y
  cualquier otra explicación. **Es parte obligatoria del análisis.**
- Si un texto nombra jugadas ("12.d3 Cxf2 13.Rxf2", "6…Dxe4+", "1...Axc6 2.Cc3 Dd7",
  "el Hígado frito"), se juegan de verdad, desde la posición correcta, una por una.
- La red de seguridad `autoDemo` revisa cada paso antes de leerlo y juega cualquier
  secuencia nombrada que no se esté mostrando.
- Funciona también cuando la partida **empezó desde una posición editada o un FEN**: los
  números de jugada se cuentan desde esa posición, no desde la inicial.
- Las trampas con nombre (Hígado frito, Mate del Pastor, Mate de Légal…) tienen su secuencia
  guardada y se juegan cuando se mencionan.

- **Nada se afirma sin comprobarlo en el tablero.** Por ejemplo, "tu dama apunta a su rey" solo
  se dice si, después de jugar el cambio de peones, la dama tiene la línea libre hasta el rey;
  "la columna e queda abierta" solo si de verdad no quedan peones en ella. Si no se cumple, se
  dice algo más modesto y cierto. Las flechas solo salen de piezas que ya están en su casilla.

### 2.2 Despacio y con la voz
- **La voz guía, la pieza sigue.** Ninguna pieza se mueve antes de que la voz la nombre: el
  audio se corta donde empieza el nombre de la jugada y la pieza se mueve un instante después.
  Si se nombran varias seguidas, van una tras otra, al ritmo de la voz.
- **Ninguna pieza se teletransporta.** Cada cambio del tablero (una jugada, saltar de jugada,
  pasar de paso, volver a la partida) muestra el recorrido de cada pieza desde su casilla hasta
  la nueva; las que salen se desvanecen y las que llegan aparecen suave.
- Tiempos parejos y naturales: 0,34 s al jugar y 0,55 s durante las explicaciones, siempre con
  la misma curva de movimiento, con su sonido y sus efectos.
- **La voz no lee los números de jugada** ("12." o "12..."): se ven escritos, pero al oído
  confunden. Se dice solo la jugada: "caballo toma en efe 7".
- Con la voz del teléfono, las piezas siguen la palabra que va diciendo; si el teléfono no
  avisa, se reparten con un poco de retraso, nunca adelantadas.

### 2.3 Partida o variante
- Cuando se muestran jugadas que **no pasaron en la partida** (lo correcto, lo que pudo
  venir, una idea), el tablero lleva **borde naranja** y arriba la etiqueta
  "Variante · esto no pasó en la partida". Al volver a la partida real, desaparecen.

### 2.4 Lenguaje
- Como un entrenador: sin nombrar el motor (Stockfish, Lozza) y sin cifras de evaluación
  ("+8.0"). Se dice con palabras: "quedas un poco mejor", "pasas de igualado a perdido".
- Lenguaje visual fijo: flechas rectas para jugadas rectas y en L para los caballos; nunca
  flechas desde casillas vacías (si se habla de jugadas pasadas, el tablero vuelve atrás y
  las reproduce); parpadeo conjunto para lo que hay que mirar; dianas para las debilidades;
  luz cálida para columnas y zonas.
- Las explicaciones de una partida se preparan en segundo plano.

### 2.4a Nada de detalles que no le sirven a quien juega (regla de Sergio, 1-ene-2027)
- **La pantalla y la voz no dicen de dónde salió el material ni cómo se hizo la app**: ni «Tu libro, página 62», ni el canal o el video que sirvió de guía, ni
  «Ejercicios de Lichess», ni «verificadas con Stockfish», ni cuántas líneas tiene la base. Eso ya se da por hecho; las fuentes se anotan solo en `plan/`.
- **La prueba para cada texto**: ¿le ayuda a decidir qué hacer, a entender la jugada o a saber cómo va? Si no, se quita. Vale para pantallas, videoclases y retos nuevos.
- Sí se quedan: contra quién juega («contra Stockfish a toda fuerza»), su puntaje de Chess.com, los nombres de jugadores y partidas, y los avisos de privacidad.
- Pendiente: los videos de aperturas todavía cierran con «Stockfish lo valora como igualdad», porque está en la voz grabada. Al regrabarlos, sin el nombre del motor.

### 2.4c Nombres y mensajes claros (1-ene-2027, v150)
- **Los nombres de las aperturas salen en español**: la base viene en inglés y pasan por `famEs` (familia) y `varEs` (variante). Los apellidos no se tocan.
  Lo que lleva un nombre de la base siempre pasa por una de las dos.
- **Un consejo escrito para el otro bando lo dice** («Consejo para las blancas»): `guiDe`, con las listas `GUIW` y `GUIB`.
- **Un mensaje de error dice qué hacer**, y cuenta las jugadas como la planilla. No se nombra un color de botón: cambia con cada estilo.
- Se dice «nivel», no «escalón».

### 2.4b Cada momento se explica una sola vez, sin repetir
**Vale para todos los análisis**: el análisis guiado, "Explícamela" de cualquier jugada, y el
análisis abierto desde cualquier menú (Jugar, Aperturas, Castígalos, Ejercicios, Corrige tus
errores, Estudio). Todos usan la misma forma de explicar cada jugada. En las demás explicaciones
(ejercicios, tarjetas de apertura) tampoco puede haber dos pasos que digan lo mismo.
- **Si hay algo que mejorar**, son dos pasos y nada más:
  1. *Lo que jugaste*: la jugada (se ve hacerse en el tablero), cómo quedaste ("estabas
     igualado y quedas un poco peor") y, si te castigan, la respuesta del rival.
  2. *Lo que había que jugar*: la mejor jugada y cómo seguiría (con borde naranja), y cómo
     habrías seguido. Solo aparece si es distinta de lo que jugaste.
- **Si la jugada es buena o brillante**, un solo paso: la jugada, por qué es buena y la idea
  que sigue en el tablero (aunque en la partida no se haya jugado).
- Nunca dos pasos que digan lo mismo con otras palabras. El propósito: aprender de los
  errores y valorar lo que está bien hecho.

### 2.5 El análisis: siempre el más fuerte y en todos los menús
- **El análisis usa siempre el motor a su máxima fuerza** (Stockfish, profundidad 17). Los niveles
  (de Novato a Máximo) son solo para jugar contra la máquina, nunca para analizar. Lo mismo
  para "Cómo seguir" y la comprobación de "Corrige tus errores".
- **Analizar está en todos los menús con tablero**: Jugar, Aperturas, Castígalos, Estudio
  (analiza la línea completa, para aprender por qué cada jugada es buena), Ejercicios
  (Lichess, diarios, chess.com y sin conexión) y Corrige tus errores. Todos abren el mismo
  análisis completo: resumen, análisis guiado con voz, momentos clave, "Explícamela",
  variantes con borde naranja. Ningún menú tiene un análisis "de segunda".
- El análisis no se pierde si cambias de pantalla o de app: sigue por detrás, avisa cuando
  está listo y se abre al volver a Analizar. Si el teléfono congela el motor, se reinicia solo y
  repite la posición donde iba.

---

## 3. La voz del entrenador
- **Nunca suena la voz robótica sin que se pida.** Las voces naturales (Piper, código
  abierto) se descargan una vez y funcionan sin internet. La voz del teléfono y "sin voz"
  existen solo como opciones elegidas a propósito (en el iPhone las páginas web solo reciben
  las voces de peor calidad).
- Hoja **"Voz del entrenador"** (menú → Voz; en el inicio no se muestra): muestra de cada voz antes
  de descargar, tamaño, avance en %, "Usar", "Borrar" y una prueba con una explicación.
- **Dora (Kokoro), la voz recomendada** (26-dic): modelo abierto Kokoro-82M (Apache 2.0), voz
  española `ef_dora`, servido desde la misma página (`voz/kokoro/`, ~122 MB en total: modelo
  reducido de 92 MB, motor onnxruntime-web, fonetizador espeak en español y la voz). Se descarga
  una sola vez y queda guardada en el teléfono; funciona sin internet. Corre en un proceso aparte
  (`voz/kokoro-worker.js`, fuente en `voz/kokoro-fuente.mjs`) para que la app no se trabe.
  - Sin elección propia, la app usa Dora si ya está descargada; si no, Claude.
  - Es más lenta de fabricar que las voces Piper: los videos preparan por adelantado las
    siguientes 4 frases, y la espera máxima por frase es 25 s (si no llega, sigue con el texto).
  - "Probar la voz elegida" dice cuánto tardó: "preparó X s de voz en Y s". Si Y es mayor que X,
    el teléfono va lento con esa voz.
  - El service worker no toca `voz/kokoro/` (archivos grandes: los guarda el proceso de la voz).
- Si la voz elegida aún no está en el teléfono, la explicación avanza con el texto, la
  descarga se ve en %, y la voz entra sola en el paso siguiente.
- Descargas que no se cuelgan: si la red se detiene 25 s se reintenta (hasta 4 veces); solo
  se guarda lo completo. Los motores de la voz (~25 MB) también quedan guardados.
- Al jugar por voz, la confirmación de jugadas usa la voz natural si ya está descargada.
- **Los errores se comentan igual que los aciertos** (Sergio, 30-dic: "no me comentó nada"). `anuncia` fabrica y dice el comentario frase por frase; entero, uno
  largo pasaba el tope de espera y la voz se callaba, y los errores son los más largos. Un comentario nuevo corta al anterior.
- **Juego guiado y partida comentada**: tras un error se dice cuál era la buena, por qué ("tomaba el peón y atacaba la dama"), qué puede tomar ahora el
  rival y cómo cambió la posición ("Antes ganabas con claridad; ahora solo estás algo mejor"). Nunca se adelanta la jugada que sigue. `coEra` y `coLinea`.
- **Al empezar cada ejercicio la voz dice "Juegan blancas" o "Juegan negras"** (y arriba se
  lee igual; nunca "turno de…"). Usa la voz elegida; si la natural aún no está descargada,
  no se dice nada (nunca la robótica sin pedirla). Se calla si el Sonido está apagado o si hay
  una explicación en curso. Al resolverlo, arriba dice "¡Resuelto!".

---

## 4. La pantalla nunca se queda tildada
- Si algo se está pensando, se dice: aviso con "Pensando…", una frase de ajedrez y los
  segundos que lleva. El aviso no bloquea nada.
- Nada espera para siempre: voz natural 7 s, cada audio, motor 12 s por jugada, chess.com
  12 s, la página misma 3 s (si la red tarda, abre la guardada).
- El trabajo pesado va en procesos aparte (voz, motor, reglas de brillante). Ninguna tarea en
  pantalla debe pasar de 150 ms.
- Ninguna capa queda escondida encima: al salir de una explicación se cierra del todo; si el
  teléfono pasa a segundo plano, se pausa; un vigilante cierra explicaciones a medias y libera
  cálculos de más de 45 s.
- Al cambiar archivos auxiliares (voz, sonidos) se les sube la versión para que el teléfono no
  mezcle archivos viejos con nuevos.

---

## 5. Jugar

### 5.1 La máquina piensa como una persona
- Nunca responde al instante: se toma entre 1 y 2 s (un poco más si hay muchas opciones) y
  mientras dice "Pensando…". El aviso de arriba solo aparece si tarda más de 3,5 s.
- Las jugadas de libro en la práctica de aperturas siguen siendo rápidas.

### 5.2 Sonidos de las piezas
Golpes reales de madera grabados (paquete "Impact Sounds" de Kenney, dominio público CC0,
carpeta `sonidos/`), con pequeñas variaciones para que no suenen siempre igual:
- Jugada: una pieza que se apoya.
- Captura: "clac" seco de pieza contra pieza y enseguida un golpe más pesado (con jaque:
  captura + aviso de jaque).
- Enroque: se apoya el rey, la torre se desliza un instante y se apoya un poco más suave.

### 5.3 Editor de posición (en Jugar)
- "Editar" parte de la posición del tablero.
- Herramientas: Quitar (por defecto), Mover (pieza y destino) y cada pieza para ponerla
  (tocar de nuevo la quita). Un solo rey por color.
- Turno, Vaciar (deja los reyes), Inicial, Girar y FEN (copiar o pegar).
- Avisa qué impide jugar (reyes, peones en primera/última fila, rey en jaque sin turno); los
  enroques se deducen solos. Mientras se edita se esconden la planilla y los botones de partida.
- Una partida jugada desde una posición editada se puede analizar igual que cualquier otra
  (regla 2.1).

### 5.4 Guardar partidas y posiciones
- **Guardar está en todas las pantallas con tablero**: botón 💾 en la fila de herramientas
  (Jugar, Juego guiado, Aperturas, Castígalos, Ejercicios, partidas desde una foto…), y un
  💾 pequeño en Análisis y en Estudio. Guarda la posición de inicio, las jugadas y **en qué
  jugada estabas**; pide un nombre. En el editor, Guardar guarda la posición.
- Al abrirla se sigue **justo desde donde quedó**: si era contra la máquina, la máquina sigue
  con el mismo nivel; si era Juego guiado, se retoma guiado con el mismo color y nivel. Si se guardó mirando una jugada de
  atrás, se abre en ella **con todas las jugadas siguientes** a la mano (antes se perdían).
- **Guardadas** muestra la lista (nombre, tipo, número de jugadas y fecha), paginada si
  son muchas; tocar una la abre en Jugar para seguirla o analizarla; la caneca la borra (pide
  confirmar).
- Se guardan en el propio teléfono (hasta 200). Si se borran los datos de la app, se pierden.

### 5.4b Foto del tablero (en Analizar y en Jugar)
- **Se usa la cámara del propio teléfono** (campo de archivo con `capture`), no la del
  navegador (`getUserMedia`): así la app no pide permiso cada vez. No cambiar esto.
- Pasos: tomar o elegir la foto → la app busca el tablero y lo lee (`foto.js`, en un proceso
  aparte, sin internet y sin que la foto salga del teléfono) → ventana **¿Quién mueve?** con
  la foto y lo leído lado a lado → Analizar o Jugar.
- **Quién mueve lo dice Sergio**: no se puede seguir sin elegirlo. Solo se marca solo si hay un
  rey en jaque (es el único turno legal). Casillas dudosas (<75 %) en amarillo.
- Siempre se puede volver: **Volver** en Jugar y en el análisis regresa a esa ventana, con
  Corregir (abre el editor y vuelve), Voltear (foto desde el lado de las negras) y Esquinas.
- Si no está segura de dónde está el tablero, pide ajustar las 4 esquinas con el dedo.
- **Análisis de una posición suelta** (sin jugadas): evaluación en palabras y las 3 mejores
  jugadas con su continuación, que se recorren en el tablero. También sale con Analizar en
  Jugar desde cualquier posición editada.
- Límite: diagramas de libro, capturas y pantallas. No tableros reales de madera.
- El lector (`foto-modelo.bin`) se entrenó con diagramas generados: scripts en `foto/`.

### 5.4d Videoclase de aperturas (formato de video corto)
- Formato de los shorts de aperturas: **portada** (nombre y cuántas variantes), **las
  jugadas comunes** con un rótulo cada una ("Peón e4"), **"Y aquí el blanco/negro elige el
  camino"**, y **cada variante** con su portada (número, nombre, partidas de maestros si
  Lichess responde) y sus jugadas hasta la jugada 10. Las jugadas importantes llevan su idea
  ("Peón e5, gana espacio"). Al final de cada variante va **el análisis chiquito** (frase y
  flechas). Se ven solas **las 3 principales** y luego **"¿Cuál jugarías?"** con la lista
  completa: ▶ ver cualquier variante, ↻ practicarla.
- **"¿Y si…?" y "Celadas", versión 3** (antes se decían "cascaritas"; el nombre es **celada**) (27-dic, `vclase/ysi3.py` + `vclase/tecnico3.py`).
  Menos, pero claros: si un momento no cumple **todas** las reglas, no se muestra.
  - **¿Y si…?** = cualquiera de los dos lados juega algo que **parece natural** y es un error:
    1. Natural: está entre las 6 primeras de Stockfish a profundidad 3, o es una captura o un
       enroque; y a primera vista (profundidad 1) no pierde más de 0,6 peones.
    2. Error con castigo claro: pierde al menos 1,5 peones; el castigo es **único** (la mejor
       respuesta saca al menos 1 peón más que la segunda); y al final de la línea el que castiga
       tiene **más material** que antes del error (al menos dos peones, o una pieza por un peón, ya contada la recaptura del rival), o da mate.
    3. La ganancia se ve **pronto** (en 5 jugadas como mucho): líneas largas no se entienden.
    4. Confirmado a **profundidad 22** con Stockfish y por el **segundo motor** (Lozza).
    5. Una misma posición con el mismo error no se repite en dos variantes.
  - **Celada** = solo si **tu jugada crea la tentación**: tu jugada es sana (no pierde más de
    0,4); la respuesta del rival es de las 2 más naturales, tentadora (captura, jaque o la primera
    opción) y es un error como los de arriba; y **antes de tu jugada esa respuesta no era un
    error**. Si no cumple, no se llama celada.
  - **Explicación en tres partes** (si falta una, se descarta el momento):
    1. Por qué **parece buena** ("desarrolla el alfil", "parece que gana el peón", "enrocar
       parece lo normal") → flecha amarilla punteada de la jugada.
    2. **Qué falla** ("deja la dama de d8 expuesta a un ataque doble", "deja el alfil sin
       defensa", "deja el caballo sin casillas").
    3. **El golpe** que castiga (ataque doble, pieza sin defensa, ataque descubierto, clavada,
       pieza atrapada, mate) y **qué se gana al final**, contando lo que se cambió ("se quedan con
       el alfil a cambio de un peón"), más **"Lo correcto era …"**.
- **Comentarios técnicos**: las frases finales de las variantes automáticas dicen la valoración
  de Stockfish y datos de la estructura (pareja de alfiles, peón aislado o doblado, columnas
  abiertas, enroques opuestos). El Juego guiado también termina cada comentario con la
  valoración de Stockfish en palabras ("posición equilibrada", "estás algo mejor"…).
- **Planes al final de cada variante**: después de la frase final vienen dos pasos, **"Plan de
  las blancas"** y **"Plan de las negras"**, leídos de la posición a la que se llegó: en qué
  flanco jugar (zona coloreada en el tablero), qué lo indica (cadena de peones con flecha,
  espacio, centro, columnas abiertas, peones débiles) y qué hacer (llevar piezas, rupturas).
  La voz los dice; nunca se termina una variante sin decir qué plan sigue.
- **De a una, de la principal a las menos jugadas**: el video pasa solo la variante principal
  (completa: jugadas, "¿Y si…?" y planes) y luego dice "Toca «Continuar» para ver: …" (nunca "¿Seguimos con la siguiente?"). El
  botón "Continuar: 2 de 18 · Clásica" pasa la siguiente, y así una por una. Desde la lista se
  puede saltar a cualquiera; "Continuar" sigue desde ahí. El repaso de Castígalos funciona igual.
- **Todas las aperturas tienen videoclase**: 189 videos (las 40 de la app con ideas
  escritas + las 149 familias de la base de Lichess) y **1.202 variantes**, hasta 20 por
  apertura. Se busca el video cuyo tronco coincide con las jugadas de la línea abierta, así
  cualquier línea de la base, la Sorpresa o una grabada por ti abre la suya. Si una línea
  tuya no coincide con nada, se arma un video con tu propia línea.
- Las variantes de la base se alargan con Stockfish hasta la jugada 10 (las jugadas de la
  base son teoría; las que siguen son del motor). Su frase final sale de la evaluación
  ("juego equilibrado", "el blanco queda algo más cómodo"…). Las 120 líneas escritas a mano
  se comprobaron jugada por jugada.
- Arriba: nombre de la variante y la jugada en notación ("4. Cf3 e6"); barra de 5 partes.
  La voz dice cada rótulo y la pieza se mueve en ese momento; nunca va más rápido que la voz.
  Tocar el tablero pausa; ⏭ salta a la siguiente parte.
- Dónde está: Aperturas → botón de ramas (al azar); al practicar una apertura → botón de
  ramas; en Estudio. Datos en videoclases.json (scripts en vclase/).

### 5.4g Videos con estilo "reel" (inspirado en los cortos de ajedrez que le gustan a Sergio)
- **Insignias en la casilla de llegada**: "??" roja en el error, "!" verde en el castigo, "★"
  naranja en la jugada que tiende la celada.
- **Destello rojo** en los bordes de la pantalla y sonido de error cuando se juega el error.
- **Foco sin acercamiento**: en el castigo el tablero no se mueve; se oscurece todo menos la pieza que golpea y lo que
  ataca, y vuelve a la normalidad en el paso siguiente.
- **Casillas rojas y flechas rojas** sobre lo que se ataca (las dos piezas del ataque doble, la
  pieza sin defensa, la atrapada…).
- **Tentación con flecha amarilla punteada** antes de jugar el error: "parece natural porque…".
- Todo esto vive **dentro del tablero**: no cambia el alto de nada (regla 5.4f).

### 5.4h Análisis de cada jugada en los videos (`vclase/analisis.py`)
- **Toda jugada** de toda videoclase (1.202 variantes) lleva su insignia, calculada con Stockfish:
  📖 **Teoría** (la posición está en el libro de aperturas de la app y no pierde más de 0,6; los
  gambitos conocidos del libro cuentan como teoría aunque entreguen material), ★ **La mejor**,
  ✓ **Buena** (pierde ≤ 0,4), **!!** **Brillante** (entrega una pieza y aun así es de las mejores),
  **?!** Imprecisión (0,4–1), **?** Error (1–2), **??** Error grave (> 2).
- Y lo que hace la pieza que se movió: **aro rojo** sobre lo que queda **atacado** (piezas valiosas
  o sin defensa) y **aro verde** sobre lo que queda **defendido** (piezas propias que estaban
  atacadas). Debajo del texto, en letra pequeña y sin voz: "Teoría · ataca al peón de e4".
- La primera tarjeta de cada video muestra la **leyenda** de las insignias.
- Las insignias especiales de los "¿Y si…?" y las celadas ("??", "!", "★") mandan sobre estas.

### 5.4i Celadas: repertorio (`vclase/celadas.py` → `celadas2.py`)
- Fuente: las trampas de Castígalos + celadas clásicas de la teoría (Légal, Elefante, siberiana,
  Kieninger, Lasker, Englund, Caro-Kann con Cd6#, From, Holandesa, Owen, Stafford, Tarrasch…).
- Cada una se **verifica con Stockfish** (profundidad 20: el que castiga queda +2 o da mate) y
  necesita su explicación concreta en tres partes; si no, se descarta (y queda anotado por qué).
- Se **enganchan solas** en cualquier videoclase cuya línea pase por la misma posición (hasta 2
  por variante), y además tienen su propio video: **"Celadas clásicas"** (botón en Castígalos).
- Para agregar más: escribir la línea en `CLASICAS` con el índice de la jugada-error y correr
  `celadas.py`, `tecnico3.py`, `celadas2.py` y `libro_fix.py`.

### 5.4j Nombrar la apertura y las líneas (`vclase/nombres.py`)
- Cada vez que la partida del video **entra en una línea con nombre** del libro de aperturas (las
  3.865 líneas de la app), el video la **anuncia en voz** (solo la parte nueva: "Giuoco Pianissimo")
  y la muestra en verde encima del texto con el nombre completo ("Apertura Italiana, variante
  Clásica, Giuoco Pianissimo"). Arriba queda el nombre de la línea en la que se está.
- Los nombres van en español (traducción por partes: variante, ataque, gambito aceptado…).
- Cada celada dice en qué línea pasa ("Pasa en la línea: Defensa Siciliana, Gambito Smith-Morra
  aceptado, variante siberiana").
- Al terminar una variante, el video dice "Toca «Continuar» para ver: …". Nunca "¿Seguimos con la
  siguiente?".

### 5.4k Videos que explican y se manejan (28-dic)
1. **Por qué de cada jugada** (`vclase/razones.py`): cada 2–3 jugadas, una razón corta dicha en
   voz ("Caballo f3: desarrolla el caballo hacia el centro", "enroca: el rey queda a salvo",
   "clava el caballo contra su rey", "fianchetto"…). No se agrega donde ya hay comentario escrito.
2. **Barra de evaluación** (Stockfish prof. 12) en una línea fina bajo el nombre: lo blanco crece
   cuando van mejor las blancas; salta en los errores y en las celadas.
3. **Sin repetir el tronco**: si ya viste la principal en esta sesión, la variante arranca donde
   se separa ("Hasta 6.Ae2 es igual a la principal: seguimos desde ahí").
4. **Controles**: ◀ jugada anterior, pausa, ▶ siguiente parte y **velocidad** (0,75× – 1,5×, se
   guarda). La barra de arriba son **capítulos tocables** (variante, cada ¿Y si…?, celada, planes).
5. **Resumen y examen**: botón en la lista de variantes: 3 ideas clave y 3 posiciones de lo que
   viste ("¿Qué se juega aquí?"). Al final "2 de 3"; lo fallado va a tus ejercicios.
6. **Conectado al repaso**: cada variante que terminas entra a tu repaso de aperturas para mañana;
   en la lista se marca ✓ (vista) o ⭐ (dominada).
7. **Lo tuyo primero**: si la apertura está en tu repertorio, el video arranca con la primera
   variante que no has visto y con el tablero de tu lado (negras abajo si la juegas con negras).
8. **Subtítulos tipo reel**: las palabras se encienden mientras habla la voz.
- Arreglo: tocar un botón de la lista mientras la voz terminaba de hablar hacía saltar un paso.

### 5.4l Clase guiada (28-dic): el video te lleva de la mano, sin botones nuevos
- **Mira y juega, intercalado**: en cada variante, una de cada dos jugadas de tu lado (desde la
  tercera) la haces tú. No hay pregunta escrita: el tablero se marca en verde, dice "Tu turno" y
  espera. Tu lado: el del repertorio; si no, negras en las defensas y blancas en lo demás. El
  tablero se ve desde tu lado.
- **Pistas que se ven**: a los 5 s brilla la pieza que hay que mover; a los 10 s, flecha tenue.
- Aciertas: sonido y sigue con la explicación. Fallas: la casilla se pone roja, se juega la buena
  ("No, era Caballo f3: …") y esa posición va a tus ejercicios.
- **"Ahora tú"** al final de cada variante: la juegas completa sin explicación (el rival mueve
  solo). Sin fallos: ⭐ "¡Perfecta!" y la línea sube en el repaso; con fallos: "Casi, la repasamos
  mañana".
- Mientras esperas tu jugada, los controles se atenúan (siguen funcionando: ▶ muestra la jugada).
- Los textos pequeños bajo la frase se quitaron: atacado/defendido/teoría ya se ven en el tablero.

### 5.4m Ritmo y enganche (28-dic)
1. **Gancho**: el video empieza con lo más llamativo de la apertura (la celada o el castigo que
   más gana, con foco, casillas y flechas rojas): "Mira esto. En esta apertura vas a aprender a
   ganar la torre así. Al final de la clase lo vas a ver paso a paso."
2. **Más corto**: después de 14 jugadas explicadas, el resto de la variante pasa rápido y sin voz.
   Arriba a la derecha, el **tiempo que falta** ("3:31"), según la velocidad elegida.
3. **Probar aquí**: con el video en pausa (botón o tocando el tablero) mueves libremente; Stockfish
   (prof. 12) dice "¡buena jugada!", "se puede, pero hay algo mejor: …" o "no conviene: pierde 1,8
   peones. Mejor era …". Al seguir, todo vuelve a su sitio.
4. **Lo que juega la gente**: junto a la jugada, "62% la juega" (explorador de Lichess, partidas
   blitz/rápidas/clásicas de 1200 a 1800). Si el servicio no responde, no se muestra nada.
5. **Dónde se separa**: al apartarse de la principal, flecha gris (la principal) y de color (esta):
   "Aquí se separa de la principal: en vez de e5, se juega Caballo c3."
6. **Momentos difíciles**: cada vez que retrocedes con ◀ o fallas tu jugada, ese momento se guarda;
   al día siguiente "Video" de Hoy (y Mi progreso) te los pasa en un video corto: lo ves y luego lo
   juegas tú. Tres aciertos seguidos y sale del repaso.
- Arreglo: tocar el tablero durante tu turno o en "Probar aquí" ya no pausa/reanuda el video.
- Nota técnica: las funciones `async` declaradas dentro de bloques no quedan globales; se exponen
  con `window.` (vcMoments, vcPeople).

### 5.4n Dora grabada para los videos (28-dic)
- Todo lo que dicen las videoclases (5.951 frases distintas, unas 9 horas de voz) se graba con
  Dora en el servidor (`vclase/grabar_dora.py`, modelo Kokoro completo, voz `ef_dora`) y se sube
  a `voz/dora/<hash>.mp3` (32 kbps), con la lista en `voz/dora/indice.json`.
- Las frases salen exactamente como las arma la app (`vclase/textos_voz_extraer.py` las saca
  corriendo los mismos constructores de pasos en un navegador). hash = FNV-1a sobre UTF-16
  (`doraHash` en la app, `fnv` en el script): si cambia un texto, cambia su archivo.
- En el video: si tu voz es "automática" o Dora, cada frase se busca primero entre las grabadas;
  se baja una sola vez (caché "voz-dora-grab") y suena al instante. Las 5 siguientes se piden por
  adelantado. Si una frase aún no está grabada, suena la voz de siempre.
- La grabación va por tandas (las frases cortas y las de las videoclases con ideas primero) y se
  puede retomar: el script salta lo que ya tiene su .mp3 (`grabar_dora.py 0 2` y `1 2` en paralelo).
  **28-dic: grabadas las 5.951 frases** (todas las videoclases). Si se cambian textos de los
  videos, hay que volver a sacar los textos y grabar solo los nuevos.
- El service worker no toca `voz/dora/`.

### 5.4o Estudiar (29-dic): mira la lección y después juégala
- Se llama **Estudiar** (nombre elegido por Sergio). Para no confundirla, el estudio de una línea de
  apertura se titula "Línea guiada".
- Sección propia (inicio y menú). Toma el **formato** de los videos que le gustan a Sergio
  (gancho, error de novato, "piensa la jugada", variantes numeradas, mejor defensa y a jugar);
  los textos, las líneas y los dibujos son nuestros. **No se copia el material de ningún canal.**
- **La lección** usa el motor de videos de siempre (paso nuevo `est` = tarjeta de capítulo).
  Lo que ya se explicó en un patrón anterior pasa rápido y sin voz. Al final sale
  "Ahora juégalo tú", y cada patrón se puede ver o jugar suelto.
- **La práctica** (`S.mode="est"`): el rival elige **al azar** una variante de la lección, con bolsa
  barajada (no repite hasta pasar por todas). Una jugada distinta no se acepta: se explica por qué
  si es un error típico (`no`), y al segundo fallo se marca la pieza. Un mate siempre vale.
  Al completar el patrón se dice su nombre, queda marcado y "Seguir jugando" llama al motor.
- El nombre de lección o patrón va en el título del video: **16 letras como mucho**, para que
  quepa junto a la jugada. En la tarjeta de lección: con qué color se juega y cuántos llevas.
- **Agregar una lección:** escribirla en `estudio/lecciones.py` (notación normal, en español) →
  `python3 estudio/construir.py 16` (comprueba que cada jugada sea legal y, con Stockfish, que las
  nuestras sean buenas, que el "error" del rival lo sea y que el final esté ganado; si algo falla
  no escribe nada) → `estudios.json` → `estudio/textos.py` y `estudio/grabar.py` (voz de Dora solo
  para las frases nuevas) → `estudio/probar.py` (juega todos los patrones tocando el tablero).
- En un gambito, nuestras jugadas de apuesta pueden perder algo según el motor: se anotan en
  `apuesta` y el texto lo dice con honestidad.

### 5.4p Estudiar y Ejercicios: el plan hacia 2200 (29-dic, v90)
- **Estudio es estudio, ejercicio es ejercicio** (pedido de Sergio). Un **estudio** es un tema completo que agota las respuestas
  razonables del rival. Lo suelto (golpes, mates, desvíos, cálculo) es **ejercicio** y se resuelve en el tablero normal. Un material nuevo
  entra como estudio solo si da para agotar un tema; si no, va a Ejercicios. Calidad, no cantidad: no hay cuota de videos al día.
- El plan escrito, aprobado por Sergio, manda sobre todos los hilos: https://claude.ai/artifact/1cferpQEoMtHr8JDXBEa1C .
- **El plan son 11 escalones de unos 100 puntos** (aprobado por Sergio, v97): 113 videoclases de base y 18 de laboratorio. Cada estudio lleva
  escrito **el plan que enseña** (`pl`), y la ficha lo muestra. Una apertura sin plan no entra.
- **Estudiar** (`openCam`) abre en **El Ascenso** (`cmMapa` y `cmCamino`), rediseñado a pedido de Sergio el 30-dic: elegante pero **no minimalista**.
  Reemplaza el mapa que se deslizaba hacia arriba; ese quedó guardado en la v103. Es solo otra vista de los mismos datos: no tiene progreso propio.
  - **Arriba, los once niveles** en una franja que sube y corre de lado (`.cmfr`). Cada uno es un medallón con su pieza (`CMS`), su Elo y su nombre,
    en los colores de su artista. Donde vas: anillo del acento; completado: chulo; bloqueado: candado y apagado; la meta de 2200, en dorado.
  - **Debajo, las lecciones del nivel elegido** (`cmLecc`), numeradas, en el orden del plan y unidas por una línea que se pinta con lo hecho. Cada una lleva
    su icono propio, estado, porcentaje si está en curso (ejercicios con medalla sobre el total, `cmPct`), etiqueta de
    videoclase, conteo de medallas y la medalla más baja. El examen cierra la lista en dorado, con la puerta de su castillo. El laboratorio va aparte, al final.
  - **Cada lección tiene su propio icono** (pedido de Sergio, 30-dic: el bombillo, la diana y el libro no le gustaban). `CMI` dice qué lleva: una o dos piezas de marfil,
    o negras si se juega con ellas, sobre casillas del color de su clase (`CMK`), y en dorado el símbolo de lo que se hace (`CMY`). Lo dibuja `cmEmb`; el trofeo lleva las mismas piezas.
    Dentro de un nivel no se repite ninguno y una lección nueva trae el suyo: lo revisa el tramo `trofeos` de la auditoría (`__cm.iconos`).
  - **Al lado, el panel del nivel** (en el celular, debajo de las lecciones): el cuadro, el objetivo (`obj`, en `plan/peldanos.txt`), lo que se desarrolla (sale de la
    clase de sus lecciones), y las barras de lecciones, partidas revisadas (`n[t].j`) y ejercicios (`n[t].z`). Las dos últimas informan, no bloquean.
  - El botón de abajo sigue con lo pendiente (`cmSigue`). Si miras otro nivel (`CM.niv`), cambia a "Volver a tu nivel".
  - Todo nivel y toda lección se pueden abrir para mirar, también bloqueados; el reto es el que no deja empezar.
  - **En los dos estilos.** Clásico: siempre de noche, verde y dorado, aunque el teléfono esté en claro. Suave: los colores y relieves de ese estilo. Los colores
    salen de las variables de `.noche`: no se escriben colores sueltos en las piezas.
  - **Cada nivel conserva a su artista** en el cuadro de marco dorado (`cmCuadro`, `MNV`, `mFondo`) y en su medallón: 1 Pollock,
    2 Dalí, 3 Van Gogh, 4 Mondrian, 5 Hokusai, 6 Botero, 7 Leonardo, 8 Picasso, 9 Warhol, 10 Magritte y 11 Klimt. Se evoca el estilo con
    composición propia: no se copia ninguna obra ni firma, y el nombre del artista no sale en la app.
  - Los dibujos salen de `python3 ascenso/construir.py`: jugadores (`j-*.webp`), objetos, puertas (`p*.svg`) y fondos (`f*.webp`). No se editan a mano.
    `--rapido` deja los fondos como están. Un archivo nuevo va también en `FILES` de `sw.js`.
  - **Grandes jugadores: caricatura adulta, dibujo propio, no fotos** (pedido de Sergio). Regla del 31-dic: las primeras eran "muy feitas", "descuidadas"; toda caricatura de la app va
    **detallada, definida, con rasgos y adulta**: tres cuartos de perfil, ojos de tamaño real con párpado, planos de luz y sombra, arrugas según la edad, pelo hebra por hebra y ropa
    de su época. Nada de ojos grandes, cachetes rosados ni caras iguales. Con respeto: nunca burlonas, sin logos ni frases que parezcan un aval.
    Son 26: `grandes/construir.py` (una entrada en `JUG` por jugador) y `ascenso/construir.py` los pone en el mundo de su nivel; salen `ascenso/j-*.webp` y, mirando a la copa,
    `grandes/*.webp`. Su texto está en `MGR`. Uno nuevo solo entra si queda así de bien hecho.
  - A Sergio se le dice **nivel**, no "escalón".
- **Se sabe sin abrirlo si una lección tiene videoclase**: etiqueta azul "Videoclase" (con chulo si ya la viste). La duración va en el botón de la
  ficha. A los videos de Estudiar se les dice **videoclase**, nunca solo "video" o "lección".
- Pestañas: El Ascenso, Refuerzo y Tu día.
- **La ficha de una lección** (`cmFichaE`): a un lado el cuadro, el plan y la videoclase; al otro, las prácticas. **La hoja mide lo que ocupa su contenido: sin
  espacio vacío** (pedido de Sergio, 30-dic). **Todo dice su estado con palabras** (`cmVa1`, `cmVidE`), nunca solo con un ícono:
  - **Pendiente** (dorado, borde punteado, "Sin empezar"): no se ha hecho nada. **En curso** (azul): ya hay algo hecho, y dice cuánto falta. **Aprobada** o
    **Dominada** (verde, con sus medallas y el próximo repaso). **Toca repasar** y **Repetir** (rojo). **Bloqueada** (candado).
  - La videoclase: Sin ver, Vas en m:ss, Vista o En preparación.
  - El botón principal dice qué se hará: Empezar, Continuar, Repasar o Repetir. En la lista del nivel, "En curso" solo sale si ya hay algo hecho.
- **Ejercicios** (`openCam(null,null,"ej")`): 32 temas sueltos con su reto, y "Mezclados, a tu nivel" (`exGo`) para resolver sin tema.
- **Un estudio = un solo video con todos sus caminos**, con capítulos marcados para volver a ver una parte, y al terminar se juega.
  Orden del video: la foto, las reglas, los caminos, castiga y cuídate, el plan con una partida modelo, el final, tu turno.
- **Publicar un estudio:** ponerlo en `estudios.json` (5.4o) con el id de la última columna de `plan/estudios.txt`. La app lo detecta sola: se
  enciende "Ver la videoclase" y aparece la práctica de los caminos. Mientras no tenga video ni prácticas sale "En preparación" y no frena el escalón.
- **Subir es difícil a propósito** (pedido de Sergio: "que no sea por darme gusto"). No se ablanda sin que él lo pida:
  - Ver **no aprueba**. El estudio se puede ver siempre y repetir todas las veces.
  - El reto depende de la práctica (`cmTipo`): `es` todos los caminos, cada uno con su medalla, con el rival al azar
    (el avance se guarda); `du` finales contra Stockfish a toda fuerza; `li` dos líneas de
    memoria; `gu` partida comentada de 20 jugadas con límite de errores; `tr` las dos caras de una trampa; `pz` 6 ejercicios, cada uno con su medalla.
  - Repasos a los 3, 10 y 30 días. Fallar uno reabre esa práctica. **Dominado** = pasó los dos primeros. Con 3 vencidos no hay retos nuevos.
  - Hay 2 estudios y 5 ejercicios abiertos a la vez; al aprobar uno se abre otro.
  - Examen por escalón: todos los estudios de base aprobados, 80 % de los ejercicios dominados, **la Rápida real de Chess.com en la meta** (la
    escribe él, `r`), 15 de 20 ejercicios mezclados, las cuatro pruebas de abajo y las partidas de `CMX` a 15+10. Dejar algo a medias lo pierde. Se puede empezar el
    escalón siguiente, pero no el que viene después, sin aprobarlo.
  - **Pruebas del examen** (pedidas por Sergio, 1-ene-2027: "hagamos esto"; `CMEP`, `cmExJuega`, `cmExPone`). Van en orden y por partes, en varios
    días; cada una se cierra en cuanto alcanza, y si ya no alcanza se cae el examen entero y se vuelve a empezar **con otras posiciones** (`E.u`):
    - **Planes, 4 de 5**: posición nueva y tres preguntas: qué quiere hacer tu rival (lo que jugaría si le tocara), cuál es tu mejor plan y qué te responde. Solo cuenta si las tres
      están bien. Stockfish se ve al final.
    - **Preguntas con opciones** (Sergio, 1-ene-2027: "hay opciones loquísimas… coteja con Stockfish, él es quien orienta, él y el otro motor"; "siempre es más
      pro cuando se ponen más de 4 opciones"). Vale también para las videoclases (5.4w):
      - Son **cinco opciones**, y cada una es una jugada de verdad con la que la sigue («Alfil a g5, luego Ae7»), nunca una frase inventada.
      - La correcta es la mejor de las cinco para Stockfish **y** para Lozza. Cada equivocada pierde al menos 4 puntos de 100 más que la correcta (no se castiga una
        buena) y como mucho 15 más que la segunda mejor jugada de la posición, y nunca más de 22 (nada disparatado; al volver a medir se admite 1 punto menos y 3 más, porque los motores bailan), y tiene que llamar la atención a primera vista.
      - Si una posición no da cinco opciones así, **se cambia la posición; no se rellena**.
      - El orden cambia cada vez y la correcta **nunca sale dos veces seguidas en el mismo lugar** (`exOrden`).
      - Lo vigilan `plan/examen.py --comprobar` (`revisa` en `plan/planes.py`, con los dos motores) y la auditoría de pantallas (tramo del examen).
    - **Rival que se desvía, 4 de 5**: la máquina del examen juega una jugada sana (pierde 1,1 como mucho) que no está en ninguna línea de la app
      (`cmDesvia`). Se aprueba si en la jugada 15 no estás peor por más de un peón (`cmDvPaso`, profundidad 18).
    - **Finales: ganar 4 de 5 y salvar 2 de 5** contra la máquina del nivel siguiente, con las reglas de los retos de finales.
    - Sin pistas ni deshacer. Salir de una prueba empezada pregunta antes, también desde «El examen». Si cancela, sigue en la misma posición.
    - En los duelos y en la prueba del plan, «Dejarlo» cuenta una sola vez hasta que empiece el intento siguiente.
    - Datos: `examen.json`, que arma `plan/examen.py`. Los planes están en `plan/planes.json` (se buscan con `plan/planes.py`) y las aperturas, en la tabla `AP`.
    - Los finales salen de partidas entre niveles (`node plan/finales.js`: `busca`, `mide`, `reparte`). Cada uno se juega 12 veces, a 1300, 1700 y 2200,
      y se reparten de fácil a difícil: del 92 % de aciertos en el nivel 1 al 33 % en el 11 al ganar, y del 88 % al 27 % al salvar.
  - **Prueba del plan, última práctica de cada lección** (elegida por Sergio, 1-ene-2027: "Actividad 5 y también examen"; tipo `pa`, `cmPrueba`):
    lo mismo del examen, en corto y **con posiciones del tema de esa lección**: tres planes y una o dos pruebas para jugar. Cada prueba es un ejercicio con su
    medalla: en los planes, cada respuesta equivocada es un error; en las que se juegan, cada intento perdido. El rival es la máquina del examen de ese nivel.
    - **Toda lección nueva la lleva.** Antes de publicar su videoclase: (1) sus aperturas van en `BASE` de `plan/planes.py` y se buscan tres posiciones
      (`python3 plan/planes.py <id> salida.jsonl 600`), que se leen y se copian a `plan/planes.json`; (2) se agrega su bloque a `plan/actividades.txt`: `== id` y una o
      dos líneas entre `desvio |` (aperturas), `gana |` y `salva |` (lo demás), según su tema; (3) en orden, `python3 plan/examen.py --comprobar` y
      `python3 plan/construir.py`. Ninguna posición se repite con el examen ni con otra lección; el programa se detiene si pasa.
    - En teléfonos bajos, la ficha quita el cuadro del artista desde cuatro o cinco prácticas para que todas quepan (`.cmfe.n4` a `.n7`).
    - Aparece en cuanto la lección tiene otra práctica. Ya están las nueve del nivel 1, Italiana, Colle y Petrov y Philidor.
    - Quien ya había aprobado la lección antes de que existiera la prueba la conserva aprobada: queda abierta (`lib`), sin frenar ni bajar el trofeo.
- **Medallas, ejercicio por ejercicio** (lógica aprobada por Sergio, v103; reemplaza los puntos de la v102): bronce (peón), plata (caballo), oro
  (dama) y platino (rey). La rapidez no cuenta.
  - **Oro**: sin un error. **Plata**: un error. **Bronce**: dos. **Sin medalla**: tres o más, o si vio la respuesta; ese ejercicio vuelve a salir al
    final. Cuenta cada jugada equivocada y cada pista (una vez por jugada). Las jugadas que "también son buenas" no cuentan como error.
  - Un ejercicio es: un camino del estudio, un ejercicio del tema, una cara de la trampa, una línea o un final (cada intento perdido es un error).
    La partida comentada es uno solo: cuentan los errores que marca el entrenador. Si se gana antes de las 20 jugadas
    sin pasar el límite, se aprueba; unas tablas antes de 10 jugadas la cierran sin aprobar.
  - **El reto se aprueba cuando todos tienen medalla, y vale lo que el más flojo.** Una medalla ganada nunca baja, tampoco al fallar un repaso, y las
    de antes de la v103 se respetan (`cmG` las traduce).
  - **La ficha muestra un solo total** ("7 de 26 hechos", una casilla por ejercicio pintada con su medalla), nunca "x de 26" por cada medalla: Sergio
    entendió que había que sacar 26 de cada una (v105). **"Subir N a oro"** repite solo los de plata y bronce, también sin haber terminado el reto.
  - **En qué ejercicio vas** (REGLA de Sergio, v110, para los retos de todos los niveles, también los que vengan; `cmBarra`): la tarjeta dice "Ejercicio 8 de 17" (antes "Tu turno") y qué medalla tiene; su raya en la barra
    es más alta, con borde, y parpadea. **El número del título es el mismo** («Reto 3/17» arriba y «Ejercicio 3 de 17» abajo): los dos salen de `cmBarra`. Antes contaba la tanda y confundía.
  - **Qué busca el plan, siempre a la vista** (REGLA de Sergio, 30-dic, para los retos de todos los niveles, también los que vengan): en cada jugada tuya,
    la tarjeta orienta "por dónde van los tiros" sin nombrar la jugada, la casilla ni la pieza que la resuelve ("Su caballo está adelantado. Desarrolla
    apuntándole."). Es parte del enunciado: no es pista ni baja la medalla. En los caminos sale de `estudio/guias/<id>.txt` y **ninguna lección se
    publica sin su guía completa** (`guia.py`, que corre dentro de `construir.py`, se detiene si falta una o si regala la jugada). En los ejercicios
    sueltos sale del tema (`PZ_BUSCA`); las líneas muestran su intención y los finales, si es ganar o salvar tablas. El examen no orienta.
  - **Una jugada buena no es un error** (REGLA de Sergio, 30-dic: "revísalo junto a Stock"): si Stockfish dice que te quita 5 puntos de 100 o menos de
    posibilidades de ganar frente a la del plan, se avisa que también es buena, no cuenta como error y se busca la del plan (`tb`, también de `guia.py`).
  - **Platino** (elegido por Sergio, v105: "Oro a tu ritmo y un examen corto"): todos en oro, sin que sean seguidos, y a los 3 días un examen de 8 al
    azar (`CMPL`; todos si hay menos) sin un solo error, en el repaso o por el botón. Si falla, los oros se quedan y lo intenta al día siguiente;
    si ya llevaba limpia la muestra normal del repaso, el repaso queda aprobado.
  - El repaso sigue pidiendo cero errores. Durante el reto, la medalla junto al título dice cuál lleva el ejercicio de ahora.
  - La lección lleva la medalla **más baja** de sus prácticas y, debajo, **cuántos ejercicios van en oro, plata y bronce y de cuántos** (`.cmqt`,
    pedido de Sergio). El examen no lleva.
  - Se guarda en `p[id].g` (una por ejercicio, 0 a 3), `p[id].pl` (desde cuándo corren los 3 días) y `p[id].m` (4 = platino). Todo pasa por `cmPaso` y `cmPremio`. Se prueba con
    `plan/probar-medallas.py`. No se ablanda sin que él lo pida.
- **Refuerzo** (calendario y puntos en 5.4t) junta los fallos de retos, repasos, ejercicios por tema y partidas analizadas, cada uno **con su razón**.
- **Aperturas: siempre los dos lados**, castigar el error típico y no caer en la trampa. Si Castígalos ya tiene esa trampa, se enlaza.
- **La fuente está en `plan/`** y `camino.json` se genera, no se edita: `estudios.txt` (un estudio por línea y sus prácticas), `peldanos.txt` (cada
  práctica o ejercicio), `posiciones.py`, `duelos.py` (finales para jugar), `trampas.py`, `construir.py`. Lo que está en `peldanos.txt` y no
  aparece en `estudios.txt` es ejercicio; el último de cada escalón es su examen. Si dos prácticas de un estudio piden el mismo reto, se juntan.
- **Agregar algo:** su línea en `peldanos.txt` o `estudios.txt` → sus datos si es final o trampa → `python3 plan/construir.py --comprobar`.
  Stockfish tiene que estar de acuerdo o no se escribe nada; solo revisa lo que cambió (`plan/revisado.json`).
- El progreso guarda su versión (`v:2`). Los seis exámenes viejos valen por los escalones que cubrían (`CMV`).
- **Los ids no cambian ni se reutilizan nunca**: con ellos se guarda el progreso (`ajedrez-camino`), que entra en la copia de seguridad.
  Mover una práctica de un estudio a otro no lo toca. La reserva de ejercicios (`ajedrez-camino-reserva`) no se copia.
- Los ejercicios por tema vienen de Lichess; sin internet se avisa y **no cuenta como fallo**.
- Si un estudio tiene animación propia, se busca con `window.LECCION.tiene(id)` y se abre con `LECCION.abrir(id, alCerrar)`.
- El libro de Sergio se anota por página solo en `plan/`; **en la app no se nombra** (2.4a). **No se copia su texto ni se sube el PDF**, y su usuario de Chess.com no se escribe aquí.

### 5.4q La videoclase de un estudio, en 2D (29-dic, v95)
- Se llama **videoclase** (palabra de Sergio) en todos los botones y portadas, para que se sepa dónde hay una clase para aprender.
- **Un estudio = un solo video** que agota un tema: "si juega esto, respondes esto, y si después esto otro...". Dura lo que pida el tema
  (el Sistema Colle, 12:33). No se hacen lecciones de una sola jugada: un golpe suelto es un ejercicio y va al tablero normal (5.4p).
- **El Colle es el modelo** (Sergio, 29-dic: "que las videoclases se vean como el Colle... como debe quedar"). Toda videoclase, nueva o vieja, lleva
  lo mismo: motor 2D de `animadas/motor.js`, los cuatro estilos con sus botones, voz grabada, capítulos, caminos con nombre y práctica en el
  tablero. **No se publica ninguna con otro formato.** Las tres de antes (Dos Caballos `ulvestad`, `higado` y `stafford`) no le gustaron: se rehacen
  así, empezando por Dos Caballos, y solo siguen en la app hasta que su reemplazo esté aprobado. Sus ids y su progreso no cambian.
- **Una por noche, revisada y publicada sin esperar visto bueno** (Sergio, 30-dic; antes se le mostraba primero). Calidad, no cantidad.
- **Capítulos y caminos**: un capítulo por tipo de respuesta del rival; dentro, cada camino vuelve a la posición de la que sale y su nombre se
  ve sobre el tablero. Botón de capítulos, barra marcada, "Seguir en m:ss" si se dejó a medias.
- **"Ver otra vez"** siempre a la vista y con su letrero: repite el camino que se está viendo; si acaba de empezar, el anterior.
- **"Saltar variante"** (pedido de Sergio: si ya se la sabe, no va jugada por jugada): botón junto al nombre de la variante, sobre el tablero. Va al
  comienzo de la siguiente y sigue andando; en la última, al final. Con teclado, Mayús + flecha derecha. Hasta 350 px de ancho dice "Saltar".
- **Botones con el material de su estilo** (Sergio: "no simples flechas sin más"): Clásico, relieve verde; Neón, tubo encendido; Madera, listón con
  vetas; Libro, grabado a tinta. Llevan las piezas de la app (`ART`): el peón es una jugada, el caballo salta de variante. El color fuerte es solo para
  pausa, saltar y la acción principal. Todo sale de las variables de `BOTONES` (`animadas/motor.js`): un estilo nuevo trae las suyas.
- **Guion ameno** (REGLA de Sergio, 30-dic: "punto importante"; divertido, si se puede): imágenes cotidianas, una sonrisa de vez en cuando, frases cortas
  y preguntas al que mira. Manda la claridad y la exactitud. Guion terminado, `ameno.py <id>` se lo da a Gemini, que sugiere; son comentarios, se elige.
- **Las piezas se TOMAN, nunca "se comen"** (REGLA de Sergio, 30-dic), en guiones, prácticas y textos de la app.
- **Una sola voz por videoclase, dos como mucho** (REGLA de Sergio, 30-dic: oía "muchas voces"). Cada toma salía con otra voz: se graba todo con
  `gemini-3.8-flash-tts`, dos capítulos por toma, y `unavoz.py <id>` mide que todas las tomas suenen a la misma persona.
- **Tono de clase**: con calma, el porqué de cada jugada, un solo acorde suave de fondo. La jugada cae cuando la voz la nombra.
- **Honesto**: si la posición queda pareja o una defensa es buena, se dice. Se enseña también el error propio más común.
- **Tablero plano, en 2D** (Sergio: en 3D las piezas "no se ven muy bien"; la voz y los efectos sí le encantan): las mismas piezas de la app
  (`ART` y `DET`), vistas de frente. Se quedan los efectos: casilla encendida, onda, estela, flechas, sellos y piezas que se rompen.
- **Cuatro estilos para elegir** (le gustaron todos): Clásico, Neón, Madera y Libro. Botón de la paleta, arriba; se cambia con el video andando,
  cada opción se enseña con un trozo de su tablero y la app recuerda la elegida (`ajedrez-video-estilo`). Son la única excepción a los colores
  de 1.7. Un estilo nuevo es una entrada más en `ESTILOS` (`animadas/motor.js`), y las piezas claras y oscuras se tienen que distinguir en él.
- **El audio nunca se mueve solo** (falló en el iPhone de Sergio: la voz se devolvía cada dos segundos). Algunos iPhone dejan pegado
  `currentTime` aunque la voz siga; el video lleva su propio reloj, que arranca cuando suena el audio y solo se corrige con una hora nueva.
  Solo la persona mueve el audio. Se comprueba con `probar-audio.py`, que imita ese iPhone.
- **En el computador no se pausa al cambiar de ventana** (pedido de Sergio, 1-ene): con Alt+Tab, otra pestaña o la ventana minimizada la voz sigue, y al
  volver el tablero va por donde va la voz. En el celular y la tableta sí se pausa al salir de la app. Mientras hay una videoclase abierta la app no se
  actualiza sola. Lo comprueba `pruebas/videoclase-ventana.mjs`.
- **El tablero no se mueve nunca**: sin acercamientos, giros ni sacudidas. La barra nunca queda encima de él.
- **La práctica es en el tablero normal**, nunca dentro del video: "Practicar en el tablero" abre el reto de todos los caminos (5.4p) con las líneas de
  `estudios.json` (5.4o, `video=1`). Si el usuario juega otra jugada casi igual de buena (`tb`, a menos de 0,25) se le dice y no cuenta como error.
- **"Saltar" en la práctica**: por tu cuenta lleva a la jugada clave. En el reto solo salta lo que ya jugaste sin error en otro camino, y la clave
  siempre se juega: así no se repite lo sabido y el reto sigue midiendo de verdad (`estSalto`).
- **Hacer un estudio**: guion en `estudio/animadas/guiones/<id>.txt` (formato explicado en `estudio.py`) → `estudio.py --jugadas <id>` (Stockfish:
  tus jugadas buenas, los errores del rival de verdad, nada sin marcar) y `coherencia.py <id>` (que la voz nombre lo que se mueve y los rayos salgan de una pieza que llega; sus avisos se leen a mano) → `estudio.py <id>` (voz por capítulo, transcrita y comparada con el guion)
  → `casillas.py <id>` (vuelve a oír cada capítulo y compara las casillas dichas con el guion: así se halló un "efe cinco" por "e cinco")
  → `publicar.py AAAA-MM-DD <id>` → sus caminos en `estudio/lecciones.py` y `construir.py 17 <id>` → `probar.py` (390x760, 844x390 y una vez
  `--entero`) y `probar-audio.py` → sus preguntas (5.4w). El motor es `animadas/motor.js`, a mano y sin librerías: no hay que juntar nada.
- **Archivos**: `animadas/indice.json`, `animadas/<id>-<resumen>.json` y `voz/lecciones/<id>-<resumen>.m4a` (56 kbps, unos 0,4 MB por minuto). El
  resumen cambia con el contenido: nunca se reusa un nombre. La base del audio está en una sola constante, `VOZ_LECC`, siempre relativa.
  El .m4a nuevo no va a GitHub: después de `publicar.py`, `sh nube/subir.sh voz/lecciones/<id>-<resumen>.m4a` (0.2).
- **Voz**: Gemini, voz Puck; el plan gratis da unas 10 tomas al día por modelo y un estudio usa una por capítulo.
- Guion, voz y dibujo propios: de los canales y del libro se toma el tema, no el material.
- **Para otras partes de la app**: `LECCION.tiene(id)`, `lista()`, `vista(id)` y `abrir(id, alCerrar)`. Visto en `ajedrez-animadas`; por dónde iba, en
  `ajedrez-video`.

### 5.4w Videoclases con preguntas, orden y calma (1-ene)
Pedido de Sergio: los videos "a veces van muy rápido", falta "una guía del orden" y un espacio para pensar; quiere elegir entre cinco jugadas y luego escribirla. Aprobado con
«Castiga errores» como modelo ("Sí, en todas"). **Toda videoclase, nueva o regrabada, lleva preguntas.**
- **La clase se detiene antes de la frase que dice la jugada** y pregunta. Primero cinco segundos sin opciones («Ya la tengo» los salta); después se contesta. La voz no se regraba: el
  motor dibuja según el segundo del audio.
- **Tres niveles por lección**: elegir entre cinco jugadas, tocarla en el tablero y escribirla (R D T A C). Dos aciertos seguidos a la primera suben; un fallo baja uno. Sin castigo.
- **Las cinco opciones son legales** y cada una tiene su comentario, que dice lo que de verdad pasa. Una jugada que pierde 5 puntos o menos de 100 «también sirve» y no cuenta como error. Si
  falla, el tablero muestra la mejor respuesta del rival y se vuelve a intentar; «Ver la respuesta» siempre está.
- **Ninguna opción absurda** (REGLA de Sergio, 1-ene: "hay opciones loquísimas... coteja con Stockfish y el otro motor"). Vale para toda pregunta con opciones de la app. Una opción equivocada
  pierde como mucho 15 puntos de 100 más que la segunda mejor jugada, o está entre las ocho mejores. Solo una por pregunta puede perder más: la **tentación**, el error que la gente sí comete
  (marcada con `?` en vez de `-`). Nunca regalar la dama o una pieza porque sí. Lozza da la segunda opinión; si no coincide con la respuesta, decide Stockfish a 18 de profundidad.
  `estudio/preguntas.py` lo comprueba y se detiene si algo no cumple.
- **El lugar de la correcta cambia al azar cada vez** y nunca se repite dos veces seguidas (Sergio: "siento que estás poniendo siempre la a").
- **Franja del orden** sobre el tablero: las últimas jugadas del camino, numeradas, y la actual marcada. Cada pregunta enseña los **pasos** de la lección y en cuál va, con las palabras de su ficha cuando la tiene (5.4v).
- **La voz va a su velocidad normal y la calma viene del silencio** (REGLA de Sergio, 1-ene: más lenta "termina sonando muy robótico... la voz puede ir normal, pero respirando"). Nunca se estira ni se
  cambia `playbackRate`.
- **Primero la voz con sus silencios, después el video** (REGLA de Sergio, 2-ene: con el reproductor detenido "se ve mal que la torre quede moviéndose en el aire" y la voz "queda media cortada").
  `estudio.py` separa cada toma en oraciones completas por sus silencios reales, las vuelve a oír contra el guion («REVISAR» = oírla a mano) y las junta con aire: 1 s entre oraciones, 1,4 s después
  de una jugada, 1,7 s después de una pregunta y 2,2 s al cambiar de variante (`RESPIRO`). El corte cae dentro del silencio, sin comerse el final de ninguna palabra. Las jugadas se calculan sobre ese
  audio: la pieza llega a su casilla mientras la voz la nombra, antes del silencio. El reproductor no se detiene nunca por su cuenta, salvo en las preguntas. Estas clases llevan `"calma":1`.
- **Nada se oye que no esté en el guion** (Sergio, 2-ene: en «Cómo pensar» se coló «calma, slow…», la indicación de ritmo que la voz leyó en alto al comienzo de dos tomas; esa clase se queda así por ahora). `estudio.py` quita
  esos trozos del comienzo y lo dice. **Antes de publicar toda clase**: `oir.py <id>` transcribe el audio terminado y lo compara con el guion. Ningún «REVISAR» ni diferencia se deja pasar sin oír ese trozo.
- **Rehacer una clase sin gastar voz**: copiar sus tomas a `$TRABAJO/voces` → `estudio.py --armar <id>` → `casillas.py`, `publicar.py`, `preguntas.py`, `subir.sh` y la prueba.
- Lista: «Cómo pensar». Faltan «Piezas seguras», «Castiga errores» y «Apertura del Alfil», que aún se detienen con `aire` (lo mide `preguntas.py`) y por eso conservan «Ritmo: Con pausas / Seguido» en la
  paleta. En las demás esa opción no sale. Las preguntas se pueden apagar en todas.
- Al final, cuántas acertó y «Repasar» solo las que falló. «Seguir» recupera las respuestas de esa vuelta. Empezar desde el principio limpia el resumen y conserva el nivel. Volver a un tramo conserva la vuelta.
- **La pausa no mueve el audio** (5.4q): se detiene y sigue desde donde iba. Solo al volver a una posición por decisión de la persona cambia la hora.
- **Hacerlas**: `estudio/preguntas/<id>.txt`, de 12 a 16 preguntas repartidas en toda la clase, de las jugadas que enseñan el plan → `python3 estudio/preguntas.py <id> --ver` (Stockfish mira todas
  las jugadas; se lee que cada comentario coincida) → queda `animadas/preguntas-<id>.json` y `"pr":1` en el índice. **Siempre después de `publicar.py`**: al regrabar cambian las horas y la
  videoclase queda sin preguntas hasta correrlo otra vez.
- **En el guion, cada jugada clave va en su propia frase**: si la voz dice dos en la misma, no se puede preguntar por la segunda.
- Se guarda en `ajedrez-video-preguntas` (pasa entre aparatos, `avances.js`) y `ajedrez-video-ritmo` (de cada aparato). Prueba: `node pruebas/videoclase-preguntas.mjs <id>`.

### 5.4f Video quieto: nada se mueve mientras pasa el video
- **El tablero tampoco se acerca ni se aleja** (29-dic, lo pidió Sergio): en el golpe solo se oscurece
  lo que está lejos. Se mueven las piezas, nunca la cámara. Vale también para las videoclases.
- Cada zona del video tiene **alto fijo**: barra de arriba (38 px), nombre de la variante y
  jugada (30 px, una sola línea; si el nombre es largo se corta con "…"), tablero, caja del texto
  y botones (52 px). El tablero se calcula con el alto de la pantalla y **no depende del texto**.
- La caja del texto ocupa el espacio que sobra (mínimo 122 px) y su tamaño no cambia con lo que
  diga. Si un texto no cabe, **se achica la letra** (hasta 11 px) en vez de empujar al tablero o a
  los botones. Nunca hay que deslizar.
- En horizontal es igual: tablero a la izquierda y la caja del texto llena la columna derecha.
- **Prueba obligatoria** (`prueba-video-quieto.py ANCHO ALTO apertura`): recorre un video y
  revisa que el tablero y los botones estén siempre en la misma posición y que ningún texto se
  salga. Se corre en 390×844, 375×667, 844×390 y 667×375.

### 5.4e Castígalos en video y repaso
- Cada trampa tiene su video con el mismo formato de las videoclases: portada (nombre y qué
  se castiga), las jugadas con su rótulo o su nota, **el error del rival en rojo** (rótulo y
  casillas), el castigo jugada a jugada y la idea al final.
- **Repaso en video** (botón en Castígalos): pasa todas las trampas de una en una, con
  "Continuar: 2 de 20 · …" (de una en una); la lista deja ver cualquiera (▶) o practicarla (↻).
- Al practicar una trampa, el botón ▶ "La trampa en video" la muestra sola.
- Catálogo ampliado a 20 trampas. Nuevas: Trampa del Elefante (Gambito de Dama), Trampa
  Lasker (Albin, coronación en caballo), Trampa Mortimer (Española), Trampa Halosar
  (Blackmar-Diemer), Caña de pescar (Berlinesa), Mate ahogado en la Caro-Kann y Petrov copiona.
  Cada una se comprobó con Stockfish: la jugada marcada como error cambia la evaluación a
  favor de quien castiga y la posición final es ganadora (o mate).

### 5.4b2 Niveles de la máquina
- **11 niveles**, los mismos en Jugar y en Juego guiado, en una sola lista: número, nombre y Elo.
  El Elo **siempre se presenta como aproximado** ("≈"): sale de partidas entre motores.
- Todos usan Stockfish. Los bajos miran pocas jugadas y se equivocan más; los altos ven más lejos.
  Menos el Máximo, van **por profundidad y no por tiempo**, para jugar igual en cualquier teléfono.
- Se guarda el Elo del nivel, no su número. Lo guardado antes se convierte solo: Fácil → Casual
  (≈ 1000), Media → Intermedio (≈ 1500), Fuerte → Máximo.
- Si se cambia un parámetro, **se vuelve a calibrar** (`niveles/README.md`).

### 5.4c Juego guiado (reemplaza a "Mi plan")
- Juegas contra la máquina (eliges color y nivel antes de la primera jugada). **Después de
  cada jugada tuya** el entrenador dice, en una tarjeta y en voz, qué tal fue y por qué.
- **Nunca adelanta jugadas**: habla solo de la jugada hecha y de lo que dejó. No dice "juega
  tal cosa"; si había algo mejor dice "había algo más preciso" o "se te escapó una jugada
  fuerte con captura/jaque", sin nombrarla.
- Qué mira: calidad según Stockfish (la mejor, excelente, buena, imprecisa, error, error
  grave, brillante); qué hizo la jugada (enroque, desarrollo, centro, captura o cambio,
  jaque, ataque a una pieza, ataque doble, columna o flanco que se abre); avisos (dama muy
  temprano, rey que pierde el enroque); qué descuidaste (la pieza que el rival puede ganar,
  peligro de mate); y las fases, una sola vez (terminaste la apertura, medio juego, final).
- Si la jugada es mala, primero lo bueno que tenía ("Desarrollas el alfil, pero…") y luego
  lo que descuidaste. Máximo tres frases.

### 5.4r Videoclase del día y pendientes (30-dic, v110; 31-dic, v129)
- **Una al día y en orden** (REGLA de Sergio, 31-dic). La ventana anuncia la primera sin ver en el orden de El Ascenso. Si ya terminó una hoy, la siguiente
  se anuncia mañana. **Una ya hecha que va más adelante no se anuncia** hasta que estén publicadas todas las de antes (así espera el Sistema Colle);
  en El Ascenso sí se puede abrir. Los laboratorios no cuentan. La fecha en que se terminó cada una va en `ajedrez-videofecha`.
- **Mientras esa quede sin ver, la ventana sale cada vez que se entra a la app** (Sergio, 31-dic: "que siempre me aparezca cuando entro"). Al verla hasta
  el final deja de salir. "Entrar" es abrirla o volver tras 5 minutos fuera. "Más tarde" la quita hasta la próxima entrada.
- El botón "Mírala ahora" lleva a El Ascenso con esa lección a la vista. Código: `vdCual` y `vdDia` en `index.html`.
- Si no hay videoclase que toque, avisa del primer reto a medias de las ya vistas, una sola vez al día (`ajedrez-videodia`).
- Nunca interrumpe un reto, una partida con reloj, un video ni otra ventana. Si hay versión nueva, espera a que se aplique.
- **Las videoclases se publican al terminarlas y revisarlas** (Sergio: "no esperes que yo te diga que publiques"), una por noche.
- **Los domingos no se publica videoclase** (REGLA de Sergio, 31-dic): el cupo de voz de ese día es para el «Maestro de la semana». El orden sigue el lunes.
  Si quedó una sin ver, la ventana la recuerda también el domingo, después de la ceremonia del maestro.

### 5.4s Trofeos y premios (30-dic, v116)
- Pedido de Sergio: terminar una lección "fue como si nada". Quiere un trofeo por lección, ir platinándolo todo y ganarse algo.
- **Un trofeo por lección** (`trN`, dibujo `trSvg`). Se va llenando con sus ejercicios, sale en **bronce** al tener todas sus prácticas con medalla y vale lo que la
  más baja: plata, oro (con laurel) y platino (con corona). **No cambia cómo se ganan las medallas** (5.4p) ni las ablanda: se calcula de ellas. Ver la videoclase no lo llena.
- **Copa del nivel**: todos los trofeos de sus lecciones (sin laboratorio) y el examen aprobado. Vale lo que el trofeo más bajo.
- **Todo lo ganado se celebra** (`trPinta`): al aprobar un reto, el trofeo que se llena o que sube; en un ejercicio suelto, su medalla; al terminar una videoclase por primera vez,
  el trofeo que espera. Rayos, confeti y fanfarria solo al ganar; con "reducir movimiento", sin animación. Siempre dice qué falta para el siguiente.
- Lo ganado y no celebrado sale **al abrir la app**, una sola vez, antes que la videoclase del día (`trEntra`).
- **Premios que se usan**: nueve tableros de colores (`TRT`), por trofeos, oros, platinos o copas. El primero llega con el primer trofeo. Cambian `--lt` y `--dk`, así que
  valen en todos los tableros de la app (1.7) y en los tres estilos; la videoclase conserva los suyos. El original siempre se puede volver a poner.
- **Vitrina en mosaico** (31-dic, v137, pedido de Sergio: que no haya que pasar páginas): Estudiar, pestaña Trofeos. Los 131 trofeos y las 11 copas en una sola
  pantalla, seguidos por nivel; cada nivel tiene su color y empieza con su copa numerada. 11 por fila en el teléfono, 24 en horizontal y 18 en el computador: si se agregan
  lecciones, revisar que sigan cabiendo. Los ganados brillan con el color de su medalla; los que van a medias llevan su barrita. No cabe el nombre: se ve al tocarlo. El trofeo también sale en la lista de El Ascenso y en la ficha de la lección.
- **Trofeos de la mesa** (31-dic, v139): cada trofeo es una pieza 3D de bronce, plata, oro o platino, y la copa de nivel lleva su número (`mesa/`, 35 imágenes; se rehacen con
  `mesa/trofeos.py`). Por ganar, la pieza sale oscura y se llena de metal desde abajo. La pieza es la primera figura de su miniatura.
- **Miniatura propia** (pedido de Sergio: "en cada uno haya como una miniatura bien interesante de ajedrez"): al pie del trofeo grande va una plaquita de madera de 3x3 con la idea
  de su lección (tabla `TRE`, dibujo `trEsc`), con los colores del nivel (`TRB`). Ninguna se repite. Una lección nueva lleva su línea en `TRE`. Por debajo de 90 px no sale.
- **Un gran maestro acompaña a algunos** (49 trofeos y las 11 copas, `TRGN`): sale como botón debajo del trofeo y abre su ficha.
- `ajedrez-trofeos` guarda lo ya celebrado y se junta entre aparatos (5b.4): **un trofeo nunca se pierde**. El tablero puesto (`ajedrez-tablero`) es gusto de cada aparato.
- Un premio nuevo es una línea en `TRT`; sus ids no cambian. Lo revisa el tramo `trofeos`; las demás pruebas apagan la ceremonia de la entrada con `window.__sinTrofeos`.

### 5.4t Refuerzo con calendario y puntos (30-dic, v117)
- Pedido de Sergio, aprobado con "Sí, hazlo así". Reemplaza la lista sin fechas.
- **Cada fallo vuelve a 1, 3, 7 y 21 días** (`RFV`). Pasar las cuatro vueltas lo saca, y solo regresa con fallos nuevos. Fallar una lo devuelve a la primera, al día siguiente.
- Sale de los retos fallados, los temas flojos en ejercicios y los errores de las partidas analizadas (`rfCand`), siempre con su razón. Los repasos de las lecciones siguen a los
  3, 10 y 30 días (5.4p) y se muestran primero.
- **Unos 10 minutos al día**: cinco cosas como mucho (`RFMAX`); lo demás pasa al día siguiente. Un refuerzo es corto: 3 ejercicios o caminos, o 1 final, línea, cara o partida.
  No toca las medallas ni abre o cierra retos.
- **Domingo**: 10 ejercicios de los tres temas más flojos. Se guarda uno por uno; ese día solo.
- **Puntos**: 10 sin errores, 5 con uno, 0 con más o viendo la respuesta; en el del domingo, por cada ejercicio. Un repaso aprobado da 10. **Solo suma lo que toca, una vez
  por tema y día**: no se puede inflar. Los puntos son de Refuerzo; las medallas de los retos siguen sin puntos.
- **Medalla de la semana** (lunes a domingo): bronce 100, plata 180, oro 260 (`RFM`). **Piezas de colores** con el total: 300, 800, 1500, 2500 y 4000 (`TRZ`), en Trofeos, Premios.
- Se guarda en `ajedrez-refuerzo`: `i` (cada tema) y `h` (puntos por día y tema). El total siempre se calcula de `h`; así dos aparatos no cuentan doble. Lo revisa el tramo `refuerzo`.

### 5.4u Maestros: historia y álbum (31-dic, v120)
Pedido de Sergio: al tocar a un gran maestro, saber quién es y qué logró, «como ir desbloqueando», según el nivel.
- **Todo dibujo de un maestro se toca** (`data-gr`): en el cuadro del nivel, en su trofeo, en la copa, en la videoclase del día y en el álbum. Abre `gmAbre(id)`: nombre, país y años, una frase, reseña corta, tres logros, «Qué aprender de él» y el botón «Su lección».
- **Los datos se comprueban con una fuente** antes de escribirlos en `MGR`. Un maestro nuevo lleva su línea completa, su lección y su dibujo (5.4p). Se escribe con palabras sencillas.
- **Se reparten por nivel** (`MNV[n].j`): el primero llega con el primer trofeo del nivel, el segundo con la mitad y el tercero con todos. Al terminar los once niveles están los 26. Lo ganado no se pierde (`gm-<id>` en `ajedrez-trofeos`, se comparte entre aparatos).
- **Por ganar**: el nombre y los años siempre se leen; el retrato va en gris con candado y dice qué falta. La historia se abre al ganarlo.
- **Su partida** (v121): una partida real de cada maestro, jugada en el tablero de la app, con texto en los momentos clave. Vive en `grandes/partidas.json`. Antes de agregar una: bajarla de una base de partidas, comprobar que cada jugada es legal y revisar los momentos con Stockfish. Cada texto dice solo lo que se ve en esa posición.
- **Juega como él**: dos o tres momentos de esa partida donde hay que encontrar su jugada. Una jugada buena según Stockfish no cuenta como error («también es buena, pero Tal jugó otra»). Al segundo fallo se marca la pieza. No da medallas ni puntos: solo el visto en su ficha (`gmj-<id>`).
- **Sección «Álbum»** (31-dic, v130; Sergio: «una sección que diga Álbum… y que según avanzo se vayan desbloqueando»): quinta pestaña de Estudiar. **Es un mosaico, como un álbum de láminas de fútbol** (31-dic, v136; Sergio: «chéverísimo que aparecieran todos ahí… laminitas que uno va abriendo»): las 26 a la vista en una sola pantalla, sin páginas, 5 por fila en el teléfono y 10 en horizontal y computador. Cada una lleva su número y el color de su nivel (`gmLam`). Estados: **por ganar** (gris, con lo que lleva de lo que pide, «1/5», y su barra), **sobre que espera el domingo** (apagado, con la fecha), **sobre por abrir** (se mueve y dice «Ábrelo»), **pegada** (a color, borde de lámina) y **dorada** (con brillo). El último casillero dice cuántas tiene y qué falta para el próximo sobre.
- **El sobre se abre tocándolo** (v136): se rasga y sale la lámina, en la ceremonia del domingo o después desde el álbum. `gmv-<id>` guarda que ya se abrió. Con "reducir movimiento" sale sin animación. Un punto dorado en la pestaña avisa que hay un sobre por abrir. Los maestros no son paradas del camino ni están en Premios.
- «Su lección» solo aparece si la lección ya está a su alcance (su nivel o uno anterior). 
- La flecha de volver lleva al Álbum, con la ficha de ese maestro encima.
- **Los domingos** (31-dic, v132, regla de Sergio): los trofeos ganan al maestro y queda en espera; cada domingo se desbloquea uno, en orden, con su ceremonia. El primero de todos llega enseguida. Mientras espera, su tarjeta dice «Ya te lo ganaste» y la fecha. `gmTurno` guarda `gme-<id>` (día en que lo ganó), `gm-<id>` (desbloqueado) y `gms-<domingo>` (el de esa semana).
- **Maestro de la semana**: el que se desbloqueó el domingo; si no había nadie en espera, uno de los suyos que aún no sea dorado. Va arriba del Álbum con la cuenta regresiva hasta el domingo y el botón «Estudia su partida». Si se acaba la semana no se pierde nada: solo el sello de esa semana (`gmx-<id>`).
- **Acompaña los análisis**: sale con su retrato mientras se analiza, en el resumen y en cada error propio, con lo que se aprende de él. Son enseñanzas y datos comprobados, nunca frases puestas en su boca. En pantallas bajas se quita para que todo quepa.
- **Estudia su partida** (antes «Adivina la partida»; Sergio, 31-dic: «uno no adivina, uno está estudiando». Esa palabra no se usa en la app): hasta 20 jugadas de su partida real, desde su lado. 3 puntos si juega lo mismo, 2 si es otra buena según Stockfish, 1 al segundo intento y 0 si pide verla. Al terminarla, su lámina se vuelve dorada con el puntaje sobre 100 (`gmd-<id>`, se guarda el mejor). Las otras buenas vienen calculadas en `partidas.json` (`g`: primera jugada que se pregunta y la lista de cada una): una partida nueva las necesita.
- **El domingo no hay videoclase** (regla de Sergio): la voz de ese día es para el Maestro.

### 5.4v Para recordar: la ficha de cada lección (1-ene-2027)
- Pedido de Sergio: las videoclases enseñan pasos («cuando te atacan algo hay cuatro curas») y después se olvidan. Cada lección con videoclase tiene su **ficha**: de una a tres
  listas cortas y numeradas, con las palabras de la clase, una posición del video con flechas y una nota.
- **Se abre** desde la hoja de la lección («Para recordar»; en el celular, el botón «Ficha» junto a la videoclase), al terminar la videoclase («Ver la ficha para recordar») y en
  Tu día («Tus fichas»). Las flechas pasan por las de las videoclases ya vistas o empezadas.
- **La información está siempre a la vista** (REGLA de Sergio, 1-ene: "destapar, tapar y abrir otra vez no sirve de nada... la idea es que esté la información"). No hay modo de prueba, y el título afirma, no pregunta («Te atacan una pieza: las cuatro curas»). Su único botón, en cristal (1.5b): **«Volver a oírlo»** abre la videoclase y ofrece seguir en ese tramo.
- **Nunca sale durante un reto ni un examen**. En el examen no se abre; con un reto a medias, pregunta si lo dejas («¿Dejar el reto?») y lo cierra antes de enseñarla. Se comprueba al abrir y al terminar de cargar, incluso desde Refuerzo, «Tus fichas» y el final del video.
- Datos en `fichas.json`; el formato está en `estudio/fichas.py`. Cada paso lleva una a tres palabras (las usa también el video) y un detalle de 62 letras como mucho. De dos a cinco pasos por lista.
- **Toda videoclase nueva lleva su ficha** antes de publicarse: se escribe en `fichas.json` y se corre `python3 estudio/fichas.py` (falla si falta una, si el tramo ya no existe o si no cabe),
  también al volver a grabar una. Las pantallas las revisa el tramo `fichas` de la auditoría.

### 5.5 Jugar con la voz
- Español de Latinoamérica: "y cuatro" = e4, "be larga", "se" = c, "reina", "se la come",
  "me enroco", "de una", "hágale"…
- Cada jugada dicha se confirma con una tarjeta grande y 5 s de cuenta regresiva: "no" /
  "para" la cancela; si no se dice nada, se juega.

---

### 5.6 Cómo termina una partida
- Termina sola en: **jaque mate**, **ahogado**, **material insuficiente**, **repetición** (la misma
  posición tres veces) y **50 jugadas** de cada bando sin capturas ni movimientos de peón. Las tablas
  no se reclaman: la app las pone.
- Repetición como la FIDE: cuentan el turno, los enroques y la captura al paso solo si se puede hacer.
- Material insuficiente: solo cuando **ninguno** puede dar mate ni con ayuda (rey solo, rey y una pieza
  menor, alfiles todos del mismo color). Dos caballos contra rey siguen jugando.
- Vale en Jugar, Juego guiado y lo que sigue tras una línea completa. **Nunca** corta un ejercicio, un
  análisis ni una línea que se está grabando.
- Se anuncia igual siempre: aviso sobre el tablero, estado de arriba, voz y, en Jugar, una tarjeta con
  el motivo y el resultado en el lugar de las opciones de rival (Otra, PGN, Guardadas, Analizar).
- Deshacer, o mover desde una jugada anterior, reabre la partida.

### 5.7 Hoja "Partida": reloj, PGN y rendirse
- **Rendirse** pide confirmar. Contra la máquina te rindes tú; moviendo los dos, el que tiene el turno.
- **PGN** estándar (jugadas en inglés, fecha, resultado, y FEN si no empezó en la posición inicial):
  se copia o se guarda en un archivo (en el teléfono, con la hoja de compartir).

### 5.8 Reloj (opcional, solo en Jugar)
- 1 min, 3 + 2, 5 min, 10 min y 15 + 10. Se recuerda para la partida siguiente; de fábrica, sin reloj.
- Arranca con la primera jugada. Se para si la app no está a la vista, con una ventana encima, o al
  repasar jugadas mientras piensa la máquina. Deshacer devuelve también el tiempo.
- Con menos de 20 s muestra décimas en rojo, y la máquina se apura cuando le queda poco.
- Si se acaba el tiempo gana el rival, salvo que no le queden piezas para dar mate: tablas.

## 5c. Aprender: que la app se acuerde de ti
Todo se guarda en el teléfono y entra en la copia de seguridad (claves `ajedrez-repaso`,
`ajedrez-hoy`, `ajedrez-racha`, `ajedrez-repertorio`, `ajedrez-mis-errores`, `ajedrez-err-srs`).

### 5c.1 Repaso inteligente de aperturas
- Cada línea que practicas guarda **en qué jugada fallaste** y **cuándo toca repasarla**.
- Cajas: 1, 3, 7, 14, 30 y 60 días. Si la terminas **sin fallar**, sube de caja; con un solo
  fallo (o una pista) vuelve a **mañana**. **Dominada** = caja 3 o más (pasó 3 repasos seguidos).
- Al terminar la línea el aviso dice: "la repasamos mañana", "próximo repaso en 7 días" o
  "¡dominada!".
- **Sorpresa** saca primero (6 de cada 10 veces) una línea **vencida** para repasar, con el
  letrero "Repaso: …". Si no hay vencidas, prefiere tu repertorio.

### 5c.2 Tu estudio (tarjeta en el inicio; reemplaza a "Hoy" desde la v137)
- Regla de Sergio (31-dic): «que mi progreso esté asociado más bien con el estudio», con haber visto el video y hecho sus partes. El plan de antes
  (repasar, video, ejercicios, guiada) ya no existe.
- La tarjeta muestra **la lección en que va**, cuánto lleva de su nivel y sus partes: la videoclase y cada práctica (hasta cuatro a la vez, alrededor de la que
  sigue). Verde con visto: hecha. Con borde: la que sigue. Cada una se toca y lleva a lo suyo.
- **Qué cuenta** (`prPartes`): la videoclase, solo si ya existe y se vio hasta el final; cada práctica aprobada; y el examen de cada nivel. Lo que está en
  preparación y el laboratorio no cuentan. Una práctica a medias suma a la barra, pero no a las partes hechas. Al publicar una videoclase nueva el total sube.
- **La racha** suma el día en que se termina una parte: una videoclase, una práctica, un repaso o un refuerzo (`hoyMark("est")`). Los ejercicios sueltos no.
- El inicio sigue cabiendo sin deslizar en todos los tamaños.

### 5c.3 Videos que preguntan
- En cada "¿Y si…?" y cada celada, antes del castigo el video **se detiene**: "¿Cómo lo castigas?
  Toca la jugada en el tablero" (toca la pieza y luego la casilla; el tablero se marca en amarillo).
- Si aciertas: "¡Exacto!" y sigue. Si fallas: destello rojo, "No es esa. Mira el golpe", y esa
  posición **pasa a tus ejercicios** para repasarla mañana. ▶ muestra la respuesta (no salta).

### 5c.4 Tus errores como ejercicios
- Las jugadas malas de tus partidas analizadas (y las preguntas de video que fallaste) se vuelven
  ejercicios: "De tu partida contra Pedro: jugaste Cc3". No cambian tu nivel. La jugada sale de la partida analizada, no de la que está en pantalla.
- Se repasan con las mismas cajas (aciertas: se alejan; fallas: vuelven mañana).
- Salen mezclados con los ejercicios normales (3 de cada 10 si hay pendientes) y con el botón
  "Practicar mis errores" en Mi progreso.

### 5c.5 Repertorio y Mi progreso
- **Mi progreso** (botón en la tarjeta del estudio) abre en **Estudio** (v137): porcentaje y partes hechas, videoclases vistas, prácticas aprobadas, racha,
  una barra por nivel y el botón para seguir. En **Errores**: nivel en ejercicios, aciertos de los últimos 30. En las demás: líneas dominadas por apertura, cuántas por repasar, tus errores por tipo (material que
  dejas, mejores que no ves, golpes que permites, temas de ejercicios donde más fallas) y el
  **repertorio**.
- **Repertorio**: tocas una apertura: ♔ con blancas, ♚ con negras, otra vez para quitarla.
  Sorpresa y los videos al azar la prefieren (y Sorpresa pone tu color).

## 5b. Ejercicios

### 5b.1 De dónde salen (no se elige ni se muestra)
- **Siempre un poco por encima de tu nivel**: se busca entre +20 y +220, lo más cerca posible
  de +100. Se piden a Lichess de a 30 y se guarda una reserva en el teléfono (sirve sin internet).
- **No hay botón de fuente.** Los ejercicios salen solos, cerca de tu nivel. Casi siempre de
  Lichess (miles, con dificultad real); a veces (3 de cada 10) un Clásico, si queda uno sin
  hacer cerca de tu nivel. Abajo solo se ve tu nivel, la dificultad y cuántas jugadas son.
- **Nunca se repiten**: la app recuerda los últimos 3000 ejercicios que viste; si Lichess
  manda uno ya visto, pide otro.
- Sin internet: la reserva, luego Clásicos sin hacer y, si no quedan, mate en 1.
- Clásicos: combinaciones de partidas célebres que traen los libros clásicos (Morphy,
  Anderssen, Steinitz, Lasker, Rubinstein, Botvinnik, Fischer…) y estudios (Saavedra, Réti).
  No se copian libros de ejercicios modernos (Polgar, Reinfeld, el Método por pasos…): tienen
  derechos de autor, aunque el libro esté comprado, porque la app es pública.

### 5b.2 Cómo entra un ejercicio clásico
- Se saca de la partida con Stockfish: **solo es ejercicio si la jugada de la partida es la
  única buena** (la segunda mejor no gana) y cada jugada tuya de la solución también lo es.
  Si hay dos caminos buenos, ahí termina el ejercicio. Las partidas se comprueban jugada por
  jugada antes de usarlas (scripts en la carpeta `clasicos/` del repositorio).
- Dificultad estimada: más jugadas tuyas, sacrificio y jugada tranquila (sin jaque ni
  captura) la suben; mate en una la baja. Niveles: **Básico** (<1200), **Intermedio**
  (1200–1599), **Difícil** (1600–1999), **Experto** (2000+).

### 5b.3 Tu nivel (elo de ejercicios)
- **Cada ejercicio cuenta una sola vez, con el primer intento.** Un error, pedir Pista o ver
  la Solución = ejercicio perdido, aunque después lo termines. Equivocarse varias veces no
  resta más de una vez, pero nunca suma.
- Lo que sube o baja depende de la dificultad (fórmula Elo): resolver uno difícil suma mucho;
  resolver uno fácil suma casi nada; fallar uno fácil resta mucho.
- Los primeros 20 ejercicios mueven el nivel más rápido (K 40) para encontrar tu nivel;
  después K 24. Nunca baja de 400. El cambio se ve al terminar: "¡Resuelto! (+28)".
- La voz anuncia "Juegan blancas/negras" al empezar (sección 3).
- **"Tu nivel"** (debajo del ejercicio) abre una hoja para fijar el nivel a mano (después
  se mueve con K 24). Desde ahí también se llega a "Tu cuenta" (5b.4).
- El progreso vive en el equipo. **Borrar el ícono de la pantalla de inicio borra todo en el
  iPhone**: nunca pedir que se borre sin avisar que primero guarde la copia o entre con su correo.

### 5b.4b Sin espacio en el aparato (1-ene-2027, v150)
- Si algo no cabe, se sueltan las reservas que se vuelven a bajar (`ajedrez-cache`, `ajedrez-pz-reserva`, `ajedrez-camino-reserva`). Si ni así cabe, lo nuevo
  queda en memoria, sale «Tu avance no se está guardando» y se reintenta con cada guardado o al tocar el aviso. Todo lo que se guarda pasa por `store.set`.

### 5b.4 Tu cuenta: un solo avance en todos los aparatos (30-dic, v115; con correo desde el 31-dic)
- Pedido de Sergio: lo que avanza en el computador y en el celular se complementa. **Nunca uno reemplaza al otro.**
- Hoja "Tu cuenta" (menú, Mi progreso y Tu nivel): "Entrar con Google" asocia el avance al correo, y la copia en un archivo.
  La copia también **se junta**; ya no reemplaza.
- `avances.js` une dos avances y no toca pantalla ni red. Con `base` (lo último en que coincidieron) suma los contadores y respeta lo
  borrado; sin ella, queda lo mejor de cada uno y no se borra nada. Una medalla nunca baja. Prueba: `node pruebas/avances.mjs`.
- El intento de examen en curso queda solo en ese aparato (`ajedrez-examen-pendiente`). Si se interrumpe, al volver al examen se anota el fallo. Solo se comparte el resultado definitivo. Si otro aparato reinició por un cero provisional antiguo, se conserva el acierto que lo corrigió.
- **Una clave nueva de `localStorage` que sea avance se agrega a la tabla `K` de `avances.js`** con su forma de unirse (y a `NBB` si suma o
  se puede borrar). Las que son gustos del aparato (estilo, voz, sonido, pantalla) o la partida abierta no se comparten.
- `nube-avances/` es el guardado en Cloudflare, aparte de la app. Solo guarda el texto y su versión: si otro aparato escribió antes, la app
  lee, une y vuelve a mandar. Conserva por separado los últimos 7 días con cambios. `cuenta.js` tiene su dirección y el «ID de cliente» de Google; si falta uno, entrar no se muestra.
- La app junta al abrir, al volver a ella, 4 segundos después de un avance y cada 2 minutos. Sin internet no molesta: lo hace al volver.
- **Escribir un correo nunca basta para ver un avance**: Google lo confirma y el guardado revisa la firma. La cuenta es la persona en Google, no el texto del correo.
- Entrar: la app inventa un secreto y Google recibe solo su resumen; vuelve a `entrar.html`, que lleva la credencial al guardado, y la app recoge
  la sesión con el secreto. Así sirve en la app del ícono del iPhone, que no comparte nada con Safari. Si la ventana no es del mismo navegador, muestra un
  número que debe coincidir con el de la app: evita que un enlace ajeno abra tu cuenta en otro aparato. No quitar ese paso.
- La sesión y el secreto nunca van en la copia (`BK_NO`), en el repositorio ni en una dirección. Salir, o una sesión vencida, no borra el avance del aparato.
  Si el aparato ya tuvo otra cuenta, pregunta antes de juntar.
- "Borrar mi cuenta" quita todo de internet y deja el avance en cada aparato. `privacidad.html` cuenta qué se guarda: **si cambia lo que se
  guarda o quién lo recibe, se cambia ahí en el mismo PR**. Google la exige para dejar entrar.
- Lo revisan el tramo `aparatos` y `nube-avances/prueba.mjs` (el guardado, con un Google de mentira).

---

## 6. Lista de comprobación antes de publicar
1. `auditoria-pantallas.py` (todas las medidas, en claro y en oscuro): todo `OK`: nada se desliza,
   ningún botón cortado o montado, ningún texto salido, ningún emoji.
2. Análisis guiado de una partida normal **y** de una que empiece desde una posición editada:
   cada jugada nombrada se juega, después de que la voz la dice, las variantes salen con
   borde naranja, y ningún paso repite a otro (regla 2.4b).
3. Prueba de "tareas largas": nada de más de 150 ms al analizar ni al abrir explicaciones.
3b. `node pruebas/finales.js`: finales de partida, rendirse, PGN y reloj (reglas 5.6 a 5.8).
4. Si se tocó la voz o los sonidos: que carguen y suenen en el navegador de prueba.
5. Subir la versión del service worker (`sw.js`) para que el teléfono tome lo nuevo.
6. `auditoria-horizontal.py` (844×390 y 667×375) de todas las secciones y de un video: todo `OK`
   (regla 1.9).
6a. `node pruebas/sin-internet.mjs`: abre y vuelve a abrir sin internet (regla 0), la jugada de «Tus errores», el final de la partida comentada, los toques muy rápidos, el número de los retos y el aviso sin espacio.
6b. Si se tocaron los videos: `prueba-video-quieto.py` en las cuatro medidas (regla 5.4f).
7. Anotar el cambio en el "Registro de cambios".

---

## 7. Errores aprendidos
- Un cero provisional reiniciaba el examen en otro aparato. La hoja dejaba saltar pruebas o ver fichas y dos toques sumaban dos fallos. El resumen se perdía al cerrar la clase y se arrastraba al repetirla. Probar salida, doble toque, dos aparatos y dos vueltas con `node pruebas/examen-vuelta.mjs` y `node pruebas/avances.mjs`.
- Había pantallas sin revisar: botones cortados al jugar contra la máquina y en el editor, "Solución"
  salida de su botón, listas que deslizaban en Analizar. La auditoría no contaba los bordes reales
  del iPhone, solo probaba en oscuro y no entraba a todas las ventanas → regla 1.1.
- Los botones nuevos se hicieron con emojis, que el iPhone dibuja realistas → regla 1.6.
- El nivel de ejercicios volvió a 1200 (lo más probable: por borrar el ícono para ver el nuevo)
  → copia del progreso y nivel ajustable (5b.3).
- Gráfica estirada en computador y partidas cortas → regla 1.4.
- **Una jugada aparecía en otro tablero** si se tocaba muy rápido: la respuesta del rival llegaba tarde, a la partida nueva. Todo lo que espera (motor, `setTimeout`)
  guarda `nPart` al empezar y solo mueve si no cambió; los ejercicios que se bajan usan `pzN` (v150).
  Lo mismo al pintar un instante después de abrir (`requestAnimationFrame`): la hoja puede ser ya otra, así que se comprueba
  que la lista siga ahí («Mi progreso», v150).
- Pantalla "tildada": la voz natural esperaba sin límite y el cálculo de brillantes congelaba
  casi 1 s → sección 4.
- La voz natural no arrancaba: su proceso buscaba el archivo en la carpeta equivocada → los
  archivos auxiliares se prueban de verdad en el navegador, no solo que existan.
- Piezas que se movían antes de que la voz las nombrara → regla 2.2.
- La voz robótica salía sin avisar → sección 3.
- Al cambiar de paso se perdía el aviso de "voz lista": lo que dura toda una explicación se
  vigila con el número de la explicación, no del paso.
- El botón "Editar posición" quedaba escondido en el iPhone aunque la prueba en 390×844
  pasaba: las pruebas usaban la altura completa, no la que queda con la app instalada →
  regla 1.1 (medidas reales, nada cortado, el tablero se achica).
- En el análisis de una partida jugada desde una posición editada, las secuencias nombradas
  no se jugaban: se contaban desde la posición inicial del ajedrez → regla 2.1.
- Las explicaciones decían cifras del motor ("queda en +8") → regla 2.4.
- Cada momento tenía hasta cinco pasos que repetían lo mismo ("se podía hacer mejor", "lo que
  viene", "lo correcto"…) → regla 2.4b (lo que jugaste y lo que había que jugar).
- "Con d4 tu dama quedaría apuntando a su rey" con la dama en d1 y el rey en e8: era falso. La
  frase se armaba sin comprobar → regla 2.1 (nada se afirma sin comprobarlo).
- El tablero se veía muy chico: una regla de "pantallas bajas" lo achicaba → regla 1.1 (el
  tablero ocupa el ancho del teléfono).
- El análisis se quedaba bloqueado al cambiar de pantalla: el teléfono congelaba el motor y la
  app lo esperaba hasta 90 s por posición → regla 2.5 (se reinicia y sigue).
- "A ti se te ve el botón, a mí no": la página llegaba vieja por la caché de 10 min de GitHub
  y del navegador → sección 0 (versión en tres lugares, revisión sola, página sin caché).
- La videoclase salía con tablero azul y algunas aperturas decían "no tiene video": colores
  de tablero escritos a mano y videos solo para 40 nombres → regla 1.7 y búsqueda por jugadas.
- Primeras mascotas: una infantil y otra "gordita, parecía tiburón", con saltos sin sentido.
  Lo que gusta: pieza Staunton real, y que el salto tenga propósito (comerse una pieza).
- En el iPhone salía una franja blanca abajo del inicio: la capa no llegaba al borde → el
  inicio mide 100lvh y el fondo de la página se pone oscuro mientras está abierto.
- En Ejercicios había que deslizar para llegar a "Siguiente": la fuente, los temas y el nivel
  iban antes que los botones → regla 1.2 (lo que se usa primero; lo que se configura en ⚙).

- **Lo «pendiente» se quedaba pendiente.** Mi progreso medía el doble de la pantalla y la auditoría solo lo anotaba.
  Un deslizamiento en una hoja ya no se admite como pendiente: se arregla.
- **La excepción de Safari tapaba botones perdidos.** En pantallas bajas la auditoría pasaba por alto lo cortado, y en
  Voz del entrenador había voces que no se podían tocar. La excepción ya no vale dentro de las hojas.
- **Un dibujo con tamaño en % dentro de una cuadrícula se salió de su botón** (el caballo quedó abajo del cuadro). El
  tamaño va en px con `--cab`, y la auditoría mira que el dibujo quede adentro.
- **La equis dejaba en un tablero cualquiera.** El inicio y las ventanas se cerraban antes de abrir la siguiente, y
  nadie recordaba de dónde se venía. Ahora cada apertura lo guarda (1.12c) y la auditoría recorre las vueltas.
- **Un reto no tenía salida a la vista, y encima quedaba la tarjeta de otra apertura.** La tarjeta salía con un retraso y no
  miraba si uno ya estaba en otra parte. Ahora comprueba que siga siendo su línea, y la flecha de volver está siempre (1.12c).

---
- **Sin internet la app abría y a los segundos se borraba sola.** A `version.txt` el service worker contestaba con la página de inicio, la app la
  tomaba por una versión nueva, borraba lo guardado y se recargaba sin red. Una página de wifi habría hecho lo mismo. Ahora solo vale un número (regla 0).

## 8. Registro de cambios
- **17-dic-2026** · Toda jugada mencionada se juega; computador aprovecha el espacio.
- **18-dic-2026** · Gráfica sin estirar; aviso "Pensando…"; topes de tiempo; la voz guía las
  piezas; voz natural reparada.
- **19-dic-2026** · Hoja de voces con muestras y descarga; editor de posición; la máquina
  piensa 1–2 s; sonidos reales de madera; nada escondido en el iPhone; análisis de partidas
  desde posiciones editadas; borde naranja para variantes; piezas más lentas en las
  explicaciones; evaluaciones en palabras; esta hoja de ruta reorganizada; guardar partidas y
  posiciones (💾 Guardar y 📂 Guardadas); tablero al ancho del teléfono; ninguna pieza se
  teletransporta; la voz no lee números de jugada; explicaciones comprobadas en el tablero;
  análisis siempre al máximo y en todos los menús; el análisis sobrevive al cambio de pantalla;
  momentos sin repetición (lo que jugaste / lo que había que jugar); 🔍 Analizar también en
  Estudio; sección de pendientes.
- **26-dic-2026** · Videoclases y repaso de Castígalos de a una, con "Continuar" (ya no de a tres).
- **26-dic-2026** · "¿Y si…?" en las videoclases (222 errores típicos y cómo castigarlos), comentarios
  técnicos con Stockfish, y contorno nítido de las piezas en el estilo Suave.
- **26-dic-2026** · Las videoclases dicen los planes de blancas y negras al final de cada variante.
- **26-dic-2026** · Castígalos en video y repaso de a tres; catálogo de 13 a 20 trampas. La app
  revisa sola si hay versión nueva (sección 0).
- **26-dic-2026** · Videoclase para todas las aperturas (189, hasta 20 variantes); todos los
  tableros con el mismo verde; nuevo estilo **Suave** para toda la app (menú → Estilo).
- **26-dic-2026** · Videoclases de las 40 aperturas, con el formato del short de la Caro-Kann.
- **24-dic-2026** · Juego guiado en lugar de Mi plan (comenta cada jugada sin adelantar);
  💾 Guardar en todas las pantallas y se sigue desde la jugada en que quedó.
- **24-dic-2026** · Un solo sistema de botones e íconos de línea en toda la app (1.6); menú de ocho
  botones con Inicio; Analizar en tres pestañas; Estudio con Por qué, El plan, Cuidado y Otras;
  planilla de una línea; ventanas propias para guardar y borrar; auditoría de todas las pantallas.
- **24-dic-2026** · Foto del tablero en Analizar y en Jugar; análisis de una posición suelta.
- **23-dic-2026** · Nivel de ejercicios ajustable, copia del progreso, y ejercicios siempre un
  poco por encima del nivel.
- **23-dic-2026** · Mascota rehecha como caballo Staunton que se come peones, alfiles y
  torres; ícono nuevo con ese caballo.
- **23-dic-2026** · Mascota más adulta; se voltea antes de cada salto y gira en el aire;
  nuevo ícono de la app con la mascota.
- **23-dic-2026** · Inicio animado: mascota caballo que salta en L, fondo en movimiento,
  brillos; sin franja blanca abajo.
- **23-dic-2026** · Ejercicios Clásicos (27, de partidas célebres y estudios, por niveles,
  elegidos cerca de tu nivel); elo de ejercicios revisado (un intento, K 40 al comienzo).
- **23-dic-2026** · Ejercicios sin deslizar (botones arriba, fuente y tema en ⚙, Explícamelo
  en lugar de Pista y Solución al resolver); la voz anuncia "Juegan blancas/negras" al empezar
  cada ejercicio; arriba dice "¡Resuelto!" al terminar.
- **26-dic-2026** · "¿Y si…?" rehechos con Stockfish: solo jugadas que de verdad parecen
  naturales (regla en 5.4d), con la explicación coherente con el castigo; nuevas celadas (entonces llamadas "cascaritas")
  (trampas que dejas con una jugada sana). App en horizontal en todas las pantallas y videos
  (regla 1.9). Botón Sorpresa (dado) siempre presente al practicar aperturas y Castígalos:
  saca otra línea al azar en cualquier momento.
- **26-dic-2026** · Voz Dora (Kokoro), natural, gratis y sin internet, recomendada en la hoja de
  voces. Videos quietos: el tablero y los botones ya no se mueven con el texto (regla 5.4f).
- **27-dic-2026** · "¿Y si…?" y celadas con reglas estrictas (5.4d); repertorio de celadas
  clásicas verificadas y enganchadas a los videos, más su propio video (5.4i); estilo "reel" en los
  videos (5.4g); análisis de cada jugada con insignias y aros de ataque y defensa (5.4h); Sorpresa
  sin repetir familia; las casillas resaltadas de los videos se volvieron a ver (estaban tapadas).
- **27-dic-2026** · Los videos nombran la apertura y cada línea al entrar en ella (5.4j); "Toca
  «Continuar» para ver" en lugar de "¿Seguimos con la siguiente?".
- **27-dic-2026** · La pantalla no se apaga mientras la app está abierta (1.10), con botón en el menú +.
- **27-dic-2026** · Aprender (5c): repaso inteligente de aperturas, tarjeta Hoy con racha, videos
  que preguntan, tus errores como ejercicios, repertorio y Mi progreso. En pantallas muy pequeñas
  el consejo de la línea se esconde si no cabe.
- **28-dic-2026** · Videos 5.4k (razones, barra de evaluación, sin repetir tronco, ◀ y velocidad,
  capítulos, resumen y examen, repaso, repertorio y tablero de tu lado, subtítulos tipo reel).
  Estilo "noche" (1.8b).
- **28-dic-2026** · Clase guiada en los videos (5.4l).
- **28-dic-2026** · Gancho, tiempo restante, Probar aquí, lo que juega la gente, dónde se separa
  y momentos difíciles (5.4m).
- **28-dic-2026** · Dora grabada para los videos (5.4n): las 5.951 frases.
- **28-dic-2026** · Piezas con movimiento de videojuego y caballo en L (1.11).
- **28-dic-2026** · Detalles: captura con impacto, polvo, clavada que tiembla, jaque y mate, pieza
  que se levanta (1.12).
- **28-dic-2026** · Estela al mover y la pieza tocada ya no se sale de su casilla (1.11).
- **29-dic-2026** · Castígalos vuelve a mostrar su lista de trampas: el botón de las celadas en
  video ocupaba su lugar.

---
- 29-dic (v82): cadencias de movimiento al azar, piezas capturadas que se rompen en pedazos y arreglo del rey que quedaba tildado tras un jaque o mate.
- 29-dic (v84): tablas por repetición, material insuficiente y 50 jugadas; rendirse, PGN y reloj opcional (5.6 a 5.8).
- 29-dic (v86): el buscador de Aperturas vuelve a mostrar resultados, "Muéstramelo" ya no deja el panel en blanco y los botones de Mi progreso abren lo que dicen.
- 29-dic (v85): 11 niveles de la máquina con Elo aproximado, calibrados con partidas (5.4b2).
- 29-dic (v88): el caballo en todas las pantallas, más grande y con los colores de cada estilo (1.12b). Mi progreso en pestañas,
  listas de los videos por páginas, jugar con la voz y las voces sin deslizar, «¿Cuál eres tú?» con botones normales. Junta v83 a v86.
- 29-dic (v97): el plan de 11 escalones y el camino dibujado, con 11 mundos, laboratorio y 18 jugadores (5.4p).
- 29-dic (v96): caricaturas propias de seis grandes jugadores en el camino de Estudiar, en lugar de las fotos (5.4p).
- 30-dic (v111): la voz ya no se calla en los errores, y el error explica cuál era la buena y por qué (sección 3).
- 31-dic (v129): la ventana de la videoclase va en el orden de El Ascenso y anuncia una por día; el Colle espera su turno (5.4r).
- 31-dic (v127): la ventana de la videoclase sale cada vez que se entra, mientras quede una sin ver (5.4r).
- 31-dic (v125): "Cómo pensar" grabada de nuevo, con una sola voz y un guion más ameno (10:23). `estudio.py` revisa a más profundidad las jugadas dudosas y acepta `!?` para una apuesta tuya, que el guion tiene que avisar.
- 31-dic (v123): videoclase "Piezas seguras" (13:11, 10 capítulos, 17 ejercicios), la segunda de El Ascenso y la primera grabada entera con una sola voz.
- 31-dic (v132): un maestro cada domingo, maestro de la semana en los análisis, «Adivina la partida» y lámina dorada (5.4u).
- 31-dic (v130): los maestros tienen su propia sección, Álbum, en Estudiar (5.4u).
- 31-dic (v121): la partida real de cada maestro, jugada a jugada, y «Juega como él» (5.4u). La tira de jugadas sigue la jugada actual también en la línea guiada.
- 31-dic (v120): historia de cada gran maestro al tocarlo y álbum de maestros que se gana nivel por nivel (5.4u).
- 30-dic (v117): Refuerzo con calendario de 1, 3, 7 y 21 días, reto del domingo, puntos, medalla de la semana y piezas de premio (5.4t).
- 31-dic (v119): caricaturas rehechas, adultas y detalladas, y ocho jugadores nuevos (5.4p). Cada trofeo con su miniatura de ajedrez y piezas torneadas; algunos y las copas, con un gran maestro (5.4s).
- 30-dic (v118): icono propio para cada lección de El Ascenso, con piezas de ajedrez (5.4p).
- 30-dic (v116): trofeo por lección, copa por nivel, ceremonia al ganar, vitrina y tableros de premio (5.4s).
- 30-dic (v110): en la práctica por caminos, la tarjeta dice "Ejercicio 8 de 17", la raya de ese ejercicio parpadea y al subir medallas el título dice "Oro 1/6" (5.4p). Cada jugada del reto dice qué busca el plan y las otras jugadas buenas ya no cuentan como error (5.4p). Ventana "Videoclase del día" (5.4r). Las piezas "se toman" y reglas nuevas de guion y voz (5.4q).
- 30-dic (v109): la ficha de cada lección aprovecha el espacio y dice con palabras el estado de cada práctica (5.4p).
- 30-dic (v107): videoclase "Cómo pensar" (11:26, 10 capítulos, 17 caminos), la primera de El Ascenso, `casillas.py` (5.4q) y la hoja "Lecciones" en páginas cuando no caben todas.
- 30-dic (v106): flecha para volver atrás en todas las pantallas con tablero, y la tarjeta de una línea ya no se queda sobre otra (1.12c).
- 29-dic (v101): la equis vuelve siempre al menú anterior, un nivel a la vez (1.12c).
- 29-dic (v100): El Ascenso, el camino de Estudiar con once mundos a la manera de once artistas (5.4p).
- 29-dic (v99): el plan arranca con «Cómo pensar». El escalón 1 no lleva laboratorio y tiene una sola apertura de blancas y dos defensas; el Colle y el Stonewall pasan al 2. Una práctica ya empezada sigue abierta aunque el plan mueva su estudio (5.4p).
- 29-dic (v102): medallas en los retos (5.4p) y el Colle como modelo escrito de toda videoclase (5.4q).
- 30-dic (v104): El Ascenso rediseñado: franja de once niveles, lecciones en lista y panel del nivel, en los dos estilos (5.4p).
- 30-dic (v103): la medalla se gana ejercicio por ejercicio y El Ascenso cuenta cuántos van en oro, plata y bronce (5.4p).
- 30-dic (v105): un solo total de medallas en la ficha, "Subir N a oro" y platino con examen corto (5.4p).
- 29-dic (v98): botón "Saltar variante", "Saltar" en la práctica y botones propios de cada estilo en la videoclase (5.4q).
- 29-dic (v95): la videoclase pasa a 2D con cuatro estilos para elegir, y la voz ya no se devuelve en el iPhone (5.4q).
- 29-dic (v94): Estudiar es un mapa de escaques que se desliza y sube hasta 2200, con seis ambientes (5.4p).
- 29-dic (v92): Estudiar es un caminito con las videoclases marcadas en cada parada (5.4p).
- 29-dic (v91): primer estudio completo, el Sistema Colle (5.4q): un video de 12:33 con 10 capítulos y 26 caminos para practicar en el tablero normal. Piezas 3D nuevas. El tablero ya no se acerca en los videos.
- 29-dic (v90): Estudiar pasa a 35 estudios completos y los 40 temas sueltos van a Ejercicios (5.4p). Reto nuevo: todos los caminos de un estudio.
- 29-dic (v89): el camino hacia 2200 (5.4p): 212 peldaños con retos, repasos, refuerzo y examen por tramo; 12 lecciones de trampas con las dos caras. Junta v83 a v88.
- 29-dic (v87): sección "Estudiar" (5.4o): tres lecciones propias con 20 patrones y práctica en la que el rival elige al azar por dónde seguir. El inicio en horizontal y computador pasa a cuatro tarjetas por fila.
- 31-dic: "Tu cuenta": se entra con Google y el avance queda asociado al correo; reemplaza el código entre aparatos (5b.4).
- 30-dic (v115): "Tus aparatos": los avances del computador y el celular se juntan (5b.4).
- **30-dic-2026** · Botones "a punto" al pasar el mouse o poner el dedo, con el color de cada estilo (1.6b, v114).
- **2-ene-2027** · Videoclase «Apertura del Alfil», con blancas: 9 capítulos, 14 preguntas y 20 ejercicios (v152).
- **1-ene-2027** · En el computador la videoclase sigue sonando al cambiar de ventana o de pestaña (5.4q, v145).
- **1-ene-2027** · El juego pasa a llamarse «Reto 2200» (sección «El nombre», v142).
- **1-ene-2027** · Lo nuevo llega en la primera entrada: los datos se piden con la versión (sección 0, v141).
- **1-ene-2027** · Videoclase «Castiga los errores de apertura», con negras: 10 capítulos y 18 ejercicios (v140). Los domingos no hay videoclase nueva. En la lista de capítulos se lee el número del que se está viendo.
- **31-dic-2026** · Toda la app con la estética de la mesa: logo e ícono 3D, trofeos 3D, cristal, madera y un solo acento (1.5, 1.6, 1.8, 1.12b, 5.4s, v139). El editor cabe completo en pantallas bajas.
- **31-dic-2026** · Inicio nuevo: la mesa de juego en 3D, con el caballo que avanza por niveles (1.8d, v138).
- **31-dic-2026** · El progreso es el del estudio (5c.2, 5c.5) y los trofeos se ven todos en un mosaico (5.4s). v137.
- **31-dic-2026** · El Álbum pasa a mosaico de 26 láminas con sobres que se abren; «Adivina» pasa a «Estudia su partida» (5.4u, v136).
- **31-dic-2026** · El nombre de la cuenta y el menú + en la pantalla principal (1.8c, v135).
- **31-dic-2026** · La app queda publicada en Cloudflare y se enciende el aviso para pasar el progreso (v133).
- 1-ene-2027 (v150): un solo número en los retos (5.4p), toques rápidos sin jugadas ajenas (7), aviso si no hay espacio (5b.4b) y nombres y mensajes claros en Aperturas, Ejercicios y Analizar (2.4c).
- 1-ene-2027 (v148): la app vuelve a abrir sin internet (0); «Tus errores» recuerda la jugada correcta (5c.4) y la partida comentada se cierra aunque acabe pronto (5.4p).
- 1-ene-2027 (v147): «Para recordar», la ficha con los pasos de cada lección (5.4v).
- 1-ene-2027 (v146): cuatro pruebas más en el examen de cada nivel (planes, rival que se desvía, finales por ganar y por salvar) y la «Prueba del plan» como última práctica de cada lección (5.4p).
- 2-ene-2027 (v153): «Cómo pensar» con las pausas dentro de la voz y las jugadas calculadas sobre ella; el tablero ya no se congela (5.4w).
  La auditoría de pantallas da por bueno el audio que solo vive en R2 si está anotado en `materiales.txt`.
- 1-ene-2027 (v149): «Cómo pensar», «Piezas seguras» y «Castiga errores» con preguntas, franja del orden de las jugadas y ritmo con calma (5.4w).
- 1-ene-2027 (v151): las preguntas de «Planes» del examen y de la prueba del plan, rehechas: cinco opciones de verdad medidas con Stockfish y Lozza, y la correcta nunca dos veces seguidas en el mismo lugar (5.4p).
- 1-ene-2027 (v151): las preguntas de las videoclases, sin opciones absurdas: cada una cotejada con Stockfish y Lozza, y la correcta cambia de lugar al azar (5.4w).
- 1-ene-2027 (v151): en las videoclases la voz vuelve a su velocidad normal y la clase respira entre frases; «Ritmo» dice «Con pausas» o «Seguido» (5.4w).
- 1-ene-2027 (v143): fuera «Tu libro, página…» y los demás datos de origen; regla nueva (2.4a).
- 1-ene-2027: reparto de trabajo entre Claude y Codex, y regla de los tableros dibujados (0.3). Solo reglas, la app no cambia.
- 1-ene-2027 (v151): examen entre aparatos, confirmación de salida, fichas bloqueadas, un fallo por intento y resumen por vuelta de videoclase.
- 1-ene-2027 (v151): jerarquía de botones, colores y textos en toda la app (1.5b).
- 1-ene-2027 (v151): la ficha «Para recordar» solo muestra los pasos, sin «Ponte a prueba» y con títulos que afirman (5.4v).

## 9. Pendientes
Se revisa en cada sesión: lo que se termina pasa al registro de cambios.

**Por probar en el iPhone (Sergio):**
- La foto del tablero: que la cámara abra sin pedir permiso cada vez, y qué tal lee otros libros
  y capturas de chess.com.
- Las voces naturales: oír las muestras, descargar una y confirmar que suena bien en las
  explicaciones (aquí solo se pudo probar con una voz parecida, no con las reales).
- Los sonidos nuevos de jugada, captura y enroque.
- El análisis de la partida que empezaba desde una posición editada (la del video): que ahora
  se jueguen "Axc6, Cc3, Dd7, Cxd5" con borde naranja.
- Los "cuelgues": avisar en qué pantalla y qué se tocó justo antes, con captura o video.

**Por hacer:**
- Probar Kokoro (voz más natural, más pesada) en el iPhone; si aguanta, ofrecerla en la hoja de
  voces. Si no, evaluar una voz en la nube (con costo y conexión).
- Reconocer más trampas por su nombre (hoy: Hígado frito, Mate del Pastor, Mate de Légal) y
  jugadas escritas sin número ("si el caballo va a d5").
- Más ejercicios Clásicos (hoy 27; pocos en Básico y Experto): sumar más partidas célebres y
  estudios, siempre comprobados con el motor.

**Límites conocidos:**
- En Safari con sus barras, lo que va debajo del tablero puede deslizar; con la app instalada
  desde el ícono de inicio todo cabe.
- El análisis al máximo puede tardar unos minutos en una partida larga en el teléfono.
