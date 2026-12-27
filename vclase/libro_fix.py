# Gambitos de teoría: si la jugada está en el libro de aperturas y Stockfish (prof. 12) la marca como "error" (pierde 1–2),
# se muestra como Teoría: es un gambito conocido, no un error de la línea (DISENO 5.4h).
import chess, json
BOOK = set()
for _, _, line in json.load(open('/home/claude/ajedrez/openings.json')):
    b = chess.Board()
    for u in line.split():
        try: b.push_uci(u)
        except Exception: break
        BOOK.add(b.epd())
V = json.load(open('vc8.json')); n = 0
for v in V:
    tr = v['tr'].split() if v['tr'] else []
    for var in v['v']:
        if not var.get('an'): continue
        b = chess.Board()
        for u in tr: b.push_uci(u)
        for i, u in enumerate(var['m'].split()[:len(var['an'])]):
            b.push_uci(u)
            if var['an'][i][0] == 'E' and b.epd() in BOOK: var['an'][i] = 'L' + var['an'][i][1:]; n += 1
json.dump(V, open('vc8.json', 'w'), ensure_ascii=False, separators=(",", ":")); print(n, "gambitos de teoría corregidos")
