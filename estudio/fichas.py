#!/usr/bin/env python3
"""Revisa fichas.json, «Para recordar» de cada lección (DISENO.md 5.4v), y lo deja escrito en limpio. Uso: python3 estudio/fichas.py   (pip install chess)
Cada ficha: n pestaña (16 letras) · q título, que afirma y no pregunta · p pasos [una a tres palabras, detalle] · x nota · f posición (o j: jugadas, que aquí se vuelven f)
· l "b" si se mira desde las negras · a flechas «c4f7 oro» (oro, cian, rojo) · v nombre del camino de la videoclase donde se explica."""
import json, os, sys, chess
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(A)
D = json.load(open("fichas.json")); I = {x["id"]: x for x in json.load(open("animadas/indice.json"))}; mal = []
IDS = {e["id"] for t in json.load(open("camino.json")) for e in t["e"]}
for k in I:
    if k not in D: mal.append(f"{k}: tiene videoclase y no tiene ficha")
for k, L in D.items():
    if k not in IDS: mal.append(f"{k}: no es una lección del plan")
    if k in I: S = [s["n"] for s in json.load(open(f"animadas/{k}-{I[k]['h']}.json"))["seg"]]
    else: S = [l[2:].split("|")[0].strip() for l in open(f"estudio/animadas/guiones/{k}.txt") if l.startswith("= ")]
    if not 1 <= len(L) <= 3: mal.append(f"{k}: van de una a tres fichas")
    for c in L:
        y = f"{k}, {c['n']}: "; b = chess.Board()
        if "j" in c:
            for s in c.pop("j").split(): b.push_san(s)
            c["f"] = b.fen()
        b = chess.Board(c["f"])
        if not b.is_valid(): mal.append(y + "posición imposible")
        if S.count(c["v"]) != 1: mal.append(y + f"el camino «{c['v']}» está {S.count(c['v'])} veces en la videoclase")
        if len(c["n"]) > 16: mal.append(y + "la pestaña no cabe")
        if not 2 <= len(c["p"]) <= 5: mal.append(y + "van de dos a cinco pasos")
        for s, t in c["p"]:
            if len(s) > 17 or len(t) > 62: mal.append(y + f"paso muy largo: {s} ({len(s)}, {len(t)})")
        if len(c["q"]) > 70 or len(c["x"]) > 72: mal.append(y + "título o nota muy larga")
        if "?" in c["q"]: mal.append(y + "el título pregunta: la ficha da la información")
        for a in c["a"]:
            m, col = a.split()
            if col not in ("oro", "cian", "rojo"): mal.append(y + "color " + col)
            # la primera flecha de cada cadena sale de una pieza; las demás, de donde llega otra
            if not b.piece_at(chess.parse_square(m[:2])) and not any(o[2:4] == m[:2] for o in c["a"]): mal.append(y + f"la flecha {m} no sale de una pieza")
open("fichas.json", "w").write("{\n" + ",\n".join(f'"{k}":[\n ' + ",\n ".join(json.dumps(c, ensure_ascii=False, separators=(",", ":")) for c in L) + "\n]" for k, L in D.items()) + "\n}\n")
print("\n".join(mal) or f"OK: {len(D)} lecciones, {sum(map(len, D.values()))} fichas"); sys.exit(bool(mal))
