# Le da el guion terminado a Gemini para que sugiera cómo hacerlo más ameno o divertido. Solo comenta: aquí se decide qué se toma. No gasta cupo de voz.
# Uso: python ameno.py <id>
import sys
import estudio as e,hacer as H
G=e.lee(sys.argv[1]);t='\n'.join(f"\n## {C['n']}\n"+'\n'.join(E['v']+(f"   [jugadas: {' '.join(E['m'])}]" if E['m'] else '') for S in C['seg'] for E in S['esc']) for C in G['caps'])
d=H.alguno(['gemini-3.6-flash','gemini-3.7-flash','gemini-3-flash-preview','gemini-3.5-flash-lite'],{'contents':[{'parts':[{'text':'Este es el guion de una videoclase de ajedrez en español neutro para un aficionado de unos 1100 de Elo. Una voz lo lee mientras las jugadas se ven en el tablero. Sugiere cómo hacerlo más ameno y, si cabe, divertido, SIN cambiar jugadas ni datos, sin alargarlo más de un 5 % y sin chistes forzados ni jerga de un país. Regla: las piezas se "toman", nunca "se comen". Da entre 10 y 15 sugerencias, cada una como: frase original → frase propuesta (por qué). Al final, di qué capítulo se hace más pesado y por qué.\n'+t}]}]})
print(''.join(p.get('text','') for p in d['candidates'][0]['content']['parts']))
