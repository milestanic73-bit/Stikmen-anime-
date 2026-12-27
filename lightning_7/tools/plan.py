"""HIT 7 TIMES (Roy Sullivan): ONE plan for the picture (edit.py) and the sound (mix.py).
 CUTS  shot, start, options: i in-point, z zoom from..to about c, cap caption height, tr how the shot comes in
 SFX   everything that is heard, tied to what happens inside a shot"""
import json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/..'; FPS = 30; NF = 2359; END = NF / FPS
C_ = [
 ('a01', 0.00, dict(cap=.665, z=(1.00, 1.05), c=(.5, .45))), ('a02', 0.80, dict(cap=.665, z=(1.16, 1.02), c=(.52, .45), tr='zoom')),
 ('b01', 1.90, dict(tr='zoom')), ('b02', 2.90, dict(cap=.66, z=(1.0, 1.10), c=(.68, .30), tr='zoom')),
 ('c01', 4.02, dict(z=(1.10, 1.0), c=(.5, .4), tr='flash')), ('c02', 4.78, dict(cap=.70)), ('c03', 5.52, dict(cap=.74)),
 ('d01', 6.65, dict(tr='zoom', cap=.66)), ('d02', 7.80, dict(cap=.64)), ('d03', 9.00, dict(cap=.66)), ('d04', 10.10, dict(cap=.68, z=(1.0, 1.08), c=(.35, .5))), ('d05', 10.83, dict(cap=.66)), ('d06', 11.70, dict(cap=.68)),
 ('d07', 12.67, dict(cap=.66, tr='flash')), ('d08', 13.60, dict(cap=.68)), ('d09', 14.60, dict(cap=.70)), ('d10', 15.65, dict(cap=.68)), ('d11', 16.57, dict(cap=.70, tr='zoom')), ('d12', 18.00, dict(cap=.70)),
 ('c04', 19.43, dict(cap=.70, tr='zoom')), ('c05', 20.60, dict(cap=.70, tr='diss')),
 ('e01', 21.55, dict(cap=.66, tr='whip')), ('e02', 22.60, dict(cap=.66)), ('e03', 23.60, dict(cap=.66)), ('e04', 24.55, dict(cap=.74)), ('e05', 25.50, dict(cap=.66, z=(1.0, 1.10), c=(.6, .45), tr='flash')), ('e06', 26.50, dict(cap=.66, tr='zoom')), ('e07', 27.65, dict(cap=.68, tr='zoom')), ('e08', 28.90, dict(cap=.64)), ('e09', 30.00, dict(cap=.68)),
 ('f01', 31.10, dict(cap=.70, tr='whip')), ('f02', 32.02, dict(cap=.70)),
 ('g01', 33.24, dict(cap=.70, tr='whip')), ('g02', 34.32, dict(cap=.70)), ('g03', 35.10, dict(cap=.70)), ('g04', 36.05, dict(cap=.70, tr='zoom')), ('g05', 37.30, dict(cap=.70)),
 ('h01', 38.30, dict(cap=.70, tr='whip')), ('h02', 39.30, dict(cap=.50)), ('h03', 40.36, dict(cap=.60)), ('h04', 41.00, dict(cap=.64, z=(1.0, 1.06), c=(.5, .4), tr='zoom')), ('h05', 42.00, dict(cap=.66)), ('h06', 43.00, dict(cap=.70, tr='zoom')),
 ('h07', 44.38, dict(cap=.66, tr='whip')), ('h08', 45.25, dict(cap=.66)), ('h09', 46.20, dict(cap=.66, tr='zoom')), ('h10', 47.10, dict(cap=.68)),
 ('e10', 48.00, dict(cap=.68, tr='whip')), ('e11', 49.20, dict(cap=.70, z=(1.12, 1.16), c=(.98, .50))), ('e12', 50.20, dict(cap=.72)), ('e13', 51.12, dict(cap=.68, tr='zoom')), ('e14', 52.02, dict(cap=.66, tr='whip')), ('e15', 53.20, dict(cap=.68)), ('e16', 54.05, dict(cap=.62)),
 ('e17', 54.60, dict(cap=.70, z=(1.12, 1.0), c=(.6, .42), tr='flash')), ('e18', 55.10, dict(cap=.70)), ('e19', 56.10, dict(cap=.70)), ('e20', 57.10, dict(cap=.66, tr='zoom')),
 ('h11', 58.00, dict(cap=.70, tr='whip')), ('h12', 59.00, dict(cap=.68, tr='zoom')), ('h13', 59.95, dict(cap=.70)), ('h14', 60.76, dict(cap=.70, tr='flash')),
 ('b03', 61.46, dict(cap=.66, tr='whip')), ('b04', 62.60, dict(cap=.68)), ('b05', 63.55, dict(cap=.70)), ('b06', 64.60, dict(cap=.70, tr='zoom')), ('b07', 65.22, dict(cap=.74, tr='zoom')),
 ('b08', 65.85, dict(cap=.68, tr='whip')), ('b09', 66.95, dict(cap=.68)), ('b10', 67.95, dict(cap=.70, tr='zoom')), ('b11', 68.76, dict(cap=.70, tr='whip')), ('b12', 69.80, dict(cap=.70, z=(1.10, 1.22), c=(.45, .40))), ('b13', 70.85, dict(cap=.72, tr='zoom')), ('b14', 71.75, dict(cap=.70)),
 ('i01', 72.55, dict(cap=.70, tr='whip')), ('i02', 73.55, dict(cap=.70)), ('i03', 74.36, dict(cap=.76, tr='zoom')),
 ('c06', 74.88, dict(cap=.70, tr='whip')), ('c07', 75.88, dict(cap=.70, tr='zoom')), ('c08', 77.30, dict(cap=.70))]
CUTS = [dict(n=n, a=a, **o) for n, a, o in C_]
for q, r in zip(CUTS, CUTS[1:] + [dict(a=END)]): q['b'] = r['a']; q['fa'], q['fb'] = round(q['a'] * FPS), round(q['b'] * FPS)
ST = {q['n']: q for q in CUTS}
def at(n, dt=0.): return ST[n]['a'] + dt - ST[n].get('i', 0.)
WORDS = json.load(open(D + '/vo/words.json')); WORDS = [dict(w, src=w['src'][0]) for w in WORDS]
# the seven strikes: when they are heard / seen
HITS = [at('d10', .36), at('e05', .16), at('f02', .15), at('g03', .02), at('e17', 0), at('h14', .04), at('b05', .30)]
# ------------------------------------------------------------------------------------------------ sound effects: time, name, dB against the voice, length, options
def SFX():
    E = []
    def e(t, k, rel, dur=None, **o): E.append(dict(t=t, k=k, rel=rel, dur=dur, **o))
    def strike(t, k='bolt2', v=0., arc=.8): e(t, k, v + 1, 2.2, hit=1); e(t, 'boom', v - 1, 1.8, hit=1); e(t + .05, 'arc', v - 10, arc, off=.26) if arc else None
    # hook: louder than everything after it
    strike(0, 'bolt2', 4., .9); e(0, 'sub', 0, .9); strike(at('a02'), 'bolt1', 1., 1.0); e(at('b01') - .06, 'whoosh', -8, .6); e(at('b01'), 'steam', -17, .9)
    e(at('b02', .20), 'bear1', 0, 1.35, off=.36, hit=1); e(at('b02') - .10, 'whoosh', -9, .5); e(at('b02', .22), 'boom', -7, 1.0)
    # who he is
    e(at('c01'), 'boom', 1, 1.8, hit=1); e(at('c01', .03), 'stamp', -3); e(at('c02') - .08, 'whoosh', -12, .5); e(at('c03') - .06, 'whoosh', -10, .5); e(at('c03', .04), 'slam', -9, 1.0, off=2.3)
    # 1: the tower
    e(at('d01') - .10, 'whoosh', -8, .6); e(6.66, 'stamp', -6); e(at('d01', .30), 'thunder', -9, 1.5); e(at('d01', .80), 'thunder', -11, 1.3); e(at('d02', .75), 'thunder', -11, 1.4); e(at('d03', .20), 'thunder', -10, 1.3); e(at('d03', .72), 'thunder', -11, 1.2)
    e(at('d04'), 'boom', -10, 1.0); e(at('d05', .02), 'zap', -15, 1.9, fi=.5); e(at('d05', .35), 'thunder', -12, 1.2); e(at('d06', .10), 'arc', -12, .9, off=.26); e(at('d07') - .92, 'riser', -9, .92)
    for i, (n, dt) in enumerate((('d07', .05), ('d07', .34), ('d07', .53), ('d07', .78), ('d08', .02), ('d08', .24), ('d08', .56), ('d08', .80))): e(at(n, dt), ('bolt3', 'bolt1', 'bolt2')[i % 3], -3 if i not in (4, 5) else -1, .55 if i < 7 else 1.1, hit=1); e(at(n, dt), 'boom', -8, .5)
    e(at('d08', .02), 'hit', -7, 1.0); e(at('d08', .24), 'hit', -7, 1.0)
    e(at('d09') - .12, 'door', -7, .8, off=.40); e(at('d09', .02), 'run', -6, 1.0, off=.8); e(at('d09', .12), 'thunder', -11, 1.2); e(at('d09', .70), 'thunder', -11, 1.2); e(at('d10', -.02), 'run', -8, .36, off=1.2); e(at('d10', .36) - .5, 'riser', -11, .5)
    strike(at('d10', .36), 'bolt2', 1., .6); e(at('d11'), 'fire', -7, 1.4, off=.42); e(at('d11', .05), 'steam', -12, 1.3); e(at('d11', .02), 'arc', -13, 1.2, off=.26); e(18.12, 'pop', -4, .5, hit=1); e(18.12, 'boom', -8, .8); e(at('d12', .2), 'steam', -11, 1.2)
    # 27 quiet years
    e(at('c04') - .05, 'whoosh', -11, .6); e(at('c04', .1), 'forest', -15, 2.0); e(19.93, 'ticks', -9, 1.15); e(21.12, 'ding', -12, .6)
    # 2: the truck
    e(at('e01') - .10, 'whoosh', -6, .6); e(at('e01'), 'boom', -4, 1.4, hit=1); e(21.56, 'stamp', -6); e(at('e01'), 'truck', -9, 2.0, off=1.9, pan=-.3); e(at('e02', .0), 'truck', -9, 1.6, off=2.2, pan=.3); e(at('e03'), 'truck', -14, .95, off=.4)
    strike(at('e04', .30), 'bolt3', 0., .4); e(at('e04', .32), 'trees', -8, 1.0, off=.3); strike(at('e05', .16), 'bolt2', 1., .7); e(at('e05'), 'zap', -13, .9)
    e(26.88, 'boom', -4, 1.2, hit=1); e(26.86, 'whack2', -6, .5, off=.24); e(at('e06', .1), 'arc', -15, .7, off=.26); e(at('e07', .03), 'fire', -2, 1.6, off=.45, hit=1); e(at('e07', .1), 'crackle', -9, 1.15)
    e(at('e08') - .08, 'whoosh', -9, .5); e(at('e08'), 'gravel', -6, 1.1, off=.2); e(at('e08'), 'truck', -14, 1.1, off=.3); e(at('e09', .02), 'slam', -8, 1.0, off=2.3); e(at('e09', .1), 'gravel', -4, 1.0, off=.28); e(30.66, 'boom', -4, 1.4, hit=1)
    # 3: the yard
    e(at('f01') - .10, 'whoosh', -8, .6); e(31.18, 'stamp', -6); e(at('f02', .12), 'transf', -2, 1.5, off=.36, hit=1); strike(at('f02', .15), 'bolt1', 1., .8)
    # 4: inside the station
    e(at('g01') - .10, 'whoosh', -8, .6); e(33.25, 'stamp', -6); e(at('g01', .1), 'steps', -13, .9); e(at('g03', .02) - .55, 'riser', -10, .55); strike(at('g03', .02), 'bolt2', 1., .8); e(at('g03', .05), 'glass', -9, .9)
    e(at('g04', .0), 'fire', -2, 1.5, off=.45, hit=1); e(at('g04', .1), 'crackle', -9, 2.1); e(at('g04'), 'boom', -7, 1.0); e(37.61, 'boom', -5, 1.2, hit=1); e(at('g05', .25), 'steam', -13, .8)
    # the can of water, the question, the chief
    e(at('h01') - .10, 'whoosh', -8, .6); e(at('h01', .05), 'steps', -12, 1.0); e(at('h02') - .05, 'whoosh', -12, .4); e(at('h02', .02), 'slosh', -10, 1.0); e(40.04, 'slosh', -3, .42, off=.22); e(at('h03', .02), 'hit', -10, .7); e(at('h03', .02), 'slosh', -14, .6)
    e(at('h04') - .08, 'whoosh', -8, .5); e(at('h04'), 'boom', -7, 1.2); e(at('h05') - .06, 'whoosh', -11, .5); e(at('h05', .05), 'run', -11, .95, off=.8); e(43.27, 'ding', -5, .8, hit=1); e(43.79, 'nope', -6, .5, hit=1)
    e(at('h07') - .10, 'whoosh', -9, .5); e(at('h07', .05), 'steps', -13, .8); e(at('h08', .28), 'thunder', -4, 2.0, hit=1); e(at('h09') - .05, 'whoosh', -10, .5); e(at('h09'), 'boom', -9, 1.0); e(at('h10', .05), 'run', -10, .85, off=.8, pan=-.4)
    # 5: the cloud that followed him
    e(at('e10') - .10, 'whoosh', -7, .6); e(48.04, 'stamp', -6); e(at('e10', .1), 'thunder', -11, 1.6); e(at('e10'), 'truck', -15, 1.2, off=1.9); e(at('e11'), 'truck', -9, 1.0, off=2.2); e(at('e11', .3), 'thunder', -11, 1.2); e(50.24, 'boom', -6, 1.4, hit=1); e(at('e12'), 'truck', -14, .9, off=.8); e(at('e13') - .06, 'whoosh', -10, .5); e(at('e13', .1), 'thunder', -12, 1.0)
    e(at('e14') - .10, 'whoosh', -6, .6, pan=-.5); e(at('e14'), 'truck', -4, 1.25, off=2.0, hit=1, pan=.3); e(at('e14', .55), 'whoosh', -7, .6, pan=.5); e(at('e15'), 'birds', -12, 1.0); e(at('e15', .1), 'truck', -17, .7, off=.2); e(at('e16') - .03, 'door', -4, .7, off=.45, hit=1); e(at('e16', .33), 'stepdown', -5, .5, hit=1); e(at('e17') - .55, 'riser', -5, .55)
    strike(at('e17'), 'bolt2', 3., .8); e(at('e17'), 'sub', -2, .9); e(at('e18', .02), 'fire', -5, .9, off=.45); e(at('e18', .1), 'crackle', -10, 1.8); e(at('e18', .1), 'scrape', -13, .9); e(at('e19', .02), 'pour', -3, 1.8, off=.12, hit=1); e(at('e19', .15), 'steam', -9, 1.7); e(at('e20') - .05, 'whoosh', -9, .4); e(57.08, 'boom', -6, 1.0); e(at('e20', .05), 'splash2', -7, 1.0)
    # 6: the trail
    e(at('h11') - .10, 'whoosh', -8, .6); e(58.03, 'stamp', -6); e(at('h11', .1), 'steps', -13, .8); e(at('h12'), 'thunder', -5, 1.6, hit=1); e(at('h12'), 'boom', -7, 1.1); e(at('h13'), 'run', -3, .95, off=.8); e(at('h14', .04) - .5, 'riser', -8, .5); strike(at('h14', .04), 'bolt1', 2., .6)
    # 7: the pond and the bear
    e(at('b03') - .08, 'whoosh', -8, .6); e(61.49, 'stamp', -6); e(at('b04', .16), 'fish', -5, 1.0, off=.04); e(at('b04', .90), 'fish', -6, .8, off=.04); e(at('b05', .30) - .6, 'riser', -8, .6); strike(at('b05', .30), 'bolt2', 3., .8); e(at('b05', .30), 'sub', -3, .8); e(at('b06'), 'bolt3', -1, .9, hit=1); e(at('b06'), 'boom', -4, 1.0); e(at('b06', .05), 'arc', -9, .8, off=.26)
    e(at('b07'), 'steam', -7, .9, hit=1); e(at('b08') - .08, 'whoosh', -10, .5); e(at('b08', .05), 'steps', -10, .8); e(at('b09', .02), 'bear2', -8, 1.0, off=.6); e(67.54, 'boom', -5, 1.1, hit=1); e(at('b10') - .05, 'whoosh', -9, .4); e(at('b10', .02), 'bear1', -9, .9, off=.4); e(at('b10', .3), 'fish', -8, .6, off=.04)
    e(at('b11') - .08, 'whoosh', -9, .5); e(at('b11', .15), 'trees', -8, .8, off=.3); e(at('b12', .16), 'whoosh', -4, .35, hit=1); e(at('b12', .43), 'whack1', 3, .7, off=.33, hit=1); e(at('b12', .43), 'boom', 0, 1.2, hit=1); e(at('b12', .49), 'bear1', -5, .55, off=.45); e(at('b12', .45), 'trees', -8, .7, off=.35)
    e(at('b13') - .05, 'bearrun', -4, 1.0, off=.25); e(at('b13', .05), 'bear2', -6, .9, off=1.0); e(at('b13', .5), 'whoosh', -8, .5, pan=.5); e(71.33, 'ticks', -11, .46); e(71.79, 'ding', -8, .7, hit=1); e(71.79, 'boom', -8, 1.0)
    # the record, the last question
    e(at('i01') - .08, 'whoosh', -9, .5); e(at('i01', .3), 'shutter', -8, .5); e(at('i02') - .04, 'whoosh', -12, .4); e(at('i02', .3), 'shutter', -9, .5); e(at('i03'), 'stamp', -6); e(at('i03'), 'boom', -7, 1.0)
    e(at('c06') - .08, 'whoosh', -10, .5); e(at('c07') - .05, 'whoosh', -10, .4); e(76.07, 'boom', -3, 1.4, hit=1); e(at('c07', .2), 'thunder', -13, 1.2); e(77.70, 'boom', -5, .7); e(at('c08', .85), 'thunder', -5, .48); e(at('c08', 1.10), 'thunder', -3, .23)
    return E
# steady layers: name, from, to, dB
BEDS = [('stormbed', 0, 2.0, -14, 2.6), ('birds', 2.0, 6.7, -22, 0), ('stormbed', 6.6, 16.6, -15, 2.6), ('stormbed', 16.5, 19.5, -20, 2.6), ('stormbed', 21.5, 31.2, -18, 2.6), ('stormbed', 31.1, 33.3, -17, 2.6), ('room', 33.2, 38.3, -22, 0), ('birds', 38.3, 45.3, -20, 0), ('forest', 45.2, 48.0, -20, 0),
        ('stormbed', 48.0, 53.2, -20, 2.6), ('birds', 53.1, 54.4, -18, 0), ('stormbed', 54.6, 58.0, -20, 2.6), ('forest', 58.0, 61.5, -17, 0), ('pond', 61.4, 66.2, -18, 0), ('forest', 66.0, 72.6, -20, 0), ('room', 72.5, 75.1, -20, 0), ('birds', 75.0, 78.63, -21, 0)]
# music (music2, 126 BPM): video time from..to, song time, treatment
MUSIC = [(0., 4.02, 22.86, 'fit3.81'), (4.02, 19.46, .955, ''), (19.46, 21.55, 16.395, 'far'), (21.55, 54.60, 22.86, ''), (54.60, END, 56.19, '')]
if __name__ == '__main__':
    import glob
    for q in CUTS:
        p = f"{D}/out/seq/{q['n']}/meta.json"; T = json.load(open(p))['T'] if os.path.exists(p) else None; d = q['b'] - q['a'] + q.get('i', 0)
        print(q['n'], f"{q['a']:.2f}-{q['b']:.2f} {q['b'] - q['a']:.2f}", 'T', T, '' if T is None or round(T * 30) >= round(d * 30) else '  <-- TOO SHORT', '' if q['b'] - q['a'] <= 1.5 else ' > 1.5 s')
