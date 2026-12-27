"""HIT 7 TIMES (Roy Sullivan), second version: ONE plan for the picture (edit.py) and the sound (mix.py).
 CUTS  shot, start, options: i in-point, z zoom from..to about c, cap caption height, tr how the shot comes in, k name for at() when a shot is used twice
 SFX   everything that is heard, tied to what happens inside a shot or to a spoken word: w('boom.')"""
import json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/..'; FPS = 30; NF = 2354; END = NF / FPS
WORDS = json.load(open(D + '/vo/words.json')); WORDS = [dict(w, src=w['src'][0]) for w in WORDS]
def w(t, n=0, dt=0., end=False): return [q['end' if end else 'start'] for q in WORDS if q['text'] == t][n] + dt
C_ = [
 # hook: lightning, the smoking man, the bear, the branch comes down ... cut
 ('a01', 0.00, dict(cap=.665, z=(1.00, 1.05), c=(.5, .45))), ('a02', 0.80, dict(cap=.665, z=(1.16, 1.02), c=(.52, .45), tr='zoom')),
 ('b01', 1.90, dict(cap=.66, tr='zoom')), ('b02', 2.90, dict(cap=.66, z=(1.0, 1.08), c=(.68, .30), tr='zoom')), ('b18', 4.10, dict(cap=.70, i=.32, k='hook18', tr='whip')),
 # who he is
 ('c01', 4.58, dict(z=(1.10, 1.0), c=(.5, .4), tr='flash')), ('c02', 5.43, dict(cap=.70)), ('c03', 6.24, dict(cap=.74)),
 # 1: 1942, the tower
 ('d01', 7.50, dict(tr='zoom', cap=.66)), ('d02', 8.62, dict(cap=.64)), ('d03', 9.84, dict(cap=.66)), ('d05', 10.95, dict(cap=.66)), ('d06', 11.84, dict(cap=.68)),
 ('d07', 12.68, dict(cap=.66, tr='flash')), ('d08', 13.46, dict(cap=.68)), ('d09', 14.20, dict(cap=.70)), ('d13', 15.22, dict(cap=.70)), ('d11', 16.36, dict(cap=.70, tr='zoom')), ('d12', 17.72, dict(cap=.70)),
 ('c04', 19.12, dict(cap=.70, tr='zoom')), ('c05', 20.34, dict(cap=.70, tr='diss')),
 # 2: 1969, the truck: his eyebrows
 ('e01', 21.38, dict(cap=.66, tr='whip')), ('e02', 22.42, dict(cap=.66)), ('e03', 23.40, dict(cap=.66)), ('e04', 24.27, dict(cap=.74)), ('e05', 25.19, dict(cap=.66, z=(1.0, 1.10), c=(.6, .45), tr='flash')), ('e06', 26.08, dict(cap=.70, tr='zoom')), ('e21', 27.08, dict(cap=.74, z=(1.0, 1.06), c=(.5, .42), tr='zoom')), ('e08', 28.32, dict(cap=.64)), ('e09', 29.40, dict(cap=.68)),
 # 3: 1970, the yard
 ('f01', 30.50, dict(cap=.70, tr='whip')), ('f03', 31.50, dict(cap=.70)),
 # 4: 1972, the station: his hair
 ('g01', 32.72, dict(cap=.70, tr='whip')), ('g02', 33.88, dict(cap=.70)), ('g03', 34.78, dict(cap=.70)), ('g04', 35.74, dict(cap=.70, tr='zoom')), ('g05', 37.02, dict(cap=.70)),
 # the can of water, the question, the chief
 ('h01', 37.76, dict(cap=.70, tr='whip')), ('h02', 38.44, dict(cap=.50)), ('h03', 39.18, dict(cap=.60)), ('h04', 39.80, dict(cap=.64, z=(1.0, 1.06), c=(.5, .4), tr='zoom')), ('h05', 40.74, dict(cap=.66)),
 ('h07', 41.62, dict(cap=.66, tr='whip')), ('h08', 42.42, dict(cap=.66)), ('h09', 43.34, dict(cap=.68, tr='zoom')), ('h10', 44.24, dict(cap=.68)),
 # 5: 1973, the cloud that followed him
 ('e10', 45.14, dict(cap=.68, tr='whip')), ('e11', 46.32, dict(cap=.70, z=(1.12, 1.16), c=(.98, .50))), ('e12', 47.30, dict(cap=.72)), ('e13', 48.22, dict(cap=.68, tr='zoom')), ('e14', 49.00, dict(cap=.66, tr='whip')), ('e15', 50.10, dict(cap=.68)), ('e16', 50.97, dict(cap=.62)),
 ('e17', 51.50, dict(cap=.70, z=(1.12, 1.0), c=(.6, .42), tr='flash')), ('e18', 52.05, dict(cap=.70)), ('e19', 52.76, dict(cap=.70)), ('e20', 53.74, dict(cap=.66, tr='zoom')),
 # 6: 1976, the trail
 ('h11', 54.38, dict(cap=.70, tr='whip')), ('h12', 55.38, dict(cap=.68, tr='zoom')), ('h13', 56.30, dict(cap=.70)), ('h15', 56.94, dict(cap=.70, tr='flash')),
 # 7: 1977, the pond
 ('b03', 57.76, dict(cap=.66, tr='whip')), ('b04', 58.94, dict(cap=.68)), ('b05', 60.02, dict(cap=.70)), ('b06', 61.06, dict(cap=.70, tr='zoom')), ('b07', 61.96, dict(cap=.74, tr='zoom')),
 # the bear: it comes out of the reeds, he hears nothing, it stands up behind him ... it roars, he hits, the trout goes home
 ('b21', 62.60, dict(cap=.68, tr='whip')), ('b16', 63.72, dict(cap=.68)), ('b15', 64.62, dict(cap=.74)), ('b17', 66.06, dict(cap=.74, tr='flash')), ('b10', 67.08, dict(cap=.70, tr='zoom')), ('b11', 68.06, dict(cap=.70, tr='whip')), ('b18', 69.28, dict(cap=.70)),
 ('b22', 69.98, dict(cap=.72, z=(1.06, 1.0), c=(.62, .45))), ('b19', 70.90, dict(cap=.66, tr='zoom')), ('b13', 71.58, dict(cap=.72, tr='whip')), ('b20', 72.36, dict(cap=.72, tr='zoom')),
 # the record, the last question
 ('i01', 73.28, dict(cap=.62, tr='whip')), ('i03', 74.30, dict(cap=.76, tr='zoom')), ('c06', 75.00, dict(cap=.655, tr='whip')), ('c08', 76.02, dict(cap=.655, tr='zoom')), ('c07', 77.04, dict(cap=.655, tr='zoom'))]
CUTS = [dict(n=n, a=a, **o) for n, a, o in C_]
for q, r in zip(CUTS, CUTS[1:] + [dict(a=END)]): q['b'] = r['a']; q['fa'], q['fb'] = round(q['a'] * FPS), round(q['b'] * FPS)
ST = {q.get('k', q['n']): q for q in CUTS}
def at(n, dt=0.): return ST[n]['a'] + dt - ST[n].get('i', 0.)
# the seven strikes: when they are heard / seen
HITS = [at('d13', .36), at('e05', .16), at('f03', .15), at('g03', .02), at('e17', 0), at('h15', .04), at('b05', .30)]
BLOW = at('b22', .10)   # the branch meets the nose
Y_ = [w('Nineteen', i) for i in range(7)]   # the seven years are spoken here
RUN = (19.52, 20.64)    # 1942 runs to 1969
# ------------------------------------------------------------------------------------------------ sound effects: time, name, dB against the voice, length, options
def SFX():
    E = []
    def e(t, k, rel, dur=None, **o): E.append(dict(t=t, k=k, rel=rel, dur=dur, **o))
    def strike(t, k='bolt2', v=0., arc=.8): e(t, k, v + 1, 2.2, hit=1); e(t, 'boom', v - 1, 1.8, hit=1); e(t + .05, 'arc', v - 10, arc, off=.26) if arc else None
    # hook: louder than everything after it
    strike(0, 'bolt2', 4., .9); e(0, 'sub', 0, .9); strike(at('a02'), 'bolt1', 1., 1.0); e(at('b01') - .06, 'whoosh', -8, .6); e(at('b01'), 'steam', -17, .9)
    e(at('b02', .20), 'bear1', -2, 1.15, off=.36, hit=1); e(at('b02') - .10, 'whoosh', -9, .5); e(at('b02', .22), 'boom', -8, 1.0); e(4.12, 'whoosh', -4, .42, hit=1)
    # who he is
    e(4.56, 'whack1', 2, .6, off=.33, hit=1); e(at('c01'), 'boom', 1, 1.8, hit=1); e(w('Roy') + .01, 'stamp', -4); e(w('Sullivan.') + .02, 'slam', -9, .8, off=2.3); e(at('c02') - .08, 'whoosh', -12, .5); e(at('c03') - .06, 'whoosh', -10, .5); e(at('c03', .04), 'slam', -11, 1.0, off=2.3)
    # 1: the tower
    e(at('d01') - .10, 'whoosh', -8, .6); e(Y_[0], 'stamp', -6); e(at('d01', .30), 'thunder', -9, 1.5); e(at('d01', .80), 'thunder', -11, 1.3); e(at('d02', .75), 'thunder', -11, 1.4); e(at('d03', .20), 'thunder', -10, 1.3); e(at('d03', .72), 'thunder', -11, 1.2)
    e(at('d05', .02), 'zap', -15, 1.8, fi=.5); e(at('d05', .35), 'thunder', -12, 1.2); e(at('d06', .10), 'arc', -12, .8, off=.26); e(at('d07') - .84, 'riser', -9, .84)
    for i, (n, dt) in enumerate((('d07', .05), ('d07', .34), ('d07', .53), ('d07', .74), ('d08', .02), ('d08', .24), ('d08', .56))): e(at(n, dt), ('bolt3', 'bolt1', 'bolt2')[i % 3], -3 if i not in (4, 5) else -1, .55 if i < 6 else 1.1, hit=1); e(at(n, dt), 'boom', -8, .5)
    e(at('d08', .02), 'hit', -7, .8); e(at('d08', .24), 'hit', -7, .8)
    e(at('d09') - .12, 'door', -7, .8, off=.40); e(at('d09', .02), 'run', -6, 1.0, off=.8); e(at('d09', .12), 'thunder', -11, 1.2); e(at('d09', .70), 'thunder', -11, 1.2); e(at('d13', -.02), 'run', -8, .36, off=1.2); e(at('d13', .36) - .5, 'riser', -11, .5)
    strike(at('d13', .36), 'bolt2', 1., .5); e(at('d13', .97), 'thud', -5, .4); e(at('d11'), 'fire', -7, 1.35, off=.42); e(at('d11', .05), 'steam', -12, 1.3); e(at('d11', .02), 'arc', -13, 1.1, off=.26); e(w('hole'), 'pop', -4, .5, hit=1); e(w('hole'), 'boom', -8, .8); e(at('d12', .2), 'steam', -11, 1.1)
    # 27 quiet years
    e(at('c04') - .05, 'whoosh', -11, .6); e(at('c04', .1), 'forest', -15, 2.0); e(RUN[0] + .02, 'ticks', -9, 1.15); e(RUN[1] + .08, 'ding', -12, .6)
    # 2: the truck
    e(at('e01') - .10, 'whoosh', -6, .6); e(at('e01'), 'boom', -4, 1.4, hit=1); e(Y_[1], 'stamp', -6); e(at('e01'), 'truck', -9, 2.0, off=1.9, pan=-.3); e(at('e02', .0), 'truck', -9, 1.6, off=2.2, pan=.3); e(at('e03'), 'truck', -14, .95, off=.4)
    strike(at('e04', .30), 'bolt3', 0., .4); e(at('e04', .32), 'trees', -8, .9, off=.3); strike(at('e05', .16), 'bolt2', 1., .7); e(at('e05'), 'zap', -13, .8)
    e(at('e06', .10), 'boom', -4, 1.2, hit=1); e(at('e06', .08), 'whack2', -6, .5, off=.24); e(at('e06', .1), 'arc', -15, .7, off=.26); e(at('e21', .02), 'fire', -5, .62, off=.45); e(at('e21', .02), 'crackle', -9, .7); e(at('e21', .46), 'steam', -9, .8, hit=1)
    e(at('e08') - .08, 'whoosh', -9, .5); e(at('e08'), 'gravel', -6, 1.1, off=.2); e(at('e08'), 'truck', -14, 1.1, off=.3); e(at('e09', .02), 'slam', -8, 1.0, off=2.3); e(at('e09', .1), 'gravel', -4, 1.0, off=.28); e(at('e09', .60), 'boom', -4, 1.4, hit=1)
    # 3: the yard
    e(at('f01') - .10, 'whoosh', -8, .6); e(Y_[2], 'stamp', -6); e(at('f03', .12), 'transf', -2, 1.4, off=.36, hit=1); strike(at('f03', .15), 'bolt1', 1., .45); e(at('f03', .90), 'thud', -6, .4)
    # 4: inside the station
    e(at('g01') - .10, 'whoosh', -8, .6); e(Y_[3], 'stamp', -6); e(at('g01', .1), 'steps', -13, .9); e(at('g03', .02) - .55, 'riser', -10, .55); strike(at('g03', .02), 'bolt2', 0., .8); e(at('g03', .05), 'glass', -10, .9)
    e(at('g04', .0), 'fire', -2, 1.45, off=.45, hit=1); e(at('g04', .1), 'crackle', -9, 1.5); e(at('g04'), 'boom', -7, 1.0); e(w('fire.', 0, .06), 'boom', -6, 1.0); e(at('g05', .02), 'steam', -9, .9)
    # the can of water, the question, the chief
    e(at('h01') - .10, 'whoosh', -8, .6); e(at('h01', .05), 'steps', -12, .8); e(at('h02') - .05, 'whoosh', -12, .4); e(at('h02', .02), 'slosh', -9, .8); e(w('Everywhere.'), 'slosh', -3, .42, off=.22); e(at('h03', .02), 'hit', -10, .7)
    e(at('h04') - .08, 'whoosh', -8, .5); e(at('h04'), 'boom', -8, 1.2); e(at('h05') - .06, 'whoosh', -11, .5); e(at('h05', .05), 'run', -10, .85, off=.8)
    e(at('h07') - .10, 'whoosh', -9, .5); e(at('h07', .05), 'steps', -13, .8); e(at('h08', .28), 'thunder', -4, 2.0, hit=1); e(at('h09') - .05, 'whoosh', -10, .5); e(at('h09'), 'boom', -9, 1.0); e(at('h10', .05), 'run', -10, .85, off=.8, pan=-.4)
    # 5: the cloud that followed him
    e(at('e10') - .10, 'whoosh', -7, .6); e(Y_[4], 'stamp', -6); e(at('e10', .1), 'thunder', -11, 1.6); e(at('e10'), 'truck', -15, 1.2, off=1.9); e(at('e11'), 'truck', -9, 1.0, off=2.2); e(at('e11', .3), 'thunder', -11, 1.2); e(w('cloud', 0, .1), 'boom', -7, 1.4, hit=1); e(at('e12'), 'truck', -14, .9, off=.8); e(at('e13') - .06, 'whoosh', -10, .5); e(at('e13', .1), 'thunder', -12, .9)
    e(at('e14') - .10, 'whoosh', -6, .6, pan=-.5); e(at('e14'), 'truck', -4, 1.15, off=2.0, hit=1, pan=.3); e(at('e14', .55), 'whoosh', -7, .6, pan=.5); e(at('e15'), 'birds', -12, 1.0); e(at('e15', .1), 'truck', -17, .7, off=.2); e(at('e16') - .03, 'door', -4, .7, off=.45, hit=1); e(at('e16', .33), 'stepdown', -5, .5, hit=1); e(at('e17') - .55, 'riser', -5, .55)
    strike(at('e17'), 'bolt2', 3., .8); e(at('e17'), 'sub', -2, .9); e(at('e18', .02), 'fire', -5, .75, off=.45); e(at('e18', .1), 'crackle', -10, 1.5); e(at('e18', .1), 'scrape', -13, .7); e(at('e19', .02), 'pour', -3, 1.5, off=.12, hit=1); e(at('e19', .15), 'steam', -9, 1.4); e(at('e20') - .05, 'whoosh', -9, .4); e(at('e20', .10), 'boom', -7, 1.0); e(at('e20', .02), 'splash2', -7, 1.0)
    # 6: the trail
    e(at('h11') - .10, 'whoosh', -8, .6); e(Y_[5], 'stamp', -6); e(at('h11', .1), 'steps', -13, .8); e(at('h12'), 'thunder', -5, 1.6, hit=1); e(at('h12'), 'boom', -7, 1.1); e(at('h13'), 'run', -3, .78, off=.8); e(at('h15', .04) - .5, 'riser', -8, .5); strike(at('h15', .04), 'bolt1', 2., .6); e(at('h15', .58), 'thud', -8, .4); e(at('h15', .52), 'steam', -13, .5)
    # 7: the pond
    e(at('b03') - .08, 'whoosh', -8, .6); e(Y_[6], 'stamp', -6); e(at('b04', .16), 'fish', -5, 1.0, off=.04); e(at('b04', .90), 'fish', -6, .8, off=.04); e(at('b05', .30) - .6, 'riser', -8, .6); strike(at('b05', .30), 'bolt2', 3., .8); e(at('b05', .30), 'sub', -3, .8); e(at('b06'), 'bolt3', -1, .9, hit=1); e(at('b06'), 'boom', -4, 1.0); e(at('b06', .05), 'arc', -9, .8, off=.26); e(at('b07'), 'steam', -7, .9, hit=1)
    # the bear: heartbeat, a twig, a paw, breath behind him ...
    for i, t in enumerate((62.72, 63.50, 64.18, 64.76, 65.24, 65.64)): e(t, 'heart', -3 + .8 * i, .5)
    e(at('b21') - .08, 'whoosh', -13, .5); e(at('b21', .05), 'steps', -13, .9); e(at('b21', .55), 'rustle', -10, .8); e(at('b16', .02), 'rustle', -7, .5, pan=-.4); e(at('b16', .36), 'thud', -5, .4, pan=-.3); e(at('b16', .36), 'twig', -2, .3, hit=1, pan=-.3); e(at('b16', .10), 'bear2', -12, .8, off=.6, pan=-.5); e(at('b15', .45), 'bear2', -11, 1.0, off=.6); e(at('b15', .30), 'riser', -10, 1.12)
    # ... it roars, he hits, the trout goes home
    e(at('b17'), 'boom', -1, 1.5, hit=1); e(at('b17'), 'sub', -3, .9); e(at('b17', .08), 'bear1', -9, .60, off=.10); e(w('bear.', 1, -.02, True), 'bear1', 1, .62, off=.36, hit=1); e(at('b17', .66), 'whoosh', -4, .40, hit=1); e(at('b10') - .05, 'whoosh', -9, .4); e(at('b10', .02), 'bear2', -9, .9, off=1.0); e(at('b10', .3), 'fish', -8, .6, off=.04)
    e(at('b11') - .08, 'whoosh', -9, .5); e(at('b11', .15), 'trees', -8, .9, off=.3); e(at('b18', .02), 'rustle', -9, .5); e(BLOW - .34, 'whoosh', -1, .36, hit=1); e(BLOW, 'whack1', 5, .8, off=.33, hit=1); e(BLOW, 'whack2', -1, .5, off=.24, hit=1); e(BLOW, 'boom', 2, 1.6, hit=1); e(BLOW, 'sub', 0, .9); e(BLOW + .10, 'bear1', -4, .62, off=.45, hit=1); e(BLOW + .04, 'trees', -7, .8, off=.35)
    e(at('b19') - .06, 'whoosh', -9, .4); e(at('b19', .26), 'splash2', -2, .7, hit=1); e(at('b19', .30), 'bucket', -4, .7, hit=1); e(at('b19', .30), 'fish', -5, .5, off=.04)
    e(at('b13') - .05, 'bearrun', -4, .95, off=.25); e(at('b13', .05), 'bear2', -7, .8, off=1.0); e(at('b13', .5), 'whoosh', -8, .5, pan=.5); e(w('number', 0, -.09), 'ticks', -11, .40); e(w('twenty-two,', 0, .05), 'ding', -8, .7, hit=1); e(w('twenty-two,', 0, .05), 'boom', -8, 1.0)
    # the record, the last question
    e(at('i01') - .08, 'whoosh', -9, .5); e(at('i01', .3), 'shutter', -8, .5); e(at('i03'), 'stamp', -6); e(at('i03'), 'boom', -7, 1.0)
    e(at('c06') - .08, 'whoosh', -10, .5); e(w('luckiest', 0, .02), 'ding', -8, .8, hit=1); e(w('luckiest', 0, .02), 'boom', -7, 1.); e(at('c08') - .05, 'whoosh', -10, .4); e(at('c08', .85), 'thunder', -7, 1.4); e(at('c07') - .05, 'whoosh', -9, .4); e(w('unluckiest?', 0, .02), 'boom', -2, 1.4, hit=1); e(w('unluckiest?', 0, .02), 'thunder', -4, 1.05, hit=1); e(END - .42, 'riser', -9, .42)
    return E
# steady layers: name, from, to, dB
BEDS = [('stormbed', 0, 1.9, -14, 2.6), ('birds', 1.9, 7.5, -22, 0), ('stormbed', 7.4, 16.4, -15, 2.6), ('stormbed', 16.3, 19.2, -20, 2.6), ('stormbed', 21.3, 30.6, -18, 2.6), ('stormbed', 30.5, 32.8, -17, 2.6), ('room', 32.7, 37.8, -22, 0), ('birds', 37.7, 41.7, -20, 0), ('forest', 41.6, 45.2, -20, 0),
        ('stormbed', 45.1, 50.1, -20, 2.6), ('birds', 50.0, 51.4, -18, 0), ('stormbed', 51.5, 54.4, -20, 2.6), ('forest', 54.4, 57.8, -17, 0), ('pond', 57.7, 62.7, -18, 0), ('pond', 62.6, 66.1, -13, 0), ('forest', 66.0, 73.3, -20, 0), ('room', 73.2, 75.1, -20, 0), ('birds', 75.0, 77.1, -21, 0), ('stormbed', 77.0, END, -15, 2.6)]
# music (music2, 126 BPM): video time from..to, song time, treatment. the bear gets a hole: far away while it creeps up, back with the blow
MUSIC = [(0., 4.58, 22.86, 'fit4.762'), (4.58, 19.12, .955, ''), (19.12, 21.38, 16.395, 'far'), (21.38, 51.50, 22.86, ''), (51.50, 62.60, 56.19, ''), (62.60, 66.06, 22.86 - BLOW + 62.60, 'far'), (66.06, BLOW, 22.86 - BLOW + 66.06, ''), (BLOW, END, 22.86, '')]
if __name__ == '__main__':
    import subprocess
    for q in CUTS:
        p = f"{D}/out/seq/{q['n']}/meta.json"; T = json.load(open(p))['T'] if os.path.exists(p) else None; m = f"{D}/out/shots/{q['n']}.mp4"; F = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', m], capture_output=True, text=True).stdout or 0) if os.path.exists(m) else 0; need = q['fb'] - q['fa'] + round(q.get('i', 0) * FPS)
        print(q['n'], f"{q['a']:.2f}-{q['b']:.2f} {q['b'] - q['a']:.2f}", 'T', T, 'film', F, 'need', need, '' if T is None or round(T * 30) >= need or F >= need else '  <-- TOO SHORT', '' if q['b'] - q['a'] <= 1.5 else ' > 1.5 s')
    print('strikes', [round(h, 2) for h in HITS], 'blow', round(BLOW, 2), 'end', round(END, 2))
