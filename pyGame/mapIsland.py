# Imagem dos "edificios"
LANDMARKS = [
    ("farol.webp", 82, 46, 170, 0.55, 0.30),
    ("igreja.webp", 125, 82, 260, 0.75, 0.35),
    ("house.webp", 72, 96, 230, 0.80, 0.35),
    ("house.webp", 95, 140, 230, 0.80, 0.35),
    ("house.webp", 62, 158, 230, 0.80, 0.35),
    ("castle.webp", 73, 382, 560, 0.85, 0.28),
    ("vulcon.webp", 372, 178, 820, 0.90, 0.65),

]

#Onde o jogador nasce
SPAWN_IMG = (210, 300)

#Inimigos com posição fixa no mapa
ENEMY_FIXED_SPAWNS = {
    "Teostra": (372, 182),
    "Godzilla": (310, 290),
    "Zoro X Sanji": (15, 15)
}

#   W  mar (impassável)
#   .  relva livre
#   L  lago (deixa o jogador lento)
#   T  árvore
#   B  árvore gigante
#   m  cogumelo (decoração)
#   s  pedra pequena (decoração)
ISLAND_ROWS = [
    "W.WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW",
    "..WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW",
    "...WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW",
    ".WWWW.........m.m......s....................s.m.W",
    "WWWW..s..........s..TT..s.....T.........sms...s.W",
    "WWW.TT.....ss......TT..smmT.....TT..............W",
    "WWW....s..........mTT......TT..T.m...........ms.W",
    "WWW..T.m.m.........ss...TTT..msTTT..............W",
    "WW..............m......T.......TT.......m....s..W",
    "WWW...............ms.....s.T...T...s............W",
    "WWW...........m.s.........T.Tm.......m..........W",
    "WWW....sm...s.............TTT.T....m............W",
    "WWW..mm.....m.......m....T.TT.TTT...............W",
    "WWW..ss..................TT.TsTTT...............W",
    "WWW.............m......mmm.T.TT.T...............W",
    "WW..m.......s.m..........m.T...T................W",
    "WWss.............s.......T....m.................W",
    "WW..........s...s.s..s.......TTT................W",
    "WW................B.........TTs...m.............W",
    "WW......s.....s...m.....s....T..................W",
    "WW.....m....s..s..sms............s..............W",
    "WW......s................m.......Tm.............W",
    "WW.....s......m....m.............T..............W",
    "WW......s........m............sm.mT........m....W",
    "WW..m.sm.........................TT.m.....m....sW",
    "WW.m..........m.s.mm...............TT..TT.T.T.s.W",
    "WW..............s...Ts....msm.....s...sTTT.TT..WW",
    "WW..m..s.......ss..sTTmT....sm....s...T.TTT....WW",
    "WW................s....s..m..........TTT..T....WW",
    "WWs.m.............s.........LLLLLLLL........T..WW",
    "WW.......m...m...m..m.......LLLLLLLLLL.......T.WW",
    "WW.m.s....s....m..s.........LLLLLLLLLLLLL...s.sWW",
    "WW....s........ss..sm.......LLLLLLLLLLLLLL.....WW",
    "WW..m......Tsm..s...........LLLLLLLLLLLLLLL....WW",
    "WW.m........m....m........s..LLLLLLLLLLLLL.....WW",
    "WW..s...s.....ms.............LLLL.LLLLLLL.....sWW",
    "WW.............m...........s.......LLLLLL....T.WW",
    "WW.........ss..s............................m..WW",
    "WWm..........m......m.........T...s........T.T.WW",
    "WW............s............m........m....s...T.WW",
    "WW..........s.........m.s.............ms..T....WW",
    "WW.............s................s..........T...WW",
    "WW.s............s......m....m..Tm.......s..T..WWW",
    "WW..........m...........sB.......s...s....TTT.WWW",
    "WW..........s.......m.m.TT............s.....T.WWW",
    "WW......................m.........mm..........WWW",
    "WW..m.mm..s.m..........T....s.....s.s......m.sWWW",
    "WW...T...............T...............s.....T..WWW",
    "WW..............m....TTs.s.......s........TT...WW",
    "WW..T.T..mm...........TT.......m......B...mTTT.WW",
    "WW..s.......s.............m....................WW",
    "WW...mT.m.......s.............m..........s.....WW",
    "WWW...T.....s........................m..mm....sWW",
    "WWW......s.s............ss..mm..m..............WW",
    "WWWW.....s..m.............m..........m....T....WW",
    "WWWW.m..m.....T...s.....ss........m.....s.T....WW",
    "WWWW......m.s...T....m..Bs....m..s...T.s....ss.WW",
    "WWWWWW..ss..............m...T..................WW",
    "WWWWWWWW........m..........................Tmm.WW",
    "WWWWWWWWWW..m................s.m.....Tm...sT...WW",
    "WWWWWWWWWWWW...m....m....m.T...T...m.......s...WW",
    "WWWWWWWWWWWWWm......sm....T.s.m....ss......T...WW",
    "WWWWWWWWWWWWWWW....s....s.....s.........T.s...WWW",
    "WWWWWWWWWWWWWWWWW..m.s...m.....msm....m....m.WWWW",
    "WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW",
    "WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW",
]