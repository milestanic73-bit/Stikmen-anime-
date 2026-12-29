"""HE CAME FOR BODIES: one plan for the picture (tools/edit.py) and the sound (tools/mix.py). shot, start, options as in okene_60h/tools/plan.py; w('word', n, dt) = a spoken word, at('shot', dt) = a moment inside a shot"""
NF = 851
shots([
 # hook: the diver comes down a dark corridor, passes an arm, the beam finds a hand, the hand grabs him
 ('o/s01', 0., dict(i=.40, z=(1.22, 1.34), c=(.56, .50))), ('o/s40', .80, dict(tr='zoom', i=.12)), ('o/s02', 1.95, dict(tr='zoom', i=.42, z=(1.0, 1.10), c=(.45, .42))), ('o/s45', 2.633, dict(tr='zoom', z=(1.02, 1.10), c=(.70, .42), cap=.70)), ('o/s04b', 3.533, dict(tr='whip', cap=.72, z=(1.06, 1.14), c=(.62, .55))),
 # where: a hundred feet down, twelve lights, one after the other goes out, a face
 ('o/s23', 4.15, dict(tr='diss', cap=.70)), ('o/s06', 5.52, dict(tr='zoom', cap=.68)), ('o/s24a', 6.98, dict(tr='whip', cap=.70)), ('o/s24b', 8.44, dict(cap=.70)), ('o/s24c', 9.42, dict(cap=.70, z=(1., 1.10), c=(.5, .45))), ('o/s05', 10.38, dict(tr='diss', cap=.75)),
 # found
 ('o/s46', 11.70, dict(tr='whip', cap=.74)), ('o/s47', 13.00, dict(tr='zoom', cap=.74, g=.70)),
 # who he is
 ('o/s07', 13.94, dict(tr='whip', cap=.72)), ('o/s38', 14.92, dict(tr='zoom', cap=.72, i=.30)), ('o/s50', 15.78, dict(tr='whip', cap=.70, i=.16)),
 ('o/s20', 16.80, dict(tr='zoom', cap=.75)), ('o/s34', 18.04, dict(tr='zoom', cap=.70)), ('o/s25b', 18.90, dict(cap=.76, z=(1.0, 1.07), c=(.5, .45))),
 # the promise
 ('o/s52', 19.90, dict(tr='diss', cap=.76, z=(1.42, 1.54), c=(.47, .18))), ('o/s53', 21.22, dict(cap=.70)), ('o/s54', 22.72, dict(tr='diss', cap=.70)),
 # what he did, and who was there
 ('o/s55', 24.22, dict(tr='whip', cap=.70, i=.10)), ('o/s56', 25.52, dict(tr='zoom', cap=.70)), ('o/s57', 26.58, dict(tr='whip', cap=.70)), ('o/s45b', 27.28, dict(tr='snap', cap=.70, i=.13)), ('o/s58a', 27.62, dict(tr='zoom', cap=.70, i=.1))])
WHT, YEL = (255, 255, 255), (255, 212, 0)
TITLE, TITLE_Y, TITLE_END = [([('HE CAME', WHT)], 225, 0), ([('FOR BODIES', YEL)], 205, 232)], 330, 1.93
SKIP = [(0., 2.008)]   # the title says the first sentence
HOOK = 4.10; GRAB = at('o/s45', 5 / 30); BREAK = [w('God')]; LIT = [at('o/s24a', .10 + .0564 * i) for i in range(12)]; OUT = [at('o/s24b', (j + .5) / 11) for j in range(10)] + [at('o/s24c', .16)]; CLACK = at('o/s55', .93)
TOP = [(4.30, 6.92, 'card', ('MAY 2013', '20 MILES OFF NIGERIA'), dict(y=330)), (14.04, 16.72, 'card', ("SHIP'S COOK, 29", 'HARRISON OKENE'), dict(y=330)), (24.55, 26.54, 'big', [('2015', YEL)], dict(s=170)), (27.66, END, 'big', [('THE SAME', WHT), ('DIVER', YEL)], dict(s=130))]
def draw(im, t, B):
    a, b = at('o/s20', .46), 18.00   # the measure beside the line that the shot draws
    if a <= t < b: x, y = B.PIN('s20', ('m0', 'm1'), t - at('o/s20')); B.putrow(im, B.row([('4', YEL), ('FT', WHT)], B.ANTON, 150, 11), min(max(x + 150, 190), 800), y, B.slam(t - a, .8), min(1., (b - t) / .08))
    if LIT[0] <= t < OUT[0] + .16: n = sum(t >= q for q in LIT); q = max(q for q in LIT if q <= t); B.putrow(im, B.row([(str(n), YEL)], B.ANTON, 210, 14), 505, 330, B.slam(t - LIT[0], .14), min(1., (OUT[0] + .16 - t) / .16), [1 + .10 * B.math.exp(-(t - q) / .07)])
IMP = [(0., 1.0), (1.95, .3), (GRAB, 1.45), (4.15, .3), (5.52, .3)] + [(t, .14) for t in OUT[:-1]] + [(OUT[-1], .6), (at('o/s05', .10), .4), (11.70, .5), (13.0, .4), (13.94, .3), (at('o/s20', .14), .6), (w('Save'), .4), (24.55, .35), (CLACK, .4), (at('o/s56', .20), 1.0), (26.60, .3), (27.28, .5), (27.62, .6)]
def SFX():
    E = []
    def e(t, k, rel, dur=None, **o): E.append(dict(t=t, k=k, rel=rel, dur=dur, **o))
    def hit(t, v=0., sub=0.): e(t, 'boom', v, 1.7, hit=1); e(t, 'sub', v - 2 + sub, .9)
    A = lambda n, dt=0.: at('o/' + n, dt)
    hit(0, 5.); e(0, 'burst', -6, .9); e(.10, 'inhale', -7, .95, off=.10); e(.72, 'whoosh', -6, .6, pan=-.4); e(.95, 'bubbles1', -4, .9, off=.62); e(1.90, 'whoosh', -6, .5); e(1.98, 'groan', -8, .9, off=.55); e(2.02, 'heart', -1, .5); e(2.38, 'heart', 1, .5); e(GRAB - .60, 'riser', -5, .60)
    hit(GRAB, 5., 2.); e(GRAB, 'swish2', -1, .5, hit=1); e(GRAB + .02, 'slap', 0, .5, hit=1); e(GRAB + .04, 'splash2', -5, .8); e(A('s04b') - .05, 'whoosh', -5, .45); e(3.55, 'bubbles1', -1, .9, off=.62)
    e(4.10, 'whoosh', -9, .5); e(A('s23', .05), 'ping', -9, 1.3); e(A('s23', .10), 'tickup', -8, .64); hit(A('s23', .72), -6.); e(A('s06') - .08, 'whoosh', -10, .5); e(A('s06', .1), 'groan', -8, 1.3, off=.55); e(4.32, 'stamp', -8)
    e(A('s24a') - .08, 'whoosh', -8, .5); [e(t, 'note', -12 + .15 * i, .5, pitch=i) for i, t in enumerate(LIT)]
    for i, t in enumerate(OUT): e(t, 'off', -4 if i < 10 else 0, .3, pan=(-.5, .5)[i % 2] if i < 10 else 0.); e(t, 'thud', -14 if i < 10 else -5, .3)
    e(A('s05') - .05, 'whoosh', -12, .5); e(A('s05', .10), 'splash2', -6, 1.1, hit=1); e(A('s05', .28), 'gasp', -9, .5, off=.40); e(R0 - .62, 'riser', -8, .55)
    hit(11.70, 0.); e(A('s46') - .08, 'whoosh', -6, .5); e(A('s46', -.05), 'squelch', -7, .16); e(A('s46', .20), 'cheer', -9, 1.3, off=.10, fi=.1); e(A('s47') - .03, 'squelch', -6, .16); e(A('s47', .1), 'drop', -11, .6); e(R1 + .02, 'squelch', -8, .14)
    e(A('s07') - .08, 'whoosh', -8, .5); e(A('s07', .05), 'steam', -15, .9); e(14.06, 'stamp', -7); e(14.86, 'whoosh', -10, .5); e(15.06, 'drop', -8, .9); e(15.70, 'whoosh', -8, .5); e(A('s50', .3), 'bubbles2', -7, .9, off=.7); e(A('s50', .35), 'groan', -10, .9, off=.55)
    e(A('s20') - .05, 'whoosh', -9, .5); e(A('s20', .14), 'splash2', -2, 1.1, hit=1); e(A('s20', .36), 'gasp', -6, .6, off=.38); e(A('s34') - .04, 'whoosh', -13, .5); e(A('s34', .06), 'exhale', -8, .62); e(A('s25b', -.02), 'off', -3, .3, hit=1); e(A('s25b', .06), 'heart', -4, .5); e(A('s25b', .55), 'heart', -6, .5)
    e(A('s52'), 'shimmer', -11, 1.8); e(A('s52', .3), 'drop', -9, .9); e(w('Save') - .03, 'boom', -8, 1.4); e(A('s53', .5), 'drop', -10, .9); e(A('s54'), 'surf', -13, 1.6, fi=.25)
    e(A('s55') - .08, 'whoosh', -13, .6); e(24.55, 'stamp', -5); e(CLACK, 'clack', 1, .8, off=.72, hit=1); e(CLACK, 'thud', -5, .4); e(A('s56') - .06, 'whoosh', -8, .5); e(A('s56', .18), 'splash', 2, .9, hit=1); hit(A('s56', .20), -2.); e(A('s56', .42), 'bubbles2', -1, .8, off=.72, hit=1)
    e(A('s57') - .08, 'whoosh', -8, .5); e(A('s57', .08), 'paper', -5, .7); e(A('s57', .30), 'ding', -11, .8); e(27.28, 'slap', -2, .4, hit=1); e(27.28, 'boom', -5, 1.0); e(27.54, 'whoosh', -8, .45); hit(27.64, -1.); e(27.66, 'ding', -9, .8); e(END - .40, 'riser', -8, .40)
    return E
R0, R1 = min(q['start'] for q in WORDS if q['src'] == 'R'), max(q['end'] for q in WORDS if q['src'] == 'R')
BEDS = [('amb', 0, 4.2, -12, 0), ('amb', 4.1, 10.5, -13, 3.), ('drips', 10.35, 11.75, -12, 1.4), ('control', 11.68, 13.02, -16, 1.), ('radio', 11.68, 13.95, -20, 1.), ('drips', 12.95, 14.0, -13, 1.), ('cabin', 13.9, 14.98, -16, 1.), ('drips', 14.9, 15.98, -12, 1.4), ('amb', 15.88, 16.88, -10, 1.), ('drips', 16.8, 22.8, -11, 0), ('hum', 18.8, 22.8, -18, 0), ('gulls', 22.65, 25.6, -15, .5), ('amb', 25.48, 26.62, -8, 1.), ('gulls', 26.55, END, -12, 2.)]
# m1: a quiet piano that turns into brass at 9.29 s. the hook takes its loud part, the wreck the quiet one, and the brass comes in with "There's a survivor!"
SONG = 'm1.mp3'; MUSIC = [(0., 4.15, 16.49, 'fit4.804'), (4.15, END, 9.29 - (11.70 - 4.15), '')]; DROP = [(GRAB, .50), (11.70, .40)]; LIFT = {}
