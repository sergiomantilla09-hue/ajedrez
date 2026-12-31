# Niveles de la máquina: cómo se calibraron

La escala está en `index.html` (`NIV`). El Elo es una **estimación**: sale de partidas entre motores, no contra personas.

| Nivel | Elo que se muestra | Cómo juega | Elo medido (± 2 errores) | Puntos contra el nivel anterior |
|---|---|---|---|---|
| 1 Novato | ≈ 400 | profundidad 2, t = 230 | 488 ± 122 | (100 % contra jugadas al azar) |
| 2 Principiante | ≈ 600 | profundidad 2, t = 185 | 704 ± 91 | 77,5 % |
| 3 Aprendiz | ≈ 800 | profundidad 2, t = 152 | 842 ± 80 | 75,6 % |
| 4 Casual | ≈ 1000 | profundidad 3, t = 136 | 983 ± 80 | 73,8 % |
| 5 Aficionado | ≈ 1300 | profundidad 4, t = 100 | 1304 ± 78 | 83,8 % |
| 6 Intermedio | ≈ 1500 | profundidad 4, t = 76 | 1551 ± 76 | 81,9 % |
| 7 Club | ≈ 1700 | Skill Level 2 | 1743 ± 95 | 77,5 % |
| 8 Avanzado | ≈ 1900 | Skill Level 4 | 1968 ± 111 | 75,6 % |
| 9 Experto | ≈ 2200 | Skill Level 7 | 2249 ± 141 | 80,6 % |
| 10 Maestro | ≈ 2500 | Skill Level 10 | 2572 ± 158 | 85,6 % |
| 11 Máximo | 3000+ | sin límite, 0,8 s por jugada | sin medir (ganó 24 de 24) | 100 % |

Los niveles de antes, en la misma escala: Fácil 878, Media 1476. Por eso lo guardado pasa a Casual y a Intermedio.

## Cómo se equivoca cada nivel
- **1 a 6:** Stockfish puntúa todas las jugadas legales a poca profundidad y se sortea una. La que pierde *x* centipeones
  frente a la mejor pesa `exp(-x/t)`: con más `t`, más errores, y los grandes siempre son más raros que los pequeños.
- **7 a 10:** `Skill Level` de Stockfish, que elige su jugada en la profundidad nivel + 1. No se calcula más hondo.
- **11:** Stockfish sin freno, igual que el antiguo Fuerte.

Del 1 al 10 se limita la profundidad y no el tiempo, para que la fuerza no dependa del teléfono (del 7 al 10 hay además un tope de 1,5 s).

## Método
- `calibrar.js` usa las reglas, el motor propio y los niveles sacados de `index.html`, y el mismo Stockfish de la app.
- Cada pareja juega aperturas al azar de `openings.json` (6 medias jugadas), una vez con cada color. 80 partidas entre
  niveles vecinos (24 contra el Máximo) y 40 en los demás cruces. En total, 1.504 partidas, en `partidas.jsonl`.
- El Elo sale de ajustar todas las partidas a la vez (Bradley-Terry). El ancla es Stockfish con `UCI_Elo 1320`.
  Los márgenes salen de repetir el ajuste con 40 remuestreos.

## Qué tan en serio tomar el número
- Lo firme es el **orden**. El número puede no coincidir con tu Elo de chess.com, Lichess o FIDE, sobre todo en los extremos.
- `UCI_Elo` lo calibraron los autores de Stockfish contra otros motores y con su red grande; la app usa la versión lite.
  Según su fórmula, los niveles 9 y 10 serían unos 2520 y 2790; aquí se muestra lo que midieron las partidas, que es menos.
- El ajuste no da un valor útil para quien gana o pierde todo (el azar y el Máximo). "3000+" es una suposición, no una medida.

## Repetir la medición
```
node niveles/calibrar.js /tmp/prueba.jsonl 80 400-600 600-800 1300-uci1320
```
Si cambias un nivel, borra sus partidas de `partidas.jsonl` y vuelve a jugar sus cruces.
