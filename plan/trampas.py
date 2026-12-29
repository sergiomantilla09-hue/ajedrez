# Castiga y cuídate: por cada apertura, el error típico del rival y la trampa en la que caerías tú. construir.py --comprobar revisa todo con Stockfish.
# id: (castiga, cuidate, trampa de la sección Castígalos o "")
#   castiga = (nombre, jugadas hasta el error del rival incluido, tu castigo)
#   cuidate = (nombre, jugadas hasta tu turno, la jugada natural que pierde, cómo te castigan)
TR={
"trampas-italiana":(("Mate de Légal","e4 e5 Nf3 d6 Bc4 Bg4 Nc3 g6","Nxe5 Bxd1 Bxf7+ Ke7 Nd5#"),("Trampa Blackburne-Shilling","e4 e5 Nf3 Nc6 Bc4 Nd4","Nxe5","Qg5 Nxf7 Qxg2"),"legal"),
"trampas-cg5":(("Gambito Jerome","e4 e5 Nf3 Nc6 Bc4 Bc5 Bxf7+","Kxf7 Nxe5+ Nxe5"),("Ataque Fegatello (Hígado frito)","e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5","Nxd5","d4"),"friedliver"),
"trampas-dama":(("Mate del Pastor","e4 e5 Qh5 Nc6 Bc4 g6 Qf3 Nf6 Qb3","Nd4"),("Jaque en e5","e4 e5 Qh5","g6","Qxe5+"),"pastor"),
"trampas-raras":(("Defensa Damiano","e4 e5 Nf3 f6 Nxe5 fxe5","Qh5+ Ke7 Qxe5+ Kf7 Bc4+"),("Damiano con De7","e4 e5 Nf3 f6 Nxe5 Qe7","Qh5+","g6 Nxg6 Qxe4+"),"damiano"),
"trampas-gd":(("Trampa del Elefante","d4 d5 c4 e6 Nc3 Nf6 Bg5 Nbd7 cxd5 exd5 Nxd5","Nxd5 Bxd8 Bb4+"),("Trampa Rubinstein","d4 d5 Nf3 Nf6 c4 e6 Bg5 Nbd7 e3 Be7 Nc3 O-O Rc1 Re8 Qc2 a6 cxd5 exd5 Bd3 c6 O-O Ne4 Bf4","f5","Nxd5 cxd5 Bc7"),"elefante_qgd"),
"trampas-sicil":(("Dragón con Cg4","e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 g6 Be3 Ng4","Bb5+ Bd7 Qxg4"),("Trampa siberiana","e4 c5 d4 cxd4 c3 dxc3 Nxc3 Nc6 Nf3 e6 Bc4 Qc7 O-O Nf6 Qe2 Ng4","h3","Nd4"),"siberia"),
"trampas-francesa":(("Trampa del avance","e4 e6 d4 d5 e5 c5 c3 Nc6 Nf3 Qb6 Bd3 cxd4 cxd4 Nxd4","Nxd4 Qxd4 Bb5+"),("El peón de b2","e4 e6 d4 d5 e5 c5 c3 Nc6 Nf3 Qb6 Be2 cxd4 cxd4 Nh6 Nc3 Nf5","Be3","Nxe3 fxe3 Qxb2"),""),
"trampas-caro":(("Mate ahogado en la Caro-Kann","e4 c6 d4 d5 Nc3 dxe4 Nxe4 Nd7 Qe2 Ngf6","Nd6#"),("Trampa Schuster-Carls","e4 c6 d4 d5 Nc3 dxe4 Nxe4 Nf6 Ng3 h5 Bg5 h4","Bxf6","hxg3 Be5 Rxh2"),"ahogado_ck"),
"trampas-petrov":(("Petrov copiona","e4 e5 Nf3 Nf6 Nxe5 Nxe4 Qe2 Nf6","Nc6+"),("Gambito Stafford","e4 e5 Nf3 Nf6 Nxe5 Nc6 Nxc6 dxc6 e5 Ne4","d3","Bc5"),"stafford"),
"trampas-rey":(("Jaque en h4","e4 e5 f4 Bc5 fxe5","Qh4+ g3 Qxe4+"),("No defiendas con f6","e4 e5 f4 exf4 Nf3 g5 h4","f6","Nxg5 fxg5 Qh5+"),""),
"trampas-espanola":(("Trampa Tarrasch","e4 e5 Nf3 Nc6 Bb5 d6 d4 Bd7 Nc3 Nf6 O-O Be7 Re1 O-O","Bxc6 Bxc6 dxe5 dxe5 Qxd8 Raxd8 Nxe5"),("Arca de Noé","e4 e5 Nf3 Nc6 Bb5 a6 Ba4 d6 d4 b5 Bb3 Nxd4 Nxd4 exd4","Qxd4","c5 Qd5 Be6 Qc6+ Bd7 Qd5 c4"),"noah"),
"trampas-gd2":(("Trampa Cambridge Springs","d4 d5 c4 e6 Nc3 Nf6 Bg5 Nbd7 e3 c6 Nf3 Qa5 Nd2 Bb4 Qc2 O-O Bd3","dxc4"),("El peón de c4","d4 d5 c4 dxc4 e3 b5 a4","c6","axb5 cxb5 Qf3"),"")}
