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

## 2. El tablero siempre se ve completo
Tarjetas, barras de voz y explicaciones van en el espacio de la planilla (debajo del
tablero en el celular, a su derecha en el computador), nunca encima del tablero.

## 3. Cada menú arranca limpio
Al entrar a un menú no aparece cargado lo anterior. Para retomar existe el botón
"Seguir donde iba" de la pantalla de inicio. "Jugar" arranca con el usuario moviendo
las dos piezas.

## 4. Explicaciones como un entrenador
- Sin mencionar el motor (Stockfish, Lozza): se habla en lenguaje de entrenador.
- Lo que se nombra se muestra en ese momento; las jugadas de una línea se hacen de
  verdad en el tablero, una tras otra.
- Las explicaciones de una misma partida se preparan en segundo plano.

## 5. Sorpresas sin repetir
"Sorpresa" no repite una opción hasta haberlas mostrado todas.

## 6. Botones con color
Cada acción tiene su color propio para reconocerla de un vistazo.
