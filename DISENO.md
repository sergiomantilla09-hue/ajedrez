# Reglas de diseño de la app de ajedrez

## 1. Ninguna pantalla se desliza
No hay lugar para desplazamientos en ninguna pantalla. Todo lo que el usuario necesita
cabe en la pantalla del teléfono, sin deslizar hacia abajo.

- Si algo no cabe: se compacta, se pasa a iconos, se reparte en pestañas o se pagina
  (‹ 1/3 ›). Nunca se deja una lista o un texto que obligue a deslizar.
- Se revisa en tres tamaños: iPhone grande (390×844), iPhone pequeño (375×667) y
  computador (1400×860).
- Antes de publicar, se corre `auditoria-pantallas.py` en los tres tamaños.
  Todas las pantallas deben salir `OK`.
- Única excepción: la planilla de jugadas, que corre de lado dentro de su propia franja.

- La auditoría revisa también que **ningún botón quede cortado** abajo (una pantalla puede
  "no deslizar" y aun así esconder botones): se prueba con las opciones que más ocupan
  (p. ej. Jugar contra la máquina, que agrega el selector de nivel).

- **Las medidas de prueba son las reales del iPhone con la app instalada**: a la pantalla se le
  restan la barra de arriba y la del borde inferior (un iPhone de 844 px de alto deja ~763 px).
  Se audita en 390×763, 390×812, 390×844, 375×667 y 1440×900. (Error aprendido: el botón
  "Editar posición" quedaba escondido abajo en el iPhone aunque la prueba en 390×844 pasaba.)
- Si aun así algo del panel no cabe, el tablero se achica lo justo para que se vea todo.

## 1b. Celular y computador, cada uno a su medida
- **Celular:** todo cabe sin deslizar (regla 1). Se revisa en iPhone grande y pequeño:
  textos que no se corten (nombres, etiquetas, anillos), nada encimado (leyendas sobre
  gráficas), sin elementos sueltos que no digan nada (p. ej. una barra con un solo dato).
- **Computador:** se aprovecha todo el espacio. Nada de una columna de celular en el
  medio de la pantalla:
  - Inicio con tarjetas grandes en tres columnas.
  - Resumen de partida en dos columnas, con la gráfica grande.
  - Listas (Aperturas, Castígalos) en hojas anchas de tres columnas.
  - Pantallas sin tablero (Mi plan, Analizar) repartidas en dos columnas.
  - Junto al tablero, panel más ancho y planilla completa.

- **Gráficas y figuras nunca se estiran.** Se dibujan con el tamaño real de la pantalla
  (no con una imagen fija que se deforma): los círculos siguen redondos, las letras no se
  ensanchan y una partida corta se ve tan bien como una larga (curva suave, puntos por jugada).
  Se prueba siempre con una partida corta (8–10 jugadas) y una larga (40+).
- El espacio que sobra se llena con información útil (p. ej. "Momentos clave" con lo que
  pasó en cada uno), no con aire ni estirando lo que ya hay.

## 2. El tablero siempre se ve completo
Tarjetas, barras de voz y explicaciones van en el espacio de la planilla (debajo del
tablero en el celular, a su derecha en el computador), nunca encima del tablero.

## 3. Cada menú arranca limpio
Al entrar a un menú no aparece cargado lo anterior. Para retomar existe el botón
"Seguir donde iba" de la pantalla de inicio. "Jugar" arranca con el usuario moviendo
las dos piezas.

## 4. Explicaciones como un entrenador
- Sin mencionar el motor (Stockfish, Lozza): se habla en lenguaje de entrenador.
- **Todo movimiento que se menciona se ve en el tablero**, igual que los demás: si una
  explicación, un consejo o una nota nombra jugadas ("12.d3 Cxf2 13.Rxf2", "6…Dxe4+",
  "el Hígado frito"), esas jugadas se juegan de verdad en el tablero, desde la posición
  correcta, en el momento en que la voz las dice. Nunca se nombra una línea sin mostrarla.
  - Hay una red de seguridad (`autoDemo`) que revisa cada paso antes de leerlo y juega
    cualquier secuencia nombrada que no se esté mostrando.
  - Las trampas con nombre (Hígado frito, Mate del Pastor, Mate de Légal…) tienen su
    secuencia guardada y se juegan cuando se mencionan.
- Nunca se dibujan flechas desde casillas vacías: si se habla de jugadas pasadas, el
  tablero vuelve atrás y las reproduce.
- Flechas rectas para jugadas rectas y en L para los caballos.
- Lenguaje visual fijo: parpadeo conjunto para lo que hay que mirar, dianas para las
  debilidades, luz cálida para columnas y zonas, jugadas reales para las ideas.
- **La voz guía, la pieza sigue.** Ninguna pieza se mueve antes de que la voz la nombre:
  el audio se corta justo donde empieza el nombre de la jugada, la pieza se mueve un instante
  después de que ese trozo empieza a sonar, y si se nombran varias seguidas van una tras otra.
  Una jugada que no se nombra en el texto va pegada a la anterior; nunca se adelanta.
  Con la voz del teléfono, las piezas siguen la palabra que va diciendo; si el teléfono no
  avisa, se reparten con un poco de retraso, nunca adelantadas.
  Se comprueba con una prueba que registra cuándo suena cada trozo y cuándo se mueve cada pieza.
- Las explicaciones de una misma partida se preparan en segundo plano, en un proceso
  aparte para no trabar la app.

## 4b. La pantalla nunca se queda tildada
- **Si algo se está pensando, se dice:** aviso arriba con "Pensando…" (o lo que se prepara),
  una frase de ajedrez y los segundos que lleva (con lo que suele tardar). El aviso no
  bloquea nada: se puede seguir tocando la app.
- **Nada espera para siempre.** Todo lo que depende de algo externo tiene tope de tiempo:
  la voz natural (7 s; si no llega se sigue con la del teléfono y la natural se termina de
  descargar por detrás), la reproducción de cada audio, el motor (12 s por jugada), los
  pedidos a chess.com (12 s) y la página misma (si la red tarda más de 3 s, abre la guardada).
- **El trabajo pesado va aparte** (procesos en segundo plano): la voz, el motor y las reglas de
  brillante/gran jugada. Lo que sí corre en la pantalla se hace por partes, dejándola respirar.
  Se mide con una prueba de "tareas largas": ninguna debe pasar de 150 ms.
- **Ninguna capa queda escondida encima:** al salir de una explicación (ir al inicio, abrir el
  resumen, empezar otra partida) se cierra del todo; si el teléfono pasa a segundo plano, se
  pausa; un vigilante cierra explicaciones a medias y libera cálculos de más de 45 s. La
  prueba de capas revisa que ningún elemento invisible reciba los toques.
- Cada vez que se cambia algo de la voz o de archivos auxiliares, se les sube la versión
  (`?v=`) para que el teléfono no mezcle archivos viejos con nuevos.

## 4c. La voz del entrenador
- **Nunca suena la voz robótica sin que se pida.** Las voces naturales (Piper, código abierto)
  se descargan una sola vez y quedan en el teléfono; funcionan sin internet. La voz del teléfono
  (en el iPhone las páginas web solo reciben las voces de peor calidad) existe solo como opción
  elegida a propósito, igual que "sin voz".
- Hoja **"Voz del entrenador"** (en el inicio y en la pestaña 🔊): muestra de cada voz para oírla
  antes de descargar, tamaño, avance de la descarga en %, "Usar", "Borrar" y una prueba con una
  explicación de ajedrez.
- Si se pide una explicación y la voz elegida aún no está en el teléfono: la explicación avanza
  con el texto, la descarga se ve en %, y la voz entra sola en el siguiente paso cuando está lista.
- Las descargas no se quedan colgadas: si la red se detiene 25 s se corta y se reintenta
  (hasta 4 veces); solo se guarda lo que llegó completo. Los motores de la voz (~25 MB) también
  se guardan, para no bajarlos cada vez que se abre la app.
- Al jugar por voz, la confirmación de jugadas usa la voz natural si ya está descargada.

## 5. Sorpresas sin repetir
"Sorpresa" no repite una opción hasta haberlas mostrado todas.

## 6. Botones con color
Cada acción tiene su color propio para reconocerla de un vistazo.

## 6b. Editor de posición (en Jugar)
- "✏️ Editar posición" parte de la posición que hay en el tablero.
- Herramientas: Quitar (por defecto: tocar una pieza la borra), Mover (tocar pieza y destino) y
  cada pieza blanca/negra para ponerla (tocar de nuevo la quita). Un solo rey por color.
- Turno, Vaciar (deja los reyes), Inicial, Girar y FEN (copiar o pegar una posición).
- Avisa qué falta para que la posición sea jugable (reyes, peones en primera/última fila,
  rey en jaque sin turno) y solo deja "Jugar desde aquí" cuando es válida. Los enroques se
  deducen solos de dónde están reyes y torres.
- Mientras se edita se esconden la planilla y los botones de partida, para que todo quepa.

## 6c. La máquina y los sonidos
- La máquina nunca responde al instante: se toma entre 1 y 2 s (un poco más si la posición
  tiene muchas opciones), como una persona pensando. Mientras, dice "Pensando…"; el aviso de
  arriba solo aparece si tarda más de 3,5 s. (Las jugadas de libro en la práctica de aperturas
  siguen siendo rápidas.)
- Los sonidos de las piezas son golpes reales de madera grabados (paquete "Impact Sounds" de
  Kenney, dominio público CC0, carpeta `sonidos/`), con pequeñas variaciones para que no suenen
  siempre igual:
  - Jugada: una pieza que se apoya.
  - Captura: "clac" seco de pieza contra pieza y enseguida un golpe más pesado. Si además da
    jaque, suena la captura y el aviso de jaque.
  - Enroque: se apoya el rey, la torre se desliza un instante y se apoya un poco más suave.

## 7. Jugar con la voz
- Español de Latinoamérica: se entienden las formas comunes del dictado ("y cuatro" = e4,
  "be larga", "se" = c, "reina", "se la come", "me enroco", "de una", "hágale"…).
- Cada jugada dicha se confirma con una tarjeta grande y una cuenta regresiva de 5 segundos:
  "no" / "para" la cancela; si no se dice nada, se juega.

## 8. Aprender de los errores
Cada error que el usuario encuentra se convierte en una regla de este documento, para que
no vuelva a pasar en ninguna otra pantalla o explicación.

Errores encontrados y lo que se aprendió:
- Gráfica estirada en computador y partidas cortas → regla 1b (dibujar en tamaño real).
- Pantalla "tildada" → la voz natural esperaba sin límite y el cálculo de brillantes congelaba
  casi 1 s al terminar el análisis → regla 4b.
- La voz natural no arrancaba: el proceso de la voz buscaba su archivo en la carpeta
  equivocada → los archivos auxiliares se prueban de verdad en el navegador, no solo que existan.
- Piezas que se movían antes de que la voz las nombrara → regla 4 (la voz guía).
- La voz robótica salía sin avisar cuando la natural no estaba lista → regla 4c.
- Al cambiar de paso se perdía el aviso de que la voz ya estaba lista (cada paso tiene su propio
  número): lo que dura toda una explicación se vigila con el número de la explicación, no del paso.
