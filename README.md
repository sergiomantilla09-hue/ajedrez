# Reto 2200

App web de ajedrez para estudiar: tablero, planilla de notación, aperturas con rival automático, líneas propias, ejercicios de mate en 1 y análisis de partidas con Stockfish.

Dirección: <https://ajedrez.sergiomantilla09.workers.dev/> (la vieja, en GitHub Pages, sigue viva mientras se pasa el progreso).

Ábrela en Safari y usa **Compartir → Agregar a pantalla de inicio**.

El motor es Stockfish 19 (versión lite para navegador de stockfish.js), con licencia GPLv3: ver `COPYING-stockfish.txt`.

## Niveles de la máquina
11 niveles con Elo aproximado. Cómo se calibraron: `niveles/README.md`.

## Motores
- Stockfish 19 (GPL-3.0, ver COPYING-stockfish.txt)
- Lozza 9.0 de Colin Jenkins (uso libre, ver COPYING-lozza.txt), segundo motor para el análisis por consenso
- WintrChess de WintrCat (GPL-3.0, ver COPYING-wintrchess.txt): reglas de jugada brillante y gran jugada. Fuente del puente en wintr-fuente.ts; wintr.js incluye chess.js (BSD-2).
