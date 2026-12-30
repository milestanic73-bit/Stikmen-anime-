"""HE PARKED A PLANE AT A BAR (New York, 1956 and 1958): one plan for the picture (tools/edit.py) and the sound (tools/mix.py). ('p/a1', second, options): p = new3/plane/out/shots; w('word', n, dt) = a spoken word, at('p/a1', dt) = a moment inside a shot"""
NF = 955
shots([
 # hook: the plane rolls up at the bar like a car
 ('p/a1', 0., dict(z=(1.03, 1.10), c=(.5, .52))), ('p/a2', 1.22, dict(tr='zoom', z=(1.12, 1.24), c=(.48, .62))), ('p/a3', 2.15, dict(tr='zoom', cap=.74)), ('p/a4', 3.46, dict(tr='snap', cap=.76)), ('p/a5', 4.86, dict(tr='whip', cap=.76)),
 # the bet
 ('p/b2', 6.00, dict(tr='zoom', cap=.74)), ('p/b1', 7.12, dict(tr='zoom', cap=.74)), ('p/b3', 8.20, dict(tr='zoom', cap=.76)), ('p/b4', 9.14, dict(tr='whip', cap=.74)), ('p/b5', 10.54, dict(tr='zoom', cap=.74)),
 # borrowed
 ('p/c1', 11.98, dict(tr='flash', cap=.76)), ('p/c2', 13.27, dict(tr='zoom', cap=.76)),
 # dark, silent, down
 ('p/d1', 14.30, dict(tr='flash', cap=.72)), ('p/d2', 15.48, dict(tr='zoom', cap=.74)), ('p/d3', 16.50, dict(tr='zoom', cap=.74)), ('p/d4', 17.55, dict(tr='whip', cap=.76)), ('p/d5', 18.50, dict(tr='snap', cap=.72)), ('p/d6', 19.42, dict(tr='zoom', cap=.74)),
 # the price
 ('p/e1', 20.45, dict(tr='whip', cap=.76)), ('p/e2', 21.25, dict(tr='zoom', cap=.76)),
 # two years later
 ('p/f1', 22.45, dict(tr='flash', cap=.74)), ('p/f2', 23.84, dict(tr='zoom', cap=.76)), ('p/g1', 25.33, dict(tr='flash', cap=.74)), ('p/g2', 26.38, dict(tr='snap', cap=.76)), ('p/h1', 27.10, dict(tr='zoom', cap=.76)), ('p/h2', 28.18, dict(tr='zoom', cap=.76)),
 # the choice
 ('p/i1', 29.42, dict(tr='flash', cap=.76)), ('p/i2', 30.50, dict(tr='zoom', cap=.76))])
WHT, YEL = (255, 255, 255), (255, 212, 0)
TITLE, TITLE_Y, TITLE_END = [([('NO RUNWAY?', WHT)], 138, 0), ([('NO PROBLEM', YEL)], 158, 158)], 330, 2.10
SKIP = [(0., 2.12)]; HOOK = 3.48; BREAK = [w('at'), w("didn't")]   # SOME GUY / AT A BAR / DIDN'T BELIEVE HIM
SHAKE_, CASH, CASH2, CLICK, PASS, TOUCH, STAMP, OVER, GAVEL, DOOR = at('p/b3', .22), at('p/b5', .34), at('p/b5', .86), at('p/d2', .47), at('p/d4', .36), at('p/d5', .36), w('hundred'), at('p/g1', .92), at('p/h1', .30), at('p/h2', .17)
TOP = [(3.46, 5.94, 'card', ('SEPTEMBER 30, 1956', 'WASHINGTON HEIGHTS'), dict(y=385)), (9.24, 11.92, 'card', ('TETERBORO, N.J.', 'TO 191ST STREET'), dict(y=385)), (22.55, 23.76, 'card', ('OCTOBER 4, 1958', 'WASHINGTON HEIGHTS'), dict(y=385)), (25.42, 27.04, 'card', ('AMSTERDAM AVENUE', 'AT 187TH STREET'), dict(y=385)), (27.18, 29.36, 'card', ("HE'D BEEN DRINKING.", 'BOTH TIMES.'), dict(y=385)),
       (29.50, 30.46, 'big', [('SHAKE', WHT), ('HIS HAND', YEL)], dict(s=140, y=385)), (30.56, END + .5, 'big', [('TAKE', WHT), ('HIS KEYS', YEL)], dict(s=140, y=385))]
IMP = [(0., 1.0), (1.22, .3), (2.15, .3), (3.46, .4), (4.86, .3), (SHAKE_, .4), (CASH, .5), (CASH2, .4), (PASS, .7), (TOUCH, 1.5), (STAMP, .6), (25.33, .5), (OVER, 1.0), (GAVEL, 1.0), (DOOR, 1.3), (29.50, .4), (30.56, .5)]
FILES = dict(park='park1', park2='park2', pass1='pass1', pass2='pass2', touch='touch2', bar='bar', gavel='gavel1', cell='cell1', laugh='laugh2', static='radio1', rclick='radio2', city='city', pencil='pencil2', pencil1='pencil1', cash='cash1', cash2='cash2', rattle='rattle2', start='start2', jingle='keys2', cockpit='cockpit', field='field')
STARTS = dict(park=.55, park2=.85, touch=.06, laugh=.38, cash=.52, cash2=.42, rclick=.08, pencil=.40, start=.10)
def SFX():
    E = []
    def e(t, k, rel, dur=None, **o): E.append(dict(t=t, k=k, rel=rel, dur=dur, **o))
    def hit(t, v=0., sub=0.): e(t, 'boom', v, 1.7, hit=1); e(t, 'sub', v - 2 + sub, .9)
    hit(0, 4., 1.); e(0, 'park', 3, 1.9, hit=1); e(0, 'pass1', -4, .9, off=.75); e(1.12, 'whoosh', -8, .5); e(1.30, 'clack', -7, .3); e(1.31, 'thud', -7, .3); e(2.05, 'whoosh', -8, .5); e(2.62, 'ding', -15, .5); e(3.36, 'whoosh', -6, .5); e(3.46, 'swish2', -7, .5); e(3.62, 'clack', -12, .3); e(4.76, 'whoosh', -7, .5); e(5.20, 'gasp', -7, .55, off=.40)
    e(5.90, 'whoosh', -8, .5); e(7.02, 'whoosh', -9, .5); e(8.10, 'whoosh', -9, .5); e(SHAKE_, 'slap', -4, .4); hit(SHAKE_, -9.); e(9.04, 'whoosh', -7, .5); e(9.20, 'pencil', 0, .75); e(10.44, 'whoosh', -9, .5); e(CASH - .08, 'cash', 1, .45, hit=1); e(CASH, 'thud', -6, .4); e(CASH2 - .08, 'cash2', 0, .5)
    e(11.88, 'whoosh', -7, .5); e(13.17, 'whoosh', -9, .5); e(at('p/c2', .10), 'clack', -9, .3); e(13.86, 'start', -4, .62, fi=.05); e(14.20, 'whoosh', -7, .5); e(14.30, 'pass1', -5, 1.3, off=.6, fi=.1); e(15.38, 'whoosh', -10, .5); e(15.48, 'static', -8, CLICK - 15.48, off=.18); e(CLICK - .02, 'rclick', 0, .30, hit=1); e(CLICK, 'pop', -8, .3)
    e(16.40, 'whoosh', -8, .5); e(16.46, 'pass2', 1, 1.2, off=.35, fi=.12); e(17.45, 'whoosh', -7, .5); e(PASS - .40, 'rattle', 2, 1.0); e(PASS - .20, 'swish2', -3, .5); e(PASS + .05, 'gasp', -9, .5, off=.40); e(TOUCH - .52, 'riser', -7, .50); e(TOUCH - .02, 'touch', 4, .35, hit=1); hit(TOUCH, 3., 1.); e(TOUCH + .16, 'touch', 1, .55, off=.98); e(TOUCH + .05, 'splash2', -9, .7)
    e(19.32, 'whoosh', -8, .5); e(19.44, 'park2', -4, 1.1, fi=.08); e(20.35, 'whoosh', -8, .5); e(20.50, 'pencil1', -7, .7, off=.35); e(21.15, 'whoosh', -9, .5); e(21.27, 'paper', -7, .4); e(STAMP, 'stamp', 0, .6, hit=1); hit(STAMP, -6.); e(22.32, 'whoosh', -12, .4); e(22.74, 'ding', -12, .7)
    e(22.66, 'laugh', -6, 1.28, fi=.10); [e(22.45 + q, 'thud', -5, .3) for q in (.483, .967)]; e(23.74, 'whoosh', -10, .5); e(24.62, 'sub', -2, .8); e(25.33 - .55, 'riser', -5, .55); hit(25.36, 2., 1.); e(25.33, 'pass2', 4, 1.25, off=.12, hit=1); e(OVER - .16, 'swish2', -1, .5, pan=.3); e(OVER - .02, 'whoosh', -2, .5); e(25.95, 'paper', -7, .5)
    e(26.30, 'whoosh', -8, .5); e(26.62, 'gasp', -5, .55, off=.40); e(27.00, 'whoosh', -9, .5); e(GAVEL, 'gavel', 4, .8, hit=1); hit(GAVEL, -2.); e(28.08, 'whoosh', -10, .5); e(DOOR, 'cell', 5, 1.2, hit=1); hit(DOOR, 0., 1.)
    e(29.32, 'whoosh', -7, .5); e(29.50, 'pop', -7, .3); e(30.40, 'whoosh', -8, .5); e(30.56, 'pop', -6, .3); e(30.98, 'jingle', -3, .75, off=.16); e(31.30, 'start', -5, END - 31.30, fi=.08); e(END - .42, 'riser', -7, .42)
    return E
BEDS = [('city', 0, 6.05, -12, 0), ('bar', 0, 4.9, -17, 0), ('bar', 5.95, 12.05, -12, .5), ('field', 11.95, 14.40, -9, 0), ('cockpit', 14.25, 16.55, -9, 0), ('city', 16.4, 22.5, -12, 2.), ('bar', 22.4, 25.40, -12, 3.), ('city', 25.2, 27.15, -12, 1.), ('room', 27.05, 29.45, -14, 0), ('city', 29.4, END, -12, 4.)]
# m1: 132.1 beats, bars of 1.817 s from 1.583 s; one bar is left out at 27.02 so that its last chord falls on "or lunatic"; after the click of the radio it plays as if behind a wall until he comes down
SONG = 'm1.mp3'; MUSIC = [(0., 27.02, 0., ''), (27.02, END, 28.837, '')]; MUFFLE = [(CLICK, 16.70)]; DROP = [(TOUCH, .24), (25.36, .24)]; LIFT = {}
