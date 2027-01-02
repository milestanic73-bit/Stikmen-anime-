"""5 YEARS FOR THIS? (Foogiano, Georgia, December 2020), version 6: one plan for the picture (tools/edit.py) and the sound (tools/mix.py). ('a/a1', second, options): a = new3/ankle/out/shots; w('word', n, dt) = a spoken word, at('a/a1', dt) = a moment inside a shot"""
import math
NF = 1935; F_, Z_, S_, W_, D_ = dict(tr='flash'), dict(tr='zoom'), dict(tr='snap'), dict(tr='whip'), dict(tr='diss')
shots([
 # hook: the strap melts through, five years, the reason was not born yet
 ('a/a1', 0., dict(z=(1.05, 1.17), c=(.50, .0))), ('a/a2', 1.13, {}), ('a/n1', 2.40, F_), ('a/n2', 3.40, {}), ('a/g1', 4.25, Z_), ('a/m1', 5.45, {}), ('a/m2', 6.35, S_),
 # who he is: the studio, the chain, the chart, the arrest
 ('a/i1', 7.32, F_), ('a/i3', 8.58, {}), ('a/i2', 9.42, S_), ('a/q1', 10.42, {}), ('a/w1', 11.68, W_), ('a/h3', 12.55, {}),
 # bond and three rules
 ('a/h2', 13.50, Z_), ('a/p1', 14.40, {}), ('a/r1', 15.12, Z_), ('a/s4', 16.05, dict(z=(1.20, 1.24), c=(.62, 1.0))), ('a/s6', 17.10, S_),
 # the first night
 ('a/s1', 18.20, D_), ('a/j2', 19.45, {}), ('a/r2', 20.10, Z_), ('a/s3', 21.00, dict(i=.03, z=(1.24, 1.13), c=(.52, 1.0))), ('a/f2', 21.60, W_), ('a/r6', 22.40, {}), ('a/f5', 23.50, S_),
 # the light in the strap, the place, the tower, who sees it
 ('a/b1', 24.50, {}), ('a/b2', 25.60, dict(Z_, g=1.35)), ('a/b5', 26.66, {}), ('a/s2', 27.40, {}), ('a/r5', 28.10, dict(Z_, i=.26)), ('a/e1', 28.72, {}), ('a/f4', 29.85, W_), ('a/f3', 30.95, {}), ('a/g2', 31.95, dict(S_, z=(1.20, 1.26), c=(.55, 1.0))),
 # the highway (k4 and k5 mirrored: we drive on the right, a car that comes towards us stands on the left shoulder of the picture)
 ('a/k4', 32.95, dict(W_, flip=1)), ('a/k5', 34.15, dict(flip=1)), ('a/k10', 35.22, {}), ('a/k6', 35.84, {}), ('a/k9', 36.72, {}), ('a/k7', 37.32, {}),
 # where is he? online
 ('a/t1', 38.30, F_), ('a/q2', 39.10, {}), ('a/q3', 39.85, S_), ('a/h1', 40.60, dict(W_, i=.30)), ('a/v1', 41.60, {}), ('a/v1', 42.30, dict(i=.70, z=(1.34, 1.44), c=(.53, .30))), ('a/v2', 43.05, dict(Z_, z=(1.17, 1.42), c=(.72, 1.0))),
 # December, January, February, March 11
 ('a/cal1', 44.57, dict(z=(1.10, 1.105), c=(.60, .0))), ('a/u1', 46.05, D_), ('a/x1', 46.68, dict(z=(1.16, 1.18), c=(.86, .0))), ('a/cal2', 47.75, dict(Z_, z=(1.07, 1.08), c=(.5, 1.0))),
 # Memphis
 ('a/l2', 48.78, W_), ('a/l1', 49.40, dict(i=.10)), ('a/l3', 50.20, {}), ('a/l4', 51.10, S_),
 # why
 ('a/u2', 51.95, {}), ('a/m7', 53.00, D_), ('a/m7', 53.70, dict(i=.70, z=(1.27, 1.29), c=(.5, .21))), ('a/g3', 54.42, {}), ('a/m3', 55.58, {}), ('a/m4', 56.27, Z_), ('a/m5', 56.98, D_), ('a/a5', 58.00, {}),
 # five years, the choice, back to the first picture
 ('a/o1', 59.15, {}), ('a/o6', 60.30, D_), ('a/o3', 61.25, D_), ('a/o4', 62.17, {}), ('a/o5', 63.35, dict(D_, z=(1.0, 1.125), c=(.42, .0), i=.10))])
WHT, YEL, RED_ = (255, 255, 255), (255, 212, 0), (214, 24, 24)
TITLE, TITLE_Y, TITLE_END = [([('5 YEARS', YEL)], 200, 0), ([('FOR THIS?', WHT)], 166, 196)], 232, 1.13
SKIP = [(0., 1.13)]; HOOK = 4.2
HIT, SLAM, LAND, CASH, CUFF, STAMP, LOCK, PLUG, OUT, WAKE, SCREAM, CUT, GOT, TOPP, ALERT, FOUND, SNAP, PIN, RINGED, CLICK, SHUT, TEAR, RED2 = at('a/a2', .20), at('a/n1', .20), at('a/i2', .10), at('a/h2', .10), at('a/h3', .03), at('a/p1', .24), at('a/s4', .34), at('a/s6', .28), at('a/r2', .62), at('a/r6', .46), at('a/f5', .02), at('a/b5', .34), at('a/r5', .56), at('a/e1', .74), at('a/f4', .16), at('a/k10', .33), at('a/q2', .42), at('a/x1', .34), at('a/cal2', .36), at('a/l4', .34), at('a/m3', .20), at('a/cal1', .84), at('a/s2', .01)
C5 = dict(y=385); DAY = lambda a, b, n: (a, b, 'card', ('ON THE RUN', f'DAY {n}', 1.5), dict(y=255))
TOP = [(13.60, 15.06, 'card', ('BOND: $50,000 CASH', 'ALREADY ON PROBATION', 1.2), dict(y=250)), (33.25, 35.18, 'card', ('BARROW COUNTY', 'GEORGIA', 1.35), C5), DAY(38.42, 39.08, 1), DAY(44.70, 45.44, 17), DAY(45.72, 46.66, 45), DAY(46.75, 47.73, 70), DAY(48.88, 50.16, 87), (59.42, 61.20, 'card', ('LEFT PRISON', 'APRIL 2026', 1.35), C5)]
IMP = [(0., 1.5), (HIT, 1.1), (SLAM, 1.9), (4.25, .4), (7.32, .4), (LAND, .5), (11.70, .5), (CUFF, .6), (STAMP, 1.0), (LOCK, .2), (PLUG, .3), (OUT, .4), (WAKE, .5), (SCREAM, .8), (CUT, 1.3), (RED2, .6), (GOT, 1.0), (TOPP, .8), (ALERT, .8), (32.95, .5), (FOUND, .7), (38.30, .9), (SNAP, .3), (44.58, .3), (TEAR + .05, .5), (PIN, .5), (47.75, .6), (at('a/l1', .16), .4), (at('a/l1', .36), .4), (at('a/l1', .56), .5), (50.22, .9), (CLICK, 1.0), (SHUT, .3), (59.22, 1.1), (62.20, .4)]
B_ = '../../../bomb/sfx/takes/'
FILES = dict(melt='melt1', melt2='melt2', drop='box2', alarm='alarm1', alarm2='alarm2', cell='cell1', press='press', fetal='fetal', chain='chain1', cuffs='cuffs2', lock='lock1', charge='charge', fiber='fiber2', unplug='unplug', down='down1', down2='down2', carp='car2', cutter='cut1', target='target1', tower='tower2', tower1='tower1', center='center', alert='alert1', vib='vib1', patrol='patrol1', knock='knock1', river='river', ward='ward', baby='baby1', lapse='lapse', boots='boots', candles='candles', night=B_ + 'night', power=B_ + 'power1', cash='../../../plane/sfx/takes/cash1',
             jail='gate', bust='burst', page='page', mark='marker', pin='pin', photo='shutter', likes='likes', cruiser='cruiser', slate='slate', blip='blip')
STARTS = dict(melt=.40, melt2=.30, drop=.03, cell=.07, press=.0, fetal=.18, chain=.18, cuffs=.52, lock=.18, charge=.70, fiber=.30, unplug=.12, carp=.0, cutter=.40, target=.0, tower=.0, tower1=.0, alert=.0, vib=.0, patrol=.0, knock=.03, ward=.26, baby=.0, lapse=.05, boots=.15, candles=.14, power=.0, cash=.62,
              jail=.10, bust=.34, page=.27, mark=.03, pin=.36, photo=.08, likes=.42, cruiser=.0, slate=.0, blip=.22)
AIR = 0   # no whoosh of its own on every cut: only the ones written here
def SFX():
    E = []
    def e(t, k, rel, dur=None, **o): E.append(dict(t=t, k=k, rel=rel, dur=dur, **o))
    def hit(t, v=0., sub=0.): e(t, 'boom', v, 1.7, hit=1); e(t, 'sub', v - 2 + sub, .9)
    # hook: fire and alarm from the first picture on
    hit(0, 4., 2.); e(0, 'melt', 4, 1.05, hit=1); e(0., 'spark', -1, .12); e(.05, 'alarm', -8, 1.05, fo=.10); e(.12, 'arc', -9, .5); e(1.03, 'whoosh', -9, .4); e(HIT, 'drop', 5, .5, hit=1); hit(HIT, 0., 1.); e(HIT + .12, 'alarm', -6, .90, fo=.08)
    e(SLAM - .30, 'riser', -9, .26); e(SLAM - .17, 'scrape', -8, .18); e(SLAM, 'cell', 6, 1.5, hit=1); hit(SLAM, 5., 3.); e(3.46, 'heart', -4, .5); e(4.27, 'press', -6, 1.2); e(5.48, 'fetal', -4, 1.85, fi=.06)
    # who he is
    e(7.22, 'whoosh', -6, .5); hit(7.32, -2.); e(7.36, 'click', -8, .2); e(7.40, 'tape', -14, .6); e(LAND - .18, 'chain', 1, .8, hit=1); hit(LAND, -7.); e(10.46, 'tickup', -10, .64); e(11.10, 'ding', -10, .6); e(11.60, 'whoosh', -9, .4); e(11.66, 'blip', 1, .95, hit=1); hit(11.70, -3.); e(CUFF - .02, 'cuffs', 2, .45, hit=1)
    # bond, rules
    e(CASH + .02, 'cash', 2, .4, hit=1); e(CASH + .13, 'paper', -2, .55, fi=.05); e(STAMP - .02, 'stamp', 2, .6, hit=1); hit(STAMP, -2.); e(15.16, 'draw', -10, .7); e(LOCK - .02, 'lock', -2, .5, hit=1); e(LOCK, 'blip', -7, .5); e(PLUG - .04, 'charge', 0, .75)
    # the first night
    e(18.10, 'down', -4, .8); hit(18.22, -6.); [e(18.42 + .645 * i, 'ping', -12, .35) for i in range(2)]; e(19.47, 'down2', -4, .95); e(20.16, 'ping', -11, .5); e(OUT - .02, 'off', 0, .3, hit=1); hit(OUT, -5.); e(21.50, 'whoosh', -8, .4); e(WAKE - .02, 'ping', -2, .6, hit=1); hit(WAKE, -4.); e(WAKE, 'power', -7, .6); e(23.02, 'riser', -7, .48); e(SCREAM - .04, 'alarm', 3, .98, hit=1, fo=.06); hit(SCREAM, 0., 1.)
    # light, place, tower, screen
    e(24.60, 'fiber', -3, 1.9, fi=.15); e(25.62, 'rush', -9, 1.0, fi=.1); e(CUT - .30, 'scrape', -11, .28); e(CUT - .03, 'cutter', 5, .45, hit=1); hit(CUT, 1., 1.); e(CUT + .02, 'spark', -3, .12); e(RED2, 'alarm', 0, .64, hit=1, fo=.05); hit(RED2, -4.); e(28.12, 'target', -3, .28); e(GOT, 'tock', 0, .3, hit=1); hit(GOT, -1., 1.); e(TOPP - .72, 'tower', 0, 1.35); hit(TOPP, -1., 1.); e(ALERT - .01, 'alert', 0, .62, hit=1); hit(ALERT, -3.); e(31.95, 'vib', 1, .80, fo=.03); e(32.74, 'click', -3, .2)
    # the highway; then nothing
    e(32.86, 'whoosh', -7, .4); e(32.94, 'patrol', 0, 1.5, pan=-.25); hit(32.95, -3.); e(34.17, 'boots', -2, 1.05); e(35.05, 'alarm', -12, 1.60, fi=.30, fo=.03); e(FOUND, 'heart', -3, .5); e(FOUND, 'boom', -3, 1.06, hit=1, fo=.34); e(FOUND, 'sub', -5, .9); e(36.22, 'heart', -6, .5)
    # online
    e(37.98, 'riser', -7, .32); hit(38.30, 2., 2.); e(38.36, 'steps', -7, .75); e(SNAP - .05, 'photo', 2, .4, hit=1); [e(39.95 + .15 * i, 'likes', -4 + i, .15, fo=.03, pan=(-.3, .3, -.1, .2)[i]) for i in range(4)]; e(40.52, 'whoosh', -10, .4); e(40.62, 'jail', 1, .95, hit=1); e(40.74, 'steps', -8, .80); e(41.60, 'slate', 2, 1.45, hit=1); e(43.07, 'click', -4, .2); e(43.10, 'paper', -7, .5)
    # December, January, February, March 11: one beat each, heavier every time
    hit(44.58, -4.); e(TEAR - .03, 'page', 2, .7, hit=1); hit(46.05, -4.); e(46.04, 'carp', -3, .62, off=.05, fi=.03, fo=.25, pan=(.9, -.8)); hit(46.68, -2.); e(PIN - .02, 'pin', 2, .5, hit=1); e(47.27, 'riser', -8, .48); hit(47.75, 0., 1.); e(47.74, 'mark', 0, .46)
    # Memphis
    e(48.68, 'whoosh', -7, .4); [e(at('a/l1', h) - .012, 'knock', g, d, off=o, fi=.003, fo=.06, hit=1) for h, o, d, g in ((.16, .035, .17, 4.5), (.36, .200, .19, 4), (.56, .400, .24, 4))]; hit(at('a/l1', .16), -6.); e(50.19, 'bust', 4, .9, hit=1); hit(50.22, 1., 2.); e(CLICK - .02, 'cuffs', 5, .45, hit=1); hit(CLICK, 0., 2.)
    # why
    e(54.44, 'press', -9, 1.05); e(55.56, 'steps', -4, .62); e(SHUT - .03, 'ward', -2, .62, fo=.15); e(57.62, 'baby', -9, .36, fi=.05, fo=.10); e(58.02, 'lapse', -3, 1.1)
    # five years, the choice, the loop
    hit(59.20, 3., 3.); e(59.18, 'cell', -1, 1.4, hit=1); e(59.17, 'candles', -6, 2.2); [e(at('a/o1', .175 * i), 'tock', -9, .16) for i in range(5)]; e(61.30, 'heart', -6, .5); e(62.20, 'heart', -4, .5); e(63.42, 'lock', -6, .6); e(END - .52, 'riser', -6, .52)
    return E
BEDS = [('hum', 0, 2.45, -14, 0), ('room', 2.40, 4.25, -13, 0), ('room', 5.4, 7.35, -15, 3.), ('hum', 7.3, 10.45, -13, 2.), ('night', 11.6, 12.6, -10, 0), ('room', 12.5, 15.1, -14, 5.), ('room', 16.0, 18.3, -15, 0), ('night', 18.2, 20.15, -12, 2.), ('hum', 20.1, 21.65, -11, 1.), ('center', 21.58, 24.52, -12, 0), ('hum', 24.5, 29.9, -13, 3.), ('center', 29.85, 32.0, -12, 0), ('room', 31.9, 33.0, -14, 2.), ('night', 32.95, 36.66, -8, 0), ('night', 36.5, 38.2, -19, 3.),
        ('night', 38.3, 39.9, -12, 1.), ('night', 41.6, 43.05, -12, 2.), ('room', 43.0, 45.7, -15, 0), ('cruiser', 45.65, 46.7, -9, .3), ('room', 46.6, 48.8, -14, 2.), ('river', 48.75, 49.45, -8, 0), ('night', 49.35, 51.95, -11, 3.), ('cruiser', 51.9, 53.05, -5, 0), ('room', 53.0, 58.1, -14, 0), ('room', 59.15, 62.2, -13, 2.), ('hum', 62.1, END, -14, 0)]
# sfx/music.wav is joined by tools/medley.py on bar lines (140 beats): the hook and the ride, the music box alone in the first night (18.2), the beat again on "screaming" (23.62), it stops by itself before "He's gone" (36.5), the heaviest part from 38.30, nothing but its echo after the cuffs (51.44), then the quiet opening of the same piece without any drum, whose own rise runs into the first beat of the film again: the loop is the piece itself
SONG = 'music.wav'; MUSIC = [(0., END, 0., '')]; MUFFLE = [(2.42, 2.60), (20.72, 21.60)]; DROP = [(SLAM, .18), (18.20, .12), (CUT, .14), (GOT, .16), (38.30, .10), (50.20, .14)]; LIFT = {'His dot disappears.': 1.6, "He's gone.": 2.0, 'to see his son born.': 2.2, 'The baby was due right around then.': 1.0, 'Was that love?': 1.4, 'One night on his ankle.': .8}
HUSH = [(36.64, 38.06)]   # the silence round "He's gone."
SOFTER = []; RADIO = (300, 5200, 2.5); QUIET = [(18.95, 19.30, -11.), (55.95, 57.60, -9.)]; VOX = [(56.18, 57.47, 7.5), (19.03, 19.18, 5.), (30.99, 31.78, 1.5)]; DEHISS = [(56.28, 56.42, -5.), (34.56, 34.70, -4.), (22.56, 22.70, -4.), (23.57, 23.75, -7., 2900)]   # the softest words of the film: the music steps back under them
BREAK = [w('off'), w('and'), w('December.'), w('"First')]
DEESS = 4.5   # the compressor lifts the s sounds of the narrator: they step back by up to so many dB
def draw(im, t, B):
    """the two answers stand where the two bands lie"""
    a, b, c, z = w('love?'), at('a/o4'), w('reckless?'), 64.22
    def put(s, col, x, d, t1): k = min(1., d / .06, max(0., (t1 - t) / .10)); B.put(im, B.box((s,), col, 122), x, 340, B.slam(d, .35), k) if d >= 0 and k > 0 else None
    if a <= t < b: put('LOVE', (236, 160, 0), 505, t - a, 99)
    if b <= t < z: put('LOVE', (236, 160, 0), 505 - 277 * B.ss_((t - b) / .14), 1., z); put('RECKLESS', RED_, 672, t - c, z)
