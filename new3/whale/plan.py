"""30 SECONDS IN A WHALE'S MOUTH: one plan for the picture (tools/edit.py) and the sound (tools/mix.py). ('w/a1', second, options): w = new3/whale/out/shots; w('word', n, dt) = a spoken word, at('w/a1', dt) = a moment inside a shot"""
import functools, math
NF = 1120
shots([
 # hook: he is already in the mouth, the clock runs
 ('w/a2', 0., dict(z=(1.03, 1.10), c=(.36, .45))), ('w/a1', 1.20, dict(tr='zoom', z=(1.13, 1.20), c=(.48, .0))), ('w/a3', 2.15, dict(tr='zoom', z=(1., 1.10), c=(.64, .47), cap=.72)), ('w/a4', 3.25, dict(tr='zoom', z=(1.16, 1.28), c=(.26, .47), cap=.76)),
 # the lips close
 ('w/b1', 4.22, dict(tr='snap', cap=.74)), ('w/b2', 5.18, dict(tr='zoom', cap=.70)),
 # black, then only an edge of blue light
 ('w/c1', 6.417, dict(i=-.32, cap=.72)), ('w/c2', 7.90, dict(cap=.74)), ('w/c3', 8.88, dict(tr='zoom', cap=.72)), ('w/c4', 10.08, dict(tr='whip', cap=.76)),
 # what it is
 ('w/d1', 11.10, dict(tr='flash', cap=.76, z=(1., 1.05), c=(.50, .45))), ('w/d2', 12.33, dict(tr='zoom', cap=.74)), ('w/d3', 13.25, dict(tr='whip', cap=.74)),
 # good news, bad news
 ('w/e1', 14.04, dict(tr='zoom', cap=.74)), ('w/e2', 14.80, dict(tr='zoom', cap=.74, z=(1., 1.05), c=(.52, .50))), ('w/e3', 15.97, dict(tr='zoom', cap=.665)), ('w/e4', 17.15, dict(tr='zoom', cap=.74)),
 ('w/f1', 18.02, dict(tr='whip', cap=.74)), ('w/f2', 18.93, dict(tr='snap', cap=.76)), ('w/f3', 19.88, dict(tr='zoom', cap=.62)),
 # the boys
 ('w/g1', 21.30, dict(tr='diss', cap=.72)), ('w/g2a', 22.80, dict(tr='diss', cap=.72)), ('w/g2', 23.30, dict(cap=.74)), ('w/g3', 24.62, dict(tr='diss', cap=.76)),
 # out
 ('w/h1', 25.92, dict(i=.30, cap=.74)), ('w/h2', 27.15, dict(tr='flash', cap=.76)), ('w/h3', 28.58, dict(tr='zoom', cap=.76)), ('w/h4', 29.72, dict(tr='zoom', cap=.74, z=(1.04, 1.12), c=(.45, .55))),
 # and the second time he got away
 ('w/i1', 30.45, dict(tr='flash', cap=.74)), ('w/i2', 31.90, dict(tr='whip', cap=.70, z=(1.10, 1.24), c=(.5, .40))), ('w/i3', 32.72, dict(tr='zoom', cap=.72, z=(1.08, 1.18), c=(.38, .48))),
 # the choice
 ('w/j1', 33.80, dict(tr='whip', cap=.72)), ('w/j2', 35.00, dict(tr='zoom', cap=.76)), ('w/j3', 35.90, dict(tr='whip', cap=.74))])
WHT, YEL = (255, 255, 255), (255, 212, 0)
TITLE, TITLE_Y, TITLE_END = [([('INSIDE A WHALE', WHT)], 118, 0), ([('IN REAL TIME', YEL)], 172, 148)], 345, 2.36
SKIP = [(0., 2.30), (34.98, 60.)]; HOOK = 4.15; STOP = 30.   # the title and the last question stand big at the top, word by word with the voice
SHOVE, DARK, SHARK, OUT_, FLY, LAND, FIST = w('shove...'), w('black.'), w('Shark.'), 27.15, at('w/h3', .14), at('w/h4', .06), at('w/j2', .33)
TOP = [(5.05, 7.30, 'card', ('JUNE 11, 2021', 'CAPE COD, MASSACHUSETTS'), dict(y=385)), (8.95, 11.04, 'card', ('LOBSTER DIVER, 56', 'MICHAEL PACKARD'), dict(y=385)), (STOP + .10, 31.86, 'note', 'HIS OWN ESTIMATE', dict(s=40, y=306)), (31.95, 33.74, 'card', ('2001', 'COSTA RICA'), dict(y=425)),
       (35.02, 35.88, 'big', [('FIGHT', YEL), ('BACK', WHT)], dict(s=150, y=425)), (35.92, END + 1., 'big', [('OR PLAY', WHT), ('DEAD?', YEL)], dict(s=150, y=425))]
@functools.lru_cache(64)
def dial(k):
    """a stopwatch whose yellow field is full at 0:30; k = 0..300 tenths"""
    from PIL import Image, ImageDraw
    import numpy as np
    q = 4; n = 128 * q; im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (n // 2, n // 2 + 6 * q); disk = lambda r, col: d.ellipse((c[0] - r * q, c[1] - r * q, c[0] + r * q, c[1] + r * q), fill=col); knob = lambda e, col: (d.rounded_rectangle((c[0] - (9 + e) * q, c[1] - (61 + e) * q, c[0] + (9 + e) * q, c[1] - 40 * q), 4 * q, fill=col), d.line([(c[0] + 33 * q, c[1] - 35 * q), (c[0] + 42 * q, c[1] - 44 * q)], fill=col, width=(10 + 2 * e) * q))
    knob(6, (0, 0, 0, 255)); disk(54, (0, 0, 0, 255)); knob(0, (255, 255, 255, 255)); disk(48, (255, 255, 255, 255)); disk(38, (22, 26, 32, 255)); r = 38 * q; d.pieslice((c[0] - r, c[1] - r, c[0] + r, c[1] + r), -90, -90 + 360 * min(k, 300) / 300, fill=(255, 212, 0, 255)); a = np.asarray(im.resize((128, 128), Image.LANCZOS), np.float32) / 255; a = a.copy(); a[..., :3] *= a[..., 3:]; return a
def draw(im, t, B):
    """the clock of the film: runs from the first frame, stands still at 0:30"""
    k = min(int(t * 10 + 1e-6), 300); s, f = divmod(k, 10); stop = t >= STOP; col = YEL if stop else WHT; z = 1 + (.30 * math.exp(-(t - STOP) / .10) if stop else .05 * math.exp(-(t % 1.) / .07)); big, small = 128, 84; y = 205
    cw = max(B.width(c, B.ANTON, big) for c in '0123456789') + 3; cs = max(B.width(c, B.ANTON, small) for c in '0123456789') + 2; col_w, dot_w = 30, 22; tot = 108 + 14 + 3 * cw + col_w + dot_w + cs; x = 505 - tot * z / 2; B.put(im, dial(k), x + 54 * z, y, z, 1.); x += 122 * z
    for ch, wd, sz, dy in (('0', cw, big, 0), (':', col_w, big, -6), (str(s // 10), cw, big, 0), (str(s % 10), cw, big, 0), ('.', dot_w, small, 17), (str(f), cs, small, 17)): B.put(im, B.text(ch, B.ANTON, sz, col, 11), x + wd * z / 2, y + dy * z, z, 1.); x += wd * z
IMP = [(0., 1.0), (1.20, .3), (2.15, .4), (SHOVE, 1.4), (DARK, .5), (SHARK, 1.1), (10.08, .3), (12.33, .4), (17.40, .4), (18.93, .4), (OUT_, 1.5), (FLY, .9), (LAND, .7), (30.45, .3), (31.90, .3), (FIST, 1.2), (35.90, .4)]
FILES = dict(lunge='lunge1', lunge2='lunge2', shut='shut1', shut2='shut2', call='call1', call2='call2', inside='inside2', inside1='inside1', bristle='bristle1', bristle2='bristle2', breach='breach1', breach2='breach2', yell='yell1', yell2='yell2', plane='pass1', film='film2', punch='punch2', shark='shark1', shark2='shark2', thrown='thrown1')
STARTS = dict(shut=.48, shut2=.28, breach=.10, breach2=.20, yell=.18, yell2=.04, film=.52, thrown=.12)
def SFX():
    E = []; A = lambda n, dt=0.: at('w/' + n, dt)
    def e(t, k, rel, dur=None, **o): E.append(dict(t=t, k=k, rel=rel, dur=dur, **o))
    def hit(t, v=0., sub=0.): e(t, 'boom', v, 1.7, hit=1); e(t, 'sub', v - 2 + sub, .9)
    hit(0, 4., 1.); e(0, 'lunge2', 1, 1.2, off=1.32, hit=1); e(.04, 'yell2', -1, .70, hit=1); e(1.12, 'whoosh', -7, .5); e(1.18, 'bubbles1', -5, .9, off=.62); e(1.25, 'call', -6, 2.0, off=.75, fi=.2); e(2.07, 'whoosh', -7, .5); e(2.15, 'lunge', -1, 1.6, off=.42, fi=.1); e(3.17, 'whoosh', -8, .5); e(3.55, 'riser', -8, .66)
    e(SHOVE - .02, 'shut', 3, .9, hit=1); hit(SHOVE, 4., 2.); e(SHOVE + .10, 'yell', -2, .9); e(4.24, 'swish2', -6, .5); e(5.10, 'whoosh', -8, .5); e(5.20, 'bubbles2', -3, 1.1, off=.7); e(5.55, 'riser', -8, .80); e(DARK - .04, 'shut2', 4, 1.3, hit=1); hit(DARK, 1., 2.)
    e(6.72, 'heart', 0, .5); e(6.95, 'inhale', -8, .8, off=.10); e(7.40, 'heart', 0, .5); e(7.52, 'shark2', -1, 1.3); e(SHARK - .03, 'shark', 2, .8, hit=1); hit(SHARK, 2., 1.)
    e(8.80, 'whoosh', -10, .5); e(9.10, 'bristle', 2, .95, off=.5); e(9.98, 'whoosh', -8, .5); e(10.12, 'bristle2', 0, .85, off=.8); e(10.42, 'pop', -8, .3); e(A('d1') - .05, 'whoosh', -8, .5); e(11.02, 'call2', -3, 3.0, off=1.0, fi=.15); e(12.25, 'whoosh', -9, .5); e(12.36, 'swish2', -5, .5); e(12.50, 'bubbles1', -5, .9, off=.62); e(13.17, 'whoosh', -8, .5); [e(13.28 + .13 * i, 'swish2', -10 + i % 2, .22, pan=(-.6, .6)[i % 2]) for i in range(5)]
    e(13.96, 'whoosh', -10, .5); e(w('Good'), 'ding', -9, .8); e(14.72, 'whoosh', -9, .5); e(14.84, 'draw', -10, .75); e(15.00, 'squelch', -9, .18); e(15.90, 'whoosh', -9, .5); e(17.08, 'whoosh', -9, .5); e(17.42, 'gulp', -2, .4); hit(17.42, -5.); e(17.94, 'whoosh', -8, .5); e(w('Bad'), 'sub', 0, .9); e(18.90, 'thud', -3, .4); e(18.96, 'squelch', -6, .18); e(19.0, 'groan', -8, 1.0, off=.55); e(19.80, 'whoosh', -9, .5); e(19.94, 'ping', -8, 1.4)
    e(21.22, 'shimmer', -10, 1.7); [e(t, 'heart', v, .5) for t, v in ((22.86, -3), (23.55, -1), (24.30, 0), (24.98, 1), (25.62, 2))]; e(23.38, 'inhale', -11, .8, off=.10); e(24.70, 'groan', -9, 1.2, off=.55); e(25.95, 'shimmer', -8, 1.2); e(OUT_ - .85, 'riser', -3, .85)
    hit(OUT_, 5., 2.); e(OUT_ - .02, 'breach', 5, 2.0, hit=1); [e(t, 'swish2', -5, .45, pan=p) for t, p in ((27.55, -.5), (27.85, .5), (28.15, -.5))]; e(28.50, 'whoosh', -4, .5); e(FLY, 'breach2', 0, 1.3, hit=1); e(FLY + .02, 'thrown', 0, 1.2, hit=1); e(LAND, 'splash', 2, 1.0, hit=1); e(LAND + .28, 'gasp', -6, .55, off=.40); e(STOP, 'ding', -3, .8); e(STOP, 'tock', -1, .3)
    e(30.37, 'whoosh', -8, .5); e(30.52, 'film', 3, .8, hit=1); e(31.82, 'whoosh', -8, .5); e(31.92, 'plane', 0, 1.96, off=.55, fi=.15); e(32.64, 'whoosh', -11, .5)
    e(33.72, 'whoosh', -7, .5); e(33.84, 'lunge2', -4, 1.2, off=.95, fi=.1); e(34.92, 'whoosh', -8, .5); e(FIST, 'punch', 4, .7, hit=1); hit(FIST, 1.); e(FIST + .05, 'bubbles2', -4, .7, off=.7); e(35.82, 'whoosh', -7, .5); e(36.05, 'heart', 0, .5); e(36.62, 'heart', 0, .5); e(END - .42, 'riser', -8, .42)
    return E
BEDS = [('amb', 0, 5.3, -11, 0), ('inside', 5.0, 11.15, -8, 3.4), ('amb', 11.05, 14.1, -11, 2.), ('inside', 14.0, 18.1, -9, 3.4), ('amb', 18.0, 19.0, -11, 4.), ('inside', 18.9, 19.95, -7, 4.6), ('amb', 19.85, 21.4, -11, 1.), ('hum', 21.2, 27.1, -17, 0), ('inside1', 21.9, 27.05, -9, 2.6), ('surf', 27.1, 30.5, -9, 0), ('gulls', 27.4, 30.5, -14, .5), ('room', 30.4, 31.8, -14, 0), ('hum', 30.4, 31.8, -15, 2.), ('forest', 31.7, 33.85, -15, 0), ('amb', 33.75, 35.05, -11, 3.), ('inside', 34.95, END, -8, 4.2)]
# m4: 123.8 beats, bars of 1.939 s from 1.907 s, two chords in turn; its bright bars (7-9) carry the hook and the moment he is thrown out, its thin bars (11-14) the dark, its last hit the last word
SONG = 'm4.mp3'; B_, S0 = 1.939, 1.907; MUSIC = [(a * B_, min(b * B_, END), S0 + k * B_, '') for a, b, k in ((0, 2, 7), (2, 8, 1), (8, 14, 9), (14, 17, 7), (17, 20, 15))]; MUFFLE = [(DARK, SHARK - .03), (22.85, 25.94)]; DROP = [(SHOVE, .22), (OUT_, .55)]; LIFT = {}
SOFTER = [(29.24, 29.46, -6.)]; DEHISS = [(26.35, 26.47, -4.5)]; ONELINE = ('NOT ONE BROKEN BONE',)
BREAK = [w('fist.')]; HOLDS = [(6.40, 6.777), (8.50, 8.86), (31.60, 31.90)]   # FIST stands on the red picture; GOES BLACK, SHARK and NOT ONE BROKEN BONE leave with their pictures
