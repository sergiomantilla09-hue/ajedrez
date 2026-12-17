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
- La voz se parte por jugadas: cada trozo de audio arranca justo cuando se mueve la pieza.
- Las explicaciones de una misma partida se preparan en segundo plano, en un proceso
  aparte para no trabar la app.

## 5. Sorpresas sin repetir
"Sorpresa" no repite una opción hasta haberlas mostrado todas.

## 6. Botones con color
Cada acción tiene su color propio para reconocerla de un vistazo.

## 7. Jugar con la voz
- Español de Latinoamérica: se entienden las formas comunes del dictado ("y cuatro" = e4,
  "be larga", "se" = c, "reina", "se la come", "me enroco", "de una", "hágale"…).
- Cada jugada dicha se confirma con una tarjeta grande y una cuenta regresiva de 5 segundos:
  "no" / "para" la cancela; si no se dice nada, se juega.

## 8. Aprender de los errores
Cada error que el usuario encuentra se convierte en una regla de este documento, para que
no vuelva a pasar en ninguna otra pantalla o explicación.
