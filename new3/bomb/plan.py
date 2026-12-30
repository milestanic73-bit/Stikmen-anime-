"""HOW CLOSE WAS IT? (Goldsboro, North Carolina, January 24, 1961): one plan for the picture (tools/edit.py) and the sound (tools/mix.py). ('b/a1', second, options): b = new3/bomb/out/shots; w('word', n, dt) = a spoken word, at('b/a1', dt) = a moment inside a shot"""
NF = 975
shots([
 # hook: it has just gone into the field, the cloth comes down into the tree
 ('b/a1', 0., dict(z=(1.03, 1.10), c=(.50, .62), cap=.76)), ('b/a2', 1.25, dict(tr='zoom', z=(1.02, 1.08), c=(.45, .55), cap=.76)), ('b/a3', 2.35, dict(tr='zoom', cap=.76)), ('b/a4', 3.30, dict(tr='snap', cap=.76)), ('b/a5', 4.64, dict(tr='whip', cap=.76)),
 # the bomber
 ('b/b1', 5.72, dict(tr='flash', cap=.76)), ('b/b2', 6.92, dict(tr='zoom', cap=.76)),
 # how big
 ('b/c1', 8.05, dict(tr='flash', cap=.76)), ('b/c2', 9.14, dict(tr='zoom', cap=.76)), ('b/c3', 10.14, dict(cap=.76)),
 # it arms itself: two rods are torn out as it leaves the plane, then the parachute, then the works inside
 ('b/d3', 11.62, dict(tr='flash', cap=.76)), ('b/d1', 12.80, dict(tr='zoom', cap=.76)), ('b/d2', 13.84, dict(tr='zoom', cap=.76)), ('b/e1', 15.10, dict(tr='zoom', cap=.76)), ('b/e2', 16.30, dict(tr='zoom', cap=.725)), ('b/e3', 17.46, dict(tr='zoom', cap=.76)),
 # the tree, the switch
 ('b/f1', 18.62, dict(tr='flash', cap=.76)), ('b/f2', 20.12, dict(tr='zoom', cap=.76)), ('b/f3', 21.05, dict(tr='whip', cap=.76)), ('b/g1', 21.80, dict(tr='snap', cap=.70)),
 # the other one
 ('b/h1', 23.28, dict(tr='flash', cap=.76)), ('b/h2', 24.10, dict(tr='zoom', cap=.76)), ('b/h3', 25.42, dict(tr='flash', cap=.70)),
 # still there
 ('b/i1', 26.88, dict(tr='zoom', cap=.76)), ('b/i2', 27.92, dict(cap=.76)), ('b/j1', 28.84, dict(tr='zoom', cap=.76)),
 # the choice
 ('b/k1', 30.16, dict(tr='flash', cap=.76)), ('b/k2', 31.36, dict(tr='zoom', cap=.76))])
WHT, YEL = (255, 255, 255), (255, 212, 0)
TITLE, TITLE_Y, TITLE_END = [([('2 NUKES', WHT)], 184, 0), ([('1 SWITCH', YEL)], 184, 188)], 222, 1.20
SKIP = [(0., 1.20), (11.60, 12.00)]; HOOK = 4.5
LAND, SNAP_, FLARE, OPEN, ROD1, ROD2, NEEDLE, CONTACT, CAUGHT, STICK, STOP_, HIT_, DIG, STAB = .06, at('b/b1', .55), at('b/c3', .10), at('b/d1', .24), at('b/d3', .22), at('b/d3', .54), at('b/e2', .18), at('b/e3', .34), at('b/f1', .40), at('b/f1', .78), at('b/g1', .34), at('b/h2', .16), at('b/h3', .30), at('b/k1', .28)
TOP = [(3.38, 4.58, 'card', ('JANUARY 24, 1961', 'NEAR GOLDSBORO'), dict(y=385)), (5.84, 8.00, 'card', ('8 AIRMEN ABOARD', '5 SURVIVED'), dict(y=385)), (8.12, 9.10, 'big', [('3.8 ', YEL), ('MEGATONS', WHT)], dict(s=120, y=300)), (9.20, 10.12, 'big', [('HIROSHIMA', WHT)], dict(s=140, y=330)), (10.18, 11.58, 'big', [('ONE ', WHT), ('BOMB', YEL)], dict(s=150, y=330)), (11.90, 12.76, 'card', ('ARMING RODS', 'PULLED OUT'), dict(x=285, y=385)),
       (21.90, 23.24, 'card', ('NUCLEAR LAB MEMO, 1969', 'NOW DECLASSIFIED'), dict(y=300)), (25.50, 26.84, 'card', ('WEEKS OF DIGGING', 'THE PIT KEPT FLOODING'), dict(y=385)), (26.96, 27.86, 'big', [('TODAY', YEL)], dict(s=150, y=330)), (27.98, 28.80, 'card', ('ABOUT', '180 FEET DOWN'), dict(y=385)), (30.30, END, 'card', ('YOU CAN FARM HERE', 'NO DIGGING BELOW 5 FEET'), dict(y=300))]
IMP = [(0., 1.3), (1.25, .3), (2.35, .3), (3.30, .4), (4.64, .4), (SNAP_, .8), (6.92, .4), (8.05, .5), (FLARE, .7), (OPEN, 1.0), (ROD1, .4), (ROD2, .4), (15.10, .3), (NEEDLE, .3), (CONTACT, .6), (CAUGHT, .5), (STICK, 1.2), (STOP_, 1.0), (HIT_, 1.7), (25.42, .4), (28.84, .3), (STAB, .8), (31.36, .5)]
FILES = dict(hitearth='impact1', hitfield='impact2', chute='chute2', chute1='chute1', wing='wing1', fall1='fall1', fall2='fall2', match='match1', match2='match2', clock='clock2', clock1='clock1', rods='rods1', rods2='rods2', power='power1', branch='tree2', branch1='tree1', dig='dig1', dig2='dig2', morning='morning', night='night', phone='phone2', pulse='pulse1', buzz='pulse2')
STARTS = dict(hitearth=.07, hitfield=.08, chute=.10, chute1=.58, match=.08, match2=.05, rods=.42, rods2=.10, branch=.36, branch1=.28, dig=.16, phone=.04, pulse=.36, buzz=.10)
def SFX():
    E = []
    def e(t, k, rel, dur=None, **o): E.append(dict(t=t, k=k, rel=rel, dur=dur, **o))
    def hit(t, v=0., sub=0.): e(t, 'boom', v, 1.7, hit=1); e(t, 'sub', v - 2 + sub, .9)
    hit(0, 4., 1.); e(0, 'hitearth', 3, 1.3, hit=1); e(.10, 'branch1', -5, .8); e(.30, 'chute', -7, .9, off=.35, fi=.05); e(1.15, 'whoosh', -7, .5); e(1.20, 'fall1', 0, 1.05); e(2.25, 'whoosh', -7, .5); e(2.35, 'fall2', -5, .85, off=.30, fi=.05)
    e(3.20, 'whoosh', -6, .5); hit(3.30, -8.); e(3.34, 'door', -3, .6); e(3.62, 'gasp', -8, .55, off=.40); e(4.54, 'whoosh', -8, .5); e(4.63, 'clack', -7, .25); e(4.66, 'radio', -15, 1.0, fi=.05)
    e(5.62, 'whoosh', -6, .5); e(5.70, 'wing', 2, 1.45, off=.32, fi=.05); hit(SNAP_, 0., 1.); e(6.82, 'whoosh', -8, .5); e(6.95, 'fall1', -3, 1.0)
    e(7.95, 'whoosh', -6, .5); hit(8.05, -2.); e(8.16, 'click', -8, .2); e(8.62, 'inhale', -12, .4); e(9.04, 'whoosh', -9, .5); e(9.18, 'match', 0, .8, hit=1); e(FLARE - .10, 'match2', 0, .6); e(FLARE, 'whoosh', -1, .7); hit(FLARE, 2., 1.); e(FLARE + .05, 'fire', -1, 1.35, fi=.10)
    e(11.52, 'whoosh', -7, .5); e(11.62, 'fall2', -7, .6, off=.30, fi=.05); e(ROD1 - .04, 'rods', 0, .45, hit=1); e(ROD2 - .04, 'rods2', -1, .60, hit=1); e(12.70, 'whoosh', -8, .5); e(OPEN - .02, 'chute', 4, 1.0, hit=1); hit(OPEN, 1., 1.); e(13.74, 'whoosh', -10, .5); e(13.90, 'chute1', -10, 1.0, off=1.0, fi=.1)
    e(15.00, 'whoosh', -8, .5); e(15.10, 'clock', -3, 1.25); e(15.12, 'click', -4, .2); e(16.20, 'whoosh', -8, .5); e(16.30, 'power', -4, 1.2); e(NEEDLE, 'clack', -5, .3); e(NEEDLE + .52, 'tock', -6, .3); e(17.36, 'whoosh', -8, .5); e(17.50, 'groan', -12, .7); e(CONTACT - .02, 'clack', 0, .3, hit=1); e(CONTACT, 'spark', -1, .6); hit(CONTACT, -4.)
    e(18.52, 'whoosh', -6, .5); e(18.62, 'fall2', -6, .5, off=.35, fi=.04); e(CAUGHT - .04, 'branch', 2, 1.0, hit=1); hit(STICK, 2., 1.); e(STICK, 'hitfield', 2, 1.0, hit=1); e(20.02, 'whoosh', -9, .5); e(20.20, 'click', -8, .2); e(20.95, 'whoosh', -8, .5); e(21.05, 'buzz', -4, .75); e(STOP_ - .95, 'riser', -6, .93); e(21.10, 'arc', -10, .9)
    e(STOP_ - .02, 'pulse', 3, .7, hit=1); hit(STOP_, 1., 1.); e(STOP_, 'slam', -5, .5)
    e(23.18, 'whoosh', -5, .5); e(23.28, 'fall2', 2, .96, off=.10); e(HIT_ - .85, 'riser', -5, .83); hit(HIT_, 6., 2.); e(HIT_, 'hitearth', 5, 1.4, hit=1); e(HIT_ + .16, 'gravel', -4, .9); e(HIT_ + .42, 'splash2', -8, .5); e(25.32, 'whoosh', -8, .5); e(DIG - .10, 'dig', 0, 1.3)
    e(26.78, 'whoosh', -5, .5); e(26.95, 'scrape', -9, .9); e(26.95, 'rushlow', -6, .95, fi=.08); hit(27.92, -4.); e(27.96, 'ping', -8, .8); e(28.74, 'whoosh', -5, .5); e(28.90, 'rushlow', -8, .5, fi=.05)
    e(30.06, 'whoosh', -7, .5); e(STAB - .02, 'dig2', 1, .35, off=.02, hit=1); hit(STAB, -4.); e(31.26, 'whoosh', -8, .5); e(31.40, 'steps', -10, .8); e(END - .42, 'riser', -7, .42)
    return E
BEDS = [('night', 0, 1.30, -12, 0), ('rushlow', 1.2, 3.35, -9, 0), ('night', 3.25, 4.70, -11, 2.), ('room', 4.6, 5.75, -14, 0), ('jet', 5.65, 8.10, -11, 1.), ('fire', 5.7, 8.05, -12, .5), ('night', 8.0, 9.2, -11, 5.), ('room', 9.1, 10.2, -15, 0), ('rushlow', 11.6, 15.15, -9, 1.), ('hum', 15.05, 18.65, -13, 0), ('night', 18.55, 21.1, -11, 1.), ('hum', 21.0, 23.3, -12, 3.), ('rushlow', 23.2, 24.30, -7, 2.), ('night', 24.25, 25.50, -11, 4.), ('morning', 25.40, 26.95, -13, 3.), ('drips', 25.4, 26.95, -12, 0), ('hum', 26.85, 28.9, -13, 5.), ('morning', 28.9, END, -7, 0)]
# m1: 124.1 beats, bars of 1.934 s from 0.000; one bar is left out at 23.21, so "the other" starts on the bar where the horns come in and the last chord ends with the film; after the switch the music plays as if behind a wall
SONG = 'm1.mp3'; MUSIC = [(0., 23.21, 0., ''), (23.21, END, 25.144, '')]; MUFFLE = [(STOP_ + .02, 23.16)]; DROP = [(STICK, .22), (STOP_, .20), (HIT_, .24)]; LIFT = {'By accident.': 2.4, 'Would you dig it up... or leave it alone?': 1.2}
SOFTER = [(13.13, 13.72, -7.), (19.11, 19.36, -6.), (19.49, 20.02, -8.), (24.20, 24.33, -2.), (24.33, 24.70, -9.), (24.70, 25.40, -5.), (25.42, 25.64, -3.), (27.46, 28.74, -3.)]   # effects step back 80 ms after the blow: "parachute", "caught in a tree", "a field so hard", "they", "is still down there"
BREAK = [w('two', 1), w('times'), w('hit'), w('so'), w('they'), w('all')]   # TWO HUNDRED FIFTY / TIMES HIROSHIMA / HIT A FIELD / SO HARD / THEY NEVER GOT IT / ALL OUT
