"""60 HOURS UNDERWATER (Harrison Okene): ONE plan for the picture (edit.py) and the sound (mix.py).
 CUTS  shot, start, options: i in-point, j=(k, n) at frame k the film jumps n frames ahead under a flash (a hand that shuts), z zoom from..to about c, cap caption height, tr how the shot comes in, k name for at() when a shot is used twice
 SFX   everything that is heard, tied to what happens inside a shot or to a spoken word: w('hit.')"""
import json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/..'; FPS = 30; NF = 2388; END = NF / FPS
WORDS = json.load(open(D + '/vo/words.json')); WORDS = [dict(w, src=w['src'][0]) for w in WORDS]
def w(t, n=0, dt=0., end=False): return [q['end' if end else 'start'] for q in WORDS if q['text'] == t][n] + dt
C_ = [
 # hook: the grab at once (viewers of the ranger film left at 0:01), then how it came to it: the diver in the dark corridor, a hand, the grab, a living face
 ('s45', 0.00, dict(cap=.66, z=(1.50, 1.64), c=(.985, .48), k='cold')), ('s01', 0.70, dict(cap=.66, i=.42, z=(1.45, 1.70), c=(.70, .43), tr='whip')), ('s02', 1.40, dict(cap=.66, i=.40, z=(1.38, 1.48), c=(.50, .56), tr='zoom', lv=(.90, 170, .55))), ('s03', 2.28, dict(cap=.66, z=(1.08, 1.16), c=(.55, .85), tr='zoom')),
 ('s04', 2.98, dict(cap=.66, z=(1.20, 1.32), c=(.55, .85))), ('s04b', 3.95, dict(cap=.66, z=(1.14, 1.22), c=(.62, .60), tr='whip')), ('s05', 4.52, dict(cap=.75, tr='zoom')), ('s06', 5.95, dict(cap=.66, tr='diss')),
 # who he is, where it is
 ('s07', 7.36, dict(cap=.70, tr='whip')), ('s08', 8.50, dict(cap=.66, tr='zoom')), ('s09', 9.80, dict(cap=.66)), ('s10a', 11.15, dict(cap=.70, tr='zoom')), ('s10b', 12.45, dict(cap=.70)),
 # the boat rolls over
 ('s11', 13.75, dict(cap=.68, tr='whip')), ('s12', 15.10, dict(cap=.70, tr='zoom')), ('s13', 15.85, dict(cap=.68, tr='flash')), ('s14a', 16.65, dict(cap=.70, tr='whip')), ('s14b', 17.40, dict(cap=.70)),
 # the flood
 ('s15', 18.25, dict(cap=.70, tr='zoom')), ('s16', 19.50, dict(cap=.70)), ('s17', 20.65, dict(cap=.70, tr='whip')), ('s18', 21.75, dict(cap=.70, tr='zoom')), ('s19', 22.93, dict(cap=.68, i=.13)), ('s20', 23.75, dict(cap=.75, tr='flash')),
 # the bottom of the sea, twelve lights
 ('s22', 25.10, dict(cap=.70, tr='whip')), ('s23', 26.35, dict(cap=.70)), ('s24a', 27.65, dict(cap=.70, tr='zoom')), ('s24b', 29.00, dict(cap=.70)), ('s24c', 29.90, dict(cap=.70, z=(1.0, 1.10), c=(.5, .45))),
 # the dark, two lights, one Coke
 ('s25a', 30.80, dict(cap=.70, tr='diss')), ('s25b', 31.75, dict(cap=.70)), ('s26a', 32.62, dict(cap=.70, z=(1.20, 1.25), c=(.5, 1.))), ('s26b', 33.25, dict(cap=.70, tr='flash')), ('s27', 34.05, dict(cap=.70, tr='zoom')),
 ('s28', 35.00, dict(cap=.662)), ('s29a', 35.80, dict(cap=.662, tr='zoom')), ('s29b', 36.68, dict(cap=.662)),
 ('s30', 37.70, dict(cap=.70, tr='whip')), ('s31a', 39.00, dict(cap=.70)), ('s31b', 39.80, dict(cap=.70)), ('s32', 40.60, dict(cap=.70, tr='zoom')), ('s33', 41.40, dict(cap=.76, z=(1.04, 1.10), c=(.5, 1.))), ('s34', 42.25, dict(cap=.70, tr='zoom')),
 # the air: the physicist, the cube, the clock
 ('s35a', 42.97, dict(cap=.70, tr='whip')), ('s35b', 43.85, dict(cap=.70)), ('s36a', 44.60, dict(cap=.70, tr='zoom')), ('s36b', 46.00, dict(cap=.70)),
 ('s37a', 47.50, dict(cap=.70, tr='snap')), ('s37b', 47.92, dict(cap=.70, tr='snap')), ('s37c', 48.34, dict(cap=.70, tr='snap')), ('s37d', 48.75, dict(cap=.70, tr='snap')),
 # hour sixty
 ('s38', 49.15, dict(cap=.76, tr='diss')), ('s39', 50.20, dict(cap=.70)), ('s40', 51.05, dict(cap=.68, tr='whip')), ('s41', 52.25, dict(cap=.68)), ('s42', 53.25, dict(cap=.70, tr='zoom', i=.08)), ('s43', 54.05, dict(cap=.70)),
 ('s44', 55.10, dict(cap=.72, tr='zoom')), ('s45', 56.00, dict(cap=.70, z=(1.30, 1.42), c=(.84, .38))), ('s45b', 56.72, dict(cap=.72, tr='zoom')), ('s46', 57.40, dict(cap=.74, tr='whip')), ('s47', 58.60, dict(cap=.74, tr='zoom')),
 # why he cannot come up
 ('s48', 59.55, dict(cap=.70, tr='whip')), ('s49', 60.90, dict(cap=.72, tr='zoom')), ('s50', 62.35, dict(cap=.70, tr='whip')), ('s51a', 63.80, dict(cap=.70, tr='zoom')), ('s51b', 64.68, dict(cap=.70)),
 # the promise
 ('s52', 65.50, dict(cap=.70, tr='diss')), ('s53', 66.75, dict(cap=.70)), ('s54', 68.25, dict(cap=.70, tr='diss')),
 # what he did
 ('s55', 69.75, dict(cap=.70, tr='whip')), ('s56', 71.20, dict(cap=.70, tr='zoom')), ('s57', 72.30, dict(cap=.70, tr='whip')), ('s58a', 73.70, dict(cap=.70, tr='zoom')), ('s58b', 74.52, dict(cap=.70, i=.20)), ('s04', 75.05, dict(cap=.70, z=(1.24, 1.36), c=(.55, .70), i=.13, k='again')),
 ('s59a', 75.85, dict(cap=.622, tr='whip')), ('s59b', 76.90, dict(cap=.622)), ('s60', 78.10, dict(cap=.622, z=(1.0, 1.07), c=(.55, .50), tr='zoom'))]
CUTS = [dict(n=n, a=a, **o) for n, a, o in C_]
for q, r in zip(CUTS, CUTS[1:] + [dict(a=END)]): q['b'] = r['a']; q['fa'], q['fb'] = round(q['a'] * FPS), round(q['b'] * FPS)
ST = {q.get('k', q['n']): q for q in CUTS}
def at(n, dt=0.): return ST[n]['a'] + dt - ST[n].get('i', 0.)
# moments that picture and sound share
COLD = 5 / 30; GRAB = ST['s04']['a'] + .26; AGAIN = ST['again']['a'] + .13; IMPACT = at('s22', .46); DEAD = at('s30', 1.0); CLASP = ST['s45']['a'] + 5 / 30; LIT = [at('s24a', .10 + .0564 * i) for i in range(12)]; OUT = [at('s24b', (j + .5) / 11) for j in range(10)] + [at('s24c', .16)]
# the clock at the top: video time -> hour. it only ever runs forward: sixty in the hook, then through the story, sixty more in the chamber (green). a jump back in time gets a label in its place (LABEL), never numbers that run backwards; YEAR: the clock shows the year instead
HOURS = [(4.47, 60), (7.40, 60), (7.41, 0), (25.60, 0), (30.80, 1), (35.00, 6), (37.70, 14), (39.00, 20), (42.25, 34), (44.60, 38), (46.00, 40), (47.40, 42), (49.10, 60), (63.25, 60), (65.20, 120), (65.50, 120), (65.51, 60), (END + 1, 60)]
LABEL = [(ST['s07']['a'], 8.94, '60 HOURS', 'EARLIER'), (ST['s35a']['a'], ST['s36a']['a'], 'LATER', '', 1), (ST['s52']['a'], ST['s54']['a'], 'BACK IN', 'THE WRECK')]   # 1: forward, the office of the physicist is outside his sixty hours
YEAR = [(ST['s54']['a'], 2013), (ST['s55']['a'] + .02, 2014), (ST['s55']['a'] + .16, 2015), (ST['again']['a'], 0), (ST['s59a']['a'], 2015), (ST['s60']['a'], 0)]   # on the beach, then two years later; the grab once more; back to the diver he is now
def hour(t):
    for (a, p), (b, q) in zip(HOURS, HOURS[1:]):
        if a <= t < b: return p + (q - p) * (t - a) / (b - a)
    return 60.
# ------------------------------------------------------------------------------------------------ sound effects: time, name, dB against the voice, length, options
def SFX():
    E = []
    def e(t, k, rel, dur=None, **o): E.append(dict(t=t, k=k, rel=rel, dur=dur, **o))
    def hit(t, v=0., sub=0.): e(t, 'boom', v, 1.7, hit=1); e(t, 'sub', v - 2 + sub, .9)
    def out(t, v=-8.): e(t, 'bubbles1', v, 1.6, off=.62)            # the diver breathes out
    def inh(t, v=-11., d=1.): e(t, 'inhale', v, d, off=.10)          # ... and in
    # ---- hook: louder than everything after it
    e(0, 'swish2', -4, .3, hit=1); e(COLD, 'boom', 2., .30, hit=1); e(COLD, 'sub', 0., .28); e(COLD, 'slap', 1, .3, hit=1); e(COLD + .05, 'bubbles2', -11, .8, off=.75)
    q = ST['s01']['a']; e(q - .06, 'whoosh', -4, .5); inh(q + .02, -8, .6); out(q + .52, -6); q = ST['s02']['a']; e(q - .08, 'whoosh', -5, .6); e(q + .08, 'groan', -7, 1.1, off=.55)
    e(at('s03') - .06, 'whoosh', -9, .5); e(at('s03', .05), 'heart', -2, .5); e(at('s03', .50), 'heart', 0, .5); e(GRAB - .72, 'riser', -5, .72)
    hit(GRAB, 5., 2.); e(GRAB, 'swish2', -1, .5, hit=1); e(GRAB + .02, 'slap', 0, .5, hit=1); out(at('s04b', -.10), 0); e(at('s04b') - .05, 'whoosh', -4, .45)
    e(at('s05', .10), 'splash2', -6, 1.2, hit=1); e(at('s05', .30), 'gasp', -13, .5, off=.40); e(at('s06') - .10, 'whoosh', -8, .6); e(at('s06', .05), 'ping', -9, 1.4); hit(at('s06'), -6.)
    # ---- the clock runs back; who he is
    e(at('s07', .02), 'tape', -9, .95); hit(at('s07', .02), -3.); e(at('s07', .10), 'steam', -17, 1.0); e(w('Okene.'), 'stamp', -7)
    e(at('s08') - .08, 'whoosh', -8, .6); e(at('s08', .15), 'swell', -7, 1.3, off=.50); e(at('s09') - .05, 'whoosh', -12, .5); e(at('s09', .06), 'stamp', -7); e(at('s09', .55), 'swell', -13, 1.2, off=.55)
    e(at('s10a') - .08, 'whoosh', -9, .5); e(at('s10a', .15), 'drop', -12, .5); e(at('s10a', .86), 'groan', -8, 1.4, off=.55); e(at('s10b', .10), 'thud', -5, .4); e(at('s10b', .12), 'glass', -13, .7); e(at('s10b', .55), 'thud', -7, .4); e(at('s10b', .55), 'slosh', -14, .7); e(at('s10b', .66), 'groan', -8, .9, off=1.5); [e(at(n, q), 'spark', -12, .12) for n, q in (('s10a', .92), ('s10b', .10), ('s10b', .64), ('s14a', .17), ('s14a', .40), ('s14b', .30), ('s14b', .62))]   # the lamps fail: seen and heard
    # ---- the boat rolls over: everything breaks loose
    e(at('s11') - .08, 'whoosh', -5, .6); e(at('s11', .02), 'rush', -11, 1.3, fi=.2); e(w('hit.') - .42, 'riser', -8, .42); hit(w('hit.'), 2.); e(w('hit.') - .02, 'swell', 1, 1.4, off=.52, hit=1); e(w('hit.') + .02, 'burst', -4, 1.1, hit=1)
    e(at('s12') - .05, 'roll', -1, 1.9, off=1.75); e(at('s12', .14), 'thud', -1, .4, hit=1); e(at('s12', .16), 'glass', -5, .9, hit=1); e(at('s12', .30), 'thud', -3, .4); e(at('s12', .52), 'slam', -6, .7, off=2.3)
    hit(at('s13', .10), 3.); e(at('s13'), 'burst', 0, 1.3, hit=1); e(at('s13'), 'rush', -6, 1.0); e(at('s13', .30), 'swell1', -2, 1.0, off=.50, hit=1); e(at('s14a') - .06, 'whoosh', -5, .5); hit(at('s14a', .05), 0.); e(at('s14a', .06), 'slam', -4, .9, off=2.3, hit=1); e(at('s14a', .17), 'glass', -8, .8); e(at('s14a', .40), 'groan', -7, 1.5, off=.55); e(w('floor.'), 'boom', -6, 1.)
    # ---- water
    hit(at('s15', .02), -2.); e(at('s15'), 'burst', 2, .8, hit=1); e(at('s15', .02), 'jet', -3, 1.30, fi=.03, hit=1); e(at('s15', .45), 'thud', -8, .4); e(at('s15', .95), 'thud', -8, .4)
    e(at('s16', .06), 'gate', -3, .8, off=.45, hit=1); e(at('s16', .22), 'burst', 1, .8, hit=1); hit(at('s16', .24), 0.); e(at('s16', .24), 'flood', -2, 2.35, off=.42, fi=.05); e(at('s16', .30), 'rush', -5, 3.1, fi=.1); e(at('s16', .78), 'slam', -4, .8, off=2.3, hit=1)
    e(at('s17') - .06, 'whoosh', -4, .5); e(at('s17', .02), 'slosh', -4, .7); e(at('s17', .60), 'scrape', -9, .5); e(at('s18') - .06, 'whoosh', -4, .5, pan=-.4); [e(at('s18', q), 'thud', -3, .4, pan=p) for q, p in ((.22, -.5), (.60, .5), (.98, -.4))]; e(at('s18', .60), 'hitm', -9, .5); e(at('s18', .3), 'flood', -3, .85, off=1.2, fi=.05)
    e(at('s19') - .05, 'burst', -2, .5, hit=1); e(at('s19'), 'bubbles2', -2, .95, off=.72, hit=1); e(at('s19', .1), 'swish2', -5, .5); e(at('s19', .25), 'strokes', -6, .8, off=.4); e(at('s20', .14), 'splash2', 0, 1.1, hit=1); e(at('s20', .36), 'gasp', -3, .6, off=.38, hit=1); e(at('s20', .45), 'slap', -8, .5); e(at('s20', .42), 'tickup', -12, .42); e(at('s20', .84), 'ding', -13, .5)
    # ---- the bottom of the sea
    e(at('s22') - .08, 'whoosh', -6, .6); e(at('s22', .0), 'groan', -5, .5, off=.55); hit(IMPACT, 5., 2.); e(IMPACT - .01, 'fall', 4, 3.2, off=.20, hit=1); e(IMPACT + .9, 'groan', -7, 2.2, off=.55)
    e(at('s23') - .05, 'whoosh', -11, .6); e(at('s23', .08), 'tickup', -9, .64); e(at('s23', .72), 'ding', -11, .8); e(at('s23', .74), 'ping', -9, 1.6)
    for i, t in enumerate(LIT): e(t, 'note', -13 + .15 * i, .5, pitch=i)
    for i, t in enumerate(OUT): e(t, 'off', -4 if i < 10 else 0, .3, pan=(-.5, .5)[i % 2] if i < 10 else 0.); e(t, 'thud', -14 if i < 10 else -5, .3)
    hit(OUT[-1], -4.); e(OUT[-1] + .28, 'heart', -4, .5)
    # ---- the dark
    e(at('s25a', .02), 'slosh', -12, .8); e(at('s25a', .30), 'slap', -14, .4); e(at('s25a', .55), 'heart', -7, .5); e(at('s25b', .15), 'slap', -13, .4); e(at('s25b', .35), 'heart', -6, .5); e(at('s25b', .20), 'drop', -7, .8)
    e(at('s26a', .05), 'rustle', -9, .5); e(at('s26b', -.02), 'click', -1, .2, hit=1); e(at('s26b', .16), 'click', -1, .2, hit=1); e(at('s26b', -.02), 'shimmer', -12, 1.0)
    e(at('s27') - .05, 'whoosh', -12, .5); e(w('Coke.') - .02, 'clink', -5, .7, hit=1); e(w('Coke.') - .02, 'shimmer', -11, 1.2); e(w('Coke.'), 'boom', -9, 1.)
    e(at('s28'), 'boom', -9, 1.2); e(at('s28', .1), 'slosh', -15, .6); e(at('s29a') - .02, 'pop', -4, .4, hit=1); e(at('s29a', .30), 'gulp', -7, .4); e(w('save') - .04, 'pop', -4, .4, hit=1); e(at('s29b', .35), 'twist', -12, .5)
    for q in (.40, .46, .72, .78): e(at('s30', q), 'spark', -11, .10)
    e(at('s30', .35), 'rattle', -12, .6); e(DEAD, 'off', 1, .3, hit=1); e(DEAD + .01, 'sub', -2, .9); e(DEAD + .05, 'boom', -7, 1.2)
    e(at('s31a', .05), 'slosh', -9, .7); e(at('s31a', .35), 'drop', -7, .8); e(at('s31b') - .02, 'rise', -11, .85); e(at('s31b', .3), 'slosh', -11, .7); e(at('s32') - .06, 'whoosh', -10, .5); e(at('s32', .64), 'flop', 0, .7, off=.06, hit=1); e(at('s32', .64), 'thud', -4, .4); e(at('s33', .05), 'slosh', -10, .8); e(at('s33', .35), 'drop', -9, .8)
    e(at('s34') - .04, 'whoosh', -13, .5); e(at('s34', .06), 'exhale', -9, .62); e(at('s34', .02), 'heart', -8, .5)
    # ---- the physicist, the cube, the clock
    e(at('s35a') - .08, 'whoosh', -8, .5); e(at('s35a', .06), 'stamp', -9); [e(at('s35a', q), 'marker', -13, .16) for q in (.22, .48, .70)]; [e(at('s35b', q), 'marker', -10, .20) for q in (.05, .24, .45)]; e(at('s35b', .62), 'marker', -9, .12)
    e(at('s36a') - .06, 'whoosh', -9, .5); e(at('s36a', .08), 'draw', -9, .75); e(at('s36a', .74), 'ding', -11, .8); e(at('s36a', .78), 'boom', -9, 1.); e(at('s36b', .05), 'exhale', -10, .7); [e(at('s36b', q), 'heart', v, .5) for q, v in ((.10, -9), (.68, -7), (1.18, -5))]
    e(at('s37a'), 'ticks', -5, 1.62); e(at('s37a', -.02), 'riser', -8, 1.62); [e(at(n), 'tock', -2, .25, hit=1) for n in ('s37a', 's37b', 's37c', 's37d')]
    # ---- hour sixty: one light
    hit(at('s38'), -2.); e(at('s38', .02), 'ding', -9, .9); e(at('s38', .42), 'shimmer', -8, 1.6); e(w('light.') - .05, 'shimmer', -10, 1.2); e(at('s39', .1), 'bubbles1', -11, 1.2, off=.5, fi=.3)
    e(at('s40') - .08, 'whoosh', -7, .6, pan=-.5); inh(at('s40', .05), -8, .7); e(at('s40', .62), 'bubbles1', -5, .9, off=.7); e(at('s41') - .05, 'swish2', -4, .5); e(at('s41', .05), 'strokes', -2, .95, off=.40, hit=1); e(at('s41', .3), 'bubbles2', -7, .8, off=.8); e(at('s42', .06), 'splash2', -3, .9, hit=1); e(at('s42', .30), 'gasp', -8, .5, off=.40)
    e(at('s43', .1), 'shimmer', -9, 1.4); e(at('s43', .25), 'bubbles1', -10, 1.1, off=.55, fi=.2); [e(at('s43', q), 'heart', v, .5) for q, v in ((.15, -7), (.62, -5))]; e(at('s44', .05), 'heart', -3, .5); e(at('s44', .28), 'splash2', 0, .8, hit=1); e(at('s44', .28), 'slap', -4, .4); e(at('s44', .45), 'heart', -2, .5); e(CLASP - .80, 'riser', -4, .80)
    hit(CLASP, 6., 2.); e(CLASP, 'slap', 1, .5, hit=1); e(CLASP, 'swish2', 0, .5, hit=1); e(CLASP + .05, 'bubbles2', -4, 1.2, off=.75); e(at('s45b', -.02), 'splash2', -3, .9, hit=1); e(at('s45b', .10), 'gasp', -9, .5, off=.40); e(at('s45b', .15), 'drop', -10, .6)
    e(at('s46') - .08, 'whoosh', -7, .5); e(at('s46', -.05), 'squelch', -7, .16); e(at('s46', .25), 'cheer', -11, 1.5, off=.10, fi=.1); e(at('s47') - .03, 'squelch', -6, .16); e(w('alive!', 0, .05, True), 'squelch', -8, .14); e(at('s47', .1), 'drop', -11, .6)
    # ---- why he cannot come up
    e(at('s48') - .08, 'whoosh', -8, .5); e(at('s48', .05), 'slosh', -10, .8); inh(at('s48', .35), -13, .8); e(at('s49') - .06, 'whoosh', -10, .5); e(at('s49', .10), 'fizzpop', 2, .5, hit=1); e(at('s49', .14), 'fizz', -4, 1.30, off=.28, fi=.03, hit=1); e(at('s49', .20), 'steam', -9, 1.2); e(w('kill'), 'boom', -4, 1.3, hit=1)
    e(at('s50') - .08, 'whoosh', -7, .5); e(at('s50', .1), 'groan', -10, 1.6, off=.55); e(at('s50', .2), 'bubbles2', -8, 1.2, off=.7); e(w('sixty', 1, .02), 'stamp', -6); e(at('s51a') - .05, 'whoosh', -10, .5); e(at('s51a', .05), 'clack', -4, .8, off=.28, hit=1); e(at('s51a', .12), 'steam', -12, 1.5); e(63.36, 'ticks', -9, 1.62); e(65.18, 'ding', -12, .5)
    # ---- the promise
    e(65.47, 'tape', -14, .50); e(at('s52', .0), 'shimmer', -11, 1.8); e(at('s52', .3), 'drop', -9, .9); e(w('Save') - .03, 'boom', -9, 1.4); e(at('s53', .5), 'drop', -10, .9); e(at('s54'), 'surf', -9, 1.75, fi=.25)
    # ---- what he did
    e(at('s55') - .08, 'whoosh', -7, .6); e(at('s55', .02), 'tock', -6, .2); e(at('s55', .16), 'stamp', -7); e(at('s55', .93), 'clack', 1, .8, off=.72, hit=1); e(at('s55', .93), 'thud', -5, .4); e(w('diver.') - .02, 'boom', -5, 1.2); e(at('s56') - .06, 'whoosh', -8, .5); e(at('s56', .18), 'splash', 2, .9, hit=1); hit(at('s56', .20), -3.); e(at('s56', .42), 'bubbles2', -1, .9, off=.72, hit=1)
    e(at('s57') - .08, 'whoosh', -8, .5); e(at('s57', .08), 'paper', -6, .7); e(w('diploma?') - .02, 'ding', -10, .8); e(at('s58a') - .06, 'whoosh', -9, .5); e(ST['s58b']['a'], 'slap', -4, .4, hit=1); e(ST['s58b']['a'], 'thud', -7, .3)
    hit(AGAIN, 1.); e(AGAIN, 'swish2', -4, .5); e(AGAIN + .05, 'bubbles2', -5, .7, off=.75); e(at('s59a') - .08, 'whoosh', -7, .6); out(at('s59a', .25), -8)
    # ---- the last question
    e(w('break') - .02, 'pop', -4, .4, hit=1); e(w('God?'), 'boom', -7, 1.); inh(at('s59b', .3), -12, .8); e(at('s60') - .05, 'whoosh', -9, .5); e(w('beat') - .02, 'pop', -4, .4, hit=1); hit(w('fear?', 0, .02), 1.); e(at('s60', .55), 'bubbles1', -7, .9, off=.62); e(END - .50, 'riser', -8, .50)
    return E
# steady layers: name, from, to, dB, start inside the file
BEDS = [('amb', 0, 4.55, -13, 0), ('drips', 4.5, 6.0, -14, 1.), ('amb', 5.9, 7.45, -13, 3.), ('storm', 8.45, 11.2, -13, 2.), ('waves', 8.45, 11.2, -13, 2.), ('cabin', 11.1, 13.85, -15, 1.), ('storm', 13.7, 16.75, -10, 5.), ('rushlow', 16.6, 18.35, -11, .3), ('storm', 18.2, 22.9, -15, 1.), ('rushlow', 22.8, 23.95, -4, 1.),
        ('drips', 23.9, 25.2, -12, 1.5), ('amb', 25.0, 30.85, -11, 1.), ('drips', 30.7, 35.1, -10, .4), ('hum', 30.7, 42.3, -17, 0), ('drips', 35.0, 43.0, -12, 0), ('room', 42.95, 44.65, -17, 1.), ('drips', 44.55, 49.3, -14, .4), ('hum', 44.55, 51.0, -17, 0), ('drips', 49.2, 51.1, -11, 1.4),
        ('amb', 51.0, 53.35, -9, 2.), ('drips', 53.2, 56.05, -12, 1.4), ('amb', 55.95, 57.45, -11, 3.), ('control', 57.35, 58.65, -17, 1.), ('radio', 57.35, 59.6, -21, 1.), ('drips', 58.6, 60.95, -14, 1.), ('amb', 62.3, 63.85, -10, 1.), ('room', 63.75, 65.55, -15, 1.), ('drips', 65.45, 68.3, -12, 1.4), ('hum', 65.45, 68.3, -19, 0),
        ('gulls', 68.2, 71.45, -12, .5), ('amb', 71.35, 72.35, -8, 1.), ('gulls', 72.25, 75.25, -12, 2.), ('amb', 75.15, END, -11, 0)]
# music (music4, written for this story, 95.7 BPM, one bar 2.508 s): video time from..to, song time, treatment. its full chorus starts with the grab
MUSIC = [(0., 3.28, 2.32, 'fit3.135'), (3.28, 13.32, 7.33, ''), (13.32, 20.84, 22.38, ''), (20.84, 71.0, 24.89, ''), (71.0, END, 60.0, '')]
MUFFLE = [(22.88, 23.92), (30.6, 30.9), (75.20, 75.88)]   # his head is under water: the music too
if __name__ == '__main__':
    import subprocess
    for q in CUTS:
        p = f"{D}/out/seq/{q['n']}/meta.json"; T = json.load(open(p))['T'] if os.path.exists(p) else None; m = f"{D}/out/shots/{q['n']}.mp4"; F = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', m], capture_output=True, text=True).stdout or 0) if os.path.exists(m) else 0; need = q['fb'] - q['fa'] + round(q.get('i', 0) * FPS)
        print(q['n'], f"{q['a']:.2f}-{q['b']:.2f} {q['b'] - q['a']:.2f}", 'T', T, 'film', F, 'need', need, '' if T is None or round(T * 30) >= need or F >= need else '  <-- TOO SHORT', '' if q['b'] - q['a'] <= 1.5 else ' > 1.5 s')
    print('grab', round(GRAB, 2), 'impact', round(IMPACT, 2), 'dead', round(DEAD, 2), 'clasp', round(CLASP, 2), 'end', round(END, 2), len(CUTS), 'cuts')
