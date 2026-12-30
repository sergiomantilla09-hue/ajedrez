# Repasa que lo dicho coincida con el tablero: piezas y casillas nombradas junto a cada jugada, y rayos que salen de una pieza que de verdad llega.
# Uso: python coherencia.py <id>   · lo que sale es para leerlo a mano: un aviso puede ser una idea que se menciona sin jugarse
import re,sys,chess
import estudio as E
N={'K':'rey','Q':'dama','R':'torre','B':'alfil','N':'caballo'}
for C in E.lee(sys.argv[1])['caps']:
    for S in C['seg']:
        f=S['base'][:4]=='fen:';b=chess.Board(S['base'][4:]) if f else chess.Board()
        if not f:[b.push_san(s) for s in S['base'].split()]
        for x in S['esc']:
            v=x['v'].lower();p=0;ant=b.copy();o=[]
            for s in x['m']:
                m=b.parse_san(s);q=s.rstrip('+#');pz=N.get(q[0],'peón')
                if q[0]=='O':i=v.find('enroc',p)
                else:
                    c=q[-2:];i=v.find(c,p)
                    if i>=0 and pz not in v[max(0,i-60):i]:o.append(f'{s}: no dice {pz} antes de {c}')
                if i<0:o.append(f'{s}: no se nombra la casilla')
                else:p=i+1
                b.push(m)
                if b.is_check()and '#' not in s and 'jaque' not in v:o.append(f'{s}: jaque sin decir')
            for r in x['r']:
                a,z,_=r.split();A,Z=chess.parse_square(a),chess.parse_square(z);P=b.piece_at(A)
                if not P:o.append(f'rayo {a}-{z}: {a} vacía');continue
                t=b.copy();t.turn=P.color
                if Z not in b.attacks(A) and not any(m.from_square==A and m.to_square==Z for m in t.pseudo_legal_moves):
                    e=[chess.square_name(q)+'='+b.piece_at(q).symbol() for q in chess.SquareSet(chess.between(A,Z)) if b.piece_at(q)];o.append(f'rayo {a}-{z} ({P.symbol()}): no llega directo, en medio {e}')
            for c in re.findall(r'\b([a-h][1-8])\b',v):
                pass
            if o:print(f"{x['n']}: {x['v']}\n     "+'\n     '.join(o))
