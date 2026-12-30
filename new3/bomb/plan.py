"""HOW CLOSE WAS IT? (Goldsboro, North Carolina, January 24, 1961): one plan for the picture (tools/edit.py) and the sound (tools/mix.py). ('b/a1', second, options): b = new3/bomb/out/shots; w('word', n, dt) = a spoken word, at('b/a1', dt) = a moment inside a shot"""
NF = 975
shots([
 # hook: it has just gone into the field, the cloth comes down into the tree
 ('b/a1', 0., dict(z=(1.03, 1.10), c=(.50, .62))), ('b/a2', 1.25, dict(tr='zoom', z=(1.02, 1.08), c=(.45, .55))), ('b/a3', 2.35, dict(tr='zoom', cap=.74)), ('b/a4', 3.30, dict(tr='snap', cap=.76)), ('b/a5', 4.64, dict(tr='whip', cap=.76)),
 # the bomber
 ('b/b1', 5.72, dict(tr='flash', cap=.76)), ('b/b2', 6.92, dict(tr='zoom', cap=.76)),
 # how big
 ('b/c1', 8.05, dict(tr='flash', cap=.76)), ('b/c2', 9.14, dict(tr='zoom', cap=.76)), ('b/c3', 10.14, dict(cap=.76)),
 # it arms itself
 ('b/d1', 11.62, dict(tr='flash', cap=.76)), ('b/d2', 12.98, dict(tr='zoom', cap=.74)), ('b/d3', 13.80, dict(tr='whip', cap=.76)), ('b/e1', 15.10, dict(tr='zoom', cap=.76)), ('b/e2', 16.30, dict(tr='zoom', cap=.44)), ('b/e3', 17.46, dict(tr='zoom', cap=.76)),
 # the tree, the switch
 ('b/f1', 18.62, dict(tr='flash', cap=.74)), ('b/f2', 20.12, dict(tr='zoom', cap=.76)), ('b/f3', 21.05, dict(tr='whip', cap=.74)), ('b/g1', 21.80, dict(tr='snap', cap=.74)),
 # the other one
 ('b/h1', 23.28, dict(tr='flash', cap=.76)), ('b/h2', 24.33, dict(tr='zoom', cap=.76)), ('b/h3', 25.42, dict(tr='flash', cap=.76)),
 # still there
 ('b/i1', 26.88, dict(tr='zoom', cap=.76)), ('b/i2', 27.92, dict(cap=.74)), ('b/j1', 28.84, dict(tr='zoom', cap=.76)),
 # the choice
 ('b/k1', 30.16, dict(tr='flash', cap=.76)), ('b/k2', 31.36, dict(tr='zoom', cap=.76))])
WHT, YEL = (255, 255, 255), (255, 212, 0)
TITLE, TITLE_Y, TITLE_END = [([('HOW CLOSE', WHT)], 150, 0), ([('WAS IT?', YEL)], 176, 164)], 300, 2.28
SKIP = [(0., 2.30)]; HOOK = 4.5
LAND, SNAP_, FLARE, OPEN, ROD1, ROD2, NEEDLE, CONTACT, CAUGHT, STICK, STOP_, HIT_, DIG, STAB = .06, at('b/b1', .55), at('b/c3', .10), at('b/d1', .24), at('b/d3', .22), at('b/d3', .54), at('b/e2', .18), at('b/e3', .60), at('b/f1', .40), at('b/f1', .78), at('b/g1', .34), at('b/h2', .075), at('b/h3', .30), at('b/k1', .28)
TOP = [(3.38, 5.66, 'card', ('JANUARY 24, 1961', 'NEAR GOLDSBORO'), dict(y=385)), (6.98, 8.00, 'card', ('8 AIRMEN ABOARD', '5 SURVIVED'), dict(y=385)), (8.12, 9.10, 'big', [('3.8 ', YEL), ('MEGATONS', WHT)], dict(s=120, y=300)), (9.20, 10.12, 'big', [('HIROSHIMA', WHT)], dict(s=140, y=330)), (10.18, 11.58, 'big', [('ONE ', WHT), ('BOMB', YEL)], dict(s=150, y=330)),
       (21.90, 23.24, 'card', ('NUCLEAR LAB MEMO, 1969', 'NOW DECLASSIFIED'), dict(y=300)), (27.98, 28.80, 'card', ('ABOUT', '180 FEET DOWN'), dict(y=385)), (30.24, 31.32, 'big', [('GET IT ', WHT), ('OUT', YEL)], dict(s=150, y=330)), (31.42, END, 'big', [("DON'T ", YEL), ('TOUCH IT', WHT)], dict(s=140, y=330))]
IMP = [(0., 1.3), (1.25, .3), (2.35, .3), (3.30, .4), (4.64, .4), (SNAP_, .8), (6.92, .4), (8.05, .5), (FLARE, .7), (OPEN, 1.0), (ROD1, .4), (ROD2, .4), (15.10, .3), (NEEDLE, .3), (CONTACT, .6), (CAUGHT, .5), (STICK, 1.2), (STOP_, 1.0), (HIT_, 1.7), (25.42, .4), (28.84, .3), (STAB, .8), (31.36, .5)]
FILES = {}; STARTS = {}
def SFX(): return []
BEDS = []
SONG = 'm1.mp3'; MUSIC = [(0., END, 0., '')]; MUFFLE = []; DROP = []; LIFT = {}
