# Nombra las líneas en los videos (DISENO 5.4j): cada vez que la partida entra en una línea con nombre
# del libro de aperturas (3.865 líneas de la app), el video la anuncia y la muestra arriba.
# También agrega a las celadas en qué apertura ocurren. Entrada/salida: vc8.json.
import json, re
src = open('/home/claude/ajedrez/index.html', encoding='utf-8').read()
i = src.index("const FAMES=") + len("const FAMES="); j = src.index("};", i) + 1
FAMES = json.loads(src[i:j])
P = {"Variation": "Variante", "Attack": "Ataque", "Gambit": "Gambito", "Defense": "Defensa", "System": "Sistema", "Line": "Línea", "Countergambit": "Contragambito", "Counterattack": "Contraataque", "Opening": "Apertura", "Trap": "Trampa"}
FIX = {"Main Line": "línea principal", "Main line": "línea principal", "Exchange": "del Cambio", "Advance": "del Avance", "Classical": "Clásica", "Closed": "Cerrada", "Open": "Abierta", "Modern": "Moderna", "Normal": "Normal", "Accepted": "Aceptado", "Declined": "Declinado", "Symmetrical": "Simétrica", "Fianchetto": "del fianchetto", "Two Knights": "Dos Caballos", "Three Knights": "Tres Caballos", "Four Knights": "Cuatro Caballos", "Old": "Antigua", "Exchange Variation": "variante del Cambio", "Advance Variation": "variante del Avance"}
W = [("King's Indian", "India de Rey"), ("Queen's Indian", "India de Dama"), ("Queen's Pawn", "Peón de Dama"), ("King's Pawn", "Peón de Rey"), ("Queen's Gambit", "Gambito de Dama"), ("King's Gambit", "Gambito de Rey"),
     ("Sicilian", "Siciliana"), ("Spanish", "Española"), ("Scotch", "Escocesa"), ("Dutch", "Holandesa"), ("English", "Inglesa"), ("Vienna", "Vienesa"), ("Slav", "Eslava"), ("Dragon", "Dragón"),
     ("Accelerated", "acelerado"), ("Reversed", "invertida"), ("Double", "doble"), ("Orthodox", "Ortodoxa"), ("Traditional", "tradicional"), ("Center", "del Centro"), ("Knights", "Caballos"),
     ("Knight", "del Caballo"), ("Bishop's", "del Alfil"), ("Bishop", "del Alfil"), ("Siberian", "siberiana"), ("Leningrad", "Leningrado"), ("Czech", "checa"), ("Indian", "India"), ("Pawn", "Peón"), ("Queen", "Dama"), ("King", "Rey"), ("Polish", "Polaca"), ("Berlin", "Berlinesa"), ("Exchange", "del Cambio"), ("Advance", "del Avance")]
def trad(x):
    for a, b in W: x = re.sub(r"\b" + re.escape(a) + r"\b", b, x)
    return x
def part(x):
    x = x.strip()
    m = re.match(r"^(.*?)\s+(Gambit|Countergambit)\s+(Accepted|Declined)$", x)
    if m: return f"{'Gambito' if m.group(2)=='Gambit' else 'Contragambito'} {trad(m.group(1))} {'aceptado' if m.group(3)=='Accepted' else 'declinado'}"
    if x in FIX: return FIX[x]
    m = re.match(r"^(.*?)\s+(Variation|Attack|Gambit|Defense|System|Line|Countergambit|Counterattack|Trap|Opening)(\s+Deferred)?$", x)
    if m:
        b = FIX.get(m.group(1), trad(m.group(1))); w = P[m.group(2)]
        return f"{w.lower() if w in ('Variante', 'Línea', 'Sistema') else w} {b}" + (" diferida" if m.group(3) else "")
    return trad(x)
def es(name):
    fam, _, rest = name.partition(":")
    f = FAMES.get(fam.strip()) or part(fam.strip())
    f = f[0].upper() + f[1:]
    if not rest: return f
    return f + ", " + ", ".join(part(p) for p in rest.split(","))
DB = {}
for _, name, line in json.load(open('/home/claude/ajedrez/openings.json')): DB.setdefault(line, name)
def nombre_de(moves):
    """el nombre de la línea más larga del libro que coincide con el comienzo de estas jugadas"""
    best = None
    for k in range(len(moves), 0, -1):
        n = DB.get(" ".join(moves[:k]))
        if n: return es(n), k
    return None, 0
V = json.load(open('vc8.json')); nl = 0
for v in V:
    tr = v['tr'].split() if v['tr'] else []
    for var in v['v']:
        ms = var['m'].split(); full = tr + ms; ln = {}; last, _ = nombre_de(tr)
        for i in range(len(ms)):
            n = DB.get(" ".join(full[:len(tr) + i + 1]))
            if n:
                n2 = es(n)
                if n2 != last: ln[str(i)] = n2; last = n2
        if ln: var['ln'] = ln; nl += len(ln)
        for c in var.get('c', []):
            if c.get('t00') and 'en la' not in c['t00'] and 'en el' not in c['t00']:
                pre = full[:c['at']]; n, _ = nombre_de(pre)
                if n: c['ap'] = n
        if v['k'] == "Celadas clásicas":
            n, _ = nombre_de(ms)
            if n: var['ap'] = n
json.dump(V, open('vc8.json', 'w'), ensure_ascii=False, separators=(",", ":"))
print(nl, "nombres de línea anunciados en los videos")
