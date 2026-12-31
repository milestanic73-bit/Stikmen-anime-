"""5 YEARS FOR THIS (Foogiano, Georgia, December 2020): one plan for the picture (tools/edit.py) and the sound (tools/mix.py). ('a/a1', second, options): a = new3/ankle/out/shots; w('word', n, dt) = a spoken word, at('a/a1', dt) = a moment inside a shot"""
import math
NF = 2046; F_, Z_, S_, W_, D_ = dict(tr='flash'), dict(tr='zoom'), dict(tr='snap'), dict(tr='whip'), dict(tr='diss')
shots([
 # hook: the strap melts through, five years, the reason was not born yet
 ('a/a1', 0., dict(z=(1.03, 1.09), c=(.50, .42))), ('a/a2', 1.13, S_), ('a/n1', 2.49, F_), ('a/n2', 3.35, Z_), ('a/g1', 4.20, F_), ('a/m1', 5.40, Z_), ('a/m2', 6.41, Z_),
 # who, when, bond
 ('a/h1', 7.65, F_), ('a/i1', 9.00, W_), ('a/i2', 10.04, S_), ('a/h2', 10.90, Z_), ('a/h3', 11.75, S_),
 # three rules
 ('a/p1', 12.85, F_), ('a/r1', 13.90, Z_), ('a/a3', 14.95, S_), ('a/a4', 15.88, Z_),
 # what is in it, the light in the strap
 ('a/c1', 17.00, F_), ('a/c2', 18.35, Z_), ('a/b1', 19.55, F_), ('a/b2', 20.85, Z_), ('a/b3', 21.95, Z_), ('a/b4', 23.05, {}),
 # the first night
 ('a/j1', 23.95, F_), ('a/j2', 25.10, Z_), ('a/r2', 25.82, {}), ('a/k1', 27.30, W_), ('a/k2', 28.40, Z_), ('a/k3', 29.35, S_),
 # cut it, melt it
 ('a/b5', 30.72, F_), ('a/b6', 31.72, S_), ('a/b7', 32.55, Z_),
 # satellites, lock, tower
 ('a/d1', 33.82, F_), ('a/d2', 35.10, Z_), ('a/r5', 36.55, S_), ('a/e1', 37.73, F_), ('a/e2', 38.88, Z_),
 # who sees it
 ('a/f0', 39.95, F_), ('a/f1', 40.58, S_), ('a/f2', 41.72, F_), ('a/f3', 43.20, Z_), ('a/f4', 44.60, S_), ('a/g2', 45.70, Z_),
 # the highway (k4 and k5 mirrored: we drive on the right, a car that comes towards us stands on the left shoulder of the picture)
 ('a/k4', 46.95, dict(F_, flip=1)), ('a/k5', 48.10, dict(Z_, flip=1)), ('a/k6', 49.25, S_), ('a/k7', 50.40, Z_), ('a/k8', 51.32, Z_), ('a/r3', 52.40, F_),
 # Memphis
 ('a/r4', 53.88, Z_), ('a/l1', 55.15, F_), ('a/l2', 56.20, Z_),
 # why
 ('a/m3', 57.40, F_), ('a/m4', 58.55, D_), ('a/m5', 59.75, D_), ('a/a5', 61.25, F_), ('a/o1', 62.52, F_), ('a/o1b', 63.70, S_),
 # the choice
 ('a/o2', 64.70, F_), ('a/o3', 65.60, Z_), ('a/o4', 66.40, Z_), ('a/o5', 67.50, Z_)])
WHT, YEL, RED_ = (255, 255, 255), (255, 212, 0), (214, 24, 24)
TITLE, TITLE_Y, TITLE_END = [([('5 YEARS', YEL)], 200, 0), ([('FOR THIS', WHT)], 170, 196)], 232, 1.13
SKIP = [(0., 1.13)]; HOOK = 4.2
HIT, SLAM, LAND, CASH, CUFF, STAMP, LOCK, PLUG, SNAPB, OUT, WAKE, SCREAM, CUT, DIES, REDL, GOT, TOPP, ALERT, FOUND, ARR, SHUT = at('a/a2', .20), at('a/n1', .20), at('a/i2', .10), at('a/h2', .10), at('a/h3', .34), at('a/p1', .24), at('a/a3', .30), at('a/a4', .28), at('a/c2', .52), at('a/r2', .62), at('a/k2', .34), at('a/k3', .10), at('a/b5', .34), at('a/b7', .55), at('a/b7', .92), at('a/r5', .56), at('a/e1', .74), at('a/f4', .16), at('a/k6', .30), at('a/r4', .86), at('a/m3', .78)
C5 = dict(y=385)
TOP = [(10.98, 12.80, 'card', ('BOND: $50,000 CASH', 'ALREADY ON PROBATION'), dict(y=250)), (15.04, 16.94, 'card', ('GTA 6', 'LUCIA WEARS ONE TOO'), dict(y=250)), (20.92, 21.95, 'big', [('FIBER-OPTIC ', YEL), ('STRAP', WHT)], dict(s=112, y=330)), (37.86, 39.90, 'card', ('1 LOCATION A MINUTE', '1,440 A DAY'), dict(y=250)), (41.84, 43.18, 'card', ('150,000+ PEOPLE', 'ON A MONITOR (2021)'), C5), (47.08, 49.20, 'card', ('BARROW COUNTY', 'GEORGIA'), C5),
       (54.00, 56.16, 'card', ('MEMPHIS, TENNESSEE', 'MARCH 11, 2021'), C5), (59.88, 61.20, 'card', ('HOSPITALS TAG', 'NEWBORNS TOO'), C5), (62.74, 64.66, 'card', ('LEFT PRISON', 'APRIL 2026'), C5)]
IMP = [(0., 1.2), (HIT, 1.1), (SLAM, 1.7), (4.20, .4), (7.65, .4), (LAND, .5), (CUFF, .6), (STAMP, 1.0), (LOCK, .7), (PLUG, .3), (17.02, .5), (SNAPB, .6), (19.55, .4), (OUT, .3), (WAKE, .5), (SCREAM, .7), (CUT, 1.4), (31.72, .4), (REDL, .5), (33.82, .5), (GOT, 1.0), (TOPP, .8), (38.90, .7), (40.60, .4), (ALERT, .8), (46.95, .5), (FOUND, .7), (52.40, .5), (ARR, .6), (at('a/l1', .16), .4), (at('a/l1', .36), .4), (at('a/l1', .56), .5), (SHUT, .3), (62.52, .7), (64.70, .5)]
B_ = '../../../bomb/sfx/takes/'
FILES = dict(melt='melt1', melt2='melt2', drop='box2', alarm='alarm1', alarm2='alarm2', cell='cell1', press='press', fetal='fetal', chain='chain1', cuffs='cuffs2', lock='lock1', charge='charge', apart='apart2', back='apart1', fiber='fiber2', unplug='unplug', down='down1', down2='down2', carp='car2', cutter='cut1', flame='flame1', sat='sat', target='target1', tower='tower2', tower1='tower1', center='center', alert='alert1', vib='vib1', patrol='patrol1', knock='knock1', river='river', ward='ward', baby='baby1', lapse='lapse', boots='boots', candles='candles', night=B_ + 'night', power=B_ + 'power1', cash='../../../plane/sfx/takes/cash1')
STARTS = dict(melt=.40, melt2=.30, drop=.03, cell=.07, press=.0, fetal=.18, chain=.18, cuffs=.52, lock=.18, charge=.70, apart=.10, back=.05, fiber=.30, unplug=.12, carp=.0, cutter=.40, flame=.0, sat=.20, target=.0, tower=.0, tower1=.0, alert=.0, vib=.0, patrol=.0, knock=.03, ward=.26, baby=.0, lapse=.05, boots=.15, candles=.14, power=.0, cash=.62)
def SFX():
    E = []
    def e(t, k, rel, dur=None, **o): E.append(dict(t=t, k=k, rel=rel, dur=dur, **o))
    def hit(t, v=0., sub=0.): e(t, 'boom', v, 1.7, hit=1); e(t, 'sub', v - 2 + sub, .9)
    # hook
    hit(0, 3., 1.); e(0, 'melt', 3, 1.0, hit=1); e(.02, 'spark', -2, .12); e(.10, 'arc', -9, .5); e(.35, 'down', -9, .7); e(1.03, 'whoosh', -7, .5); e(HIT, 'drop', 4, .5, hit=1); hit(HIT, 0., 1.); e(HIT + .10, 'alarm', -5, 1.02, fo=.08)
    e(2.39, 'whoosh', -5, .5); e(SLAM - .16, 'scrape', -10, .18); e(SLAM, 'cell', 4, 1.5, hit=1); hit(SLAM, 4., 2.); e(3.25, 'whoosh', -9, .5); e(3.40, 'heart', -4, .5)
    e(4.10, 'whoosh', -7, .5); e(4.20, 'press', -7, 1.25); e(5.30, 'whoosh', -10, .5); e(5.46, 'paper', -10, .6); e(5.62, 'fetal', -5, 2.0, fi=.08)
    # who, when, bond
    e(7.55, 'whoosh', -5, .5); hit(7.65, -3.); e(8.90, 'whoosh', -7, .5); e(9.02, 'click', -8, .2); e(9.06, 'tape', -14, .6); e(9.96, 'whoosh', -9, .5); e(LAND - .18, 'chain', 0, .8, hit=1); hit(LAND, -7.); e(10.80, 'whoosh', -9, .5); e(CASH + .02, 'cash', 2, .4, hit=1); e(CASH + .13, 'paper', -2, .55, fi=.05); e(11.65, 'whoosh', -8, .5); e(CUFF - .02, 'cuffs', 2, .45, hit=1); e(11.80, 'radio', -15, .9, fi=.05)
    # rules
    e(12.75, 'whoosh', -6, .5); e(STAMP - .02, 'stamp', 2, .6, hit=1); hit(STAMP, -1.); e(13.80, 'whoosh', -8, .5); e(13.94, 'arc', -10, .95, fi=.08); e(13.92, 'draw', -11, .7); e(14.85, 'whoosh', -8, .5); e(LOCK - .02, 'lock', 3, .7, hit=1); hit(LOCK, -5.); e(15.78, 'whoosh', -9, .5); e(PLUG - .04, 'charge', 0, .75)
    # inside
    e(16.90, 'whoosh', -5, .5); e(17.00, 'apart', 0, 1.25); hit(17.02, -4.); [e(17.42 + .26 * i, 'tock', -9, .3) for i in range(3)]; e(18.25, 'whoosh', -8, .5); e(18.48, 'back', -2, .8); e(SNAPB - .01, 'clack', -1, .3, hit=1); hit(SNAPB, -6.); e(18.35 + .70, 'ding', -14, .5)
    e(19.45, 'whoosh', -5, .5); e(19.60, 'fiber', -3, 2.4, fi=.15); e(19.62, 'shimmer', -10, 1.2); e(20.75, 'whoosh', -7, .5); e(20.85, 'rush', -10, 1.05, fi=.1); e(21.85, 'whoosh', -10, .5); e(22.95, 'whoosh', -12, .5); e(23.0, 'fiber', -10, .9, off=1.0, fi=.10)
    # the first night
    e(23.85, 'whoosh', -7, .5); e(24.10, 'unplug', -2, 1.05); e(25.0, 'whoosh', -11, .5); e(25.14, 'down2', -5, .95); e(25.88, 'ping', -9, .5); e(OUT - .02, 'off', -1, .3, hit=1); hit(OUT, -6.); e(27.18, 'whoosh', -6, .5); e(27.58, 'carp', 1, 1.0, off=.05, fi=.05, fo=.4, pan=(-.95, .75)); e(28.30, 'whoosh', -11, .5); e(WAKE, 'power', -6, .7); e(WAKE, 'ding', -9, .5)
    e(29.25, 'whoosh', -7, .5); e(28.95, 'riser', -8, .48); e(SCREAM - .04, 'alarm', 3, 1.22, hit=1); hit(SCREAM, -2.)
    # cut it, melt it
    e(30.62, 'whoosh', -6, .5); e(CUT - .30, 'scrape', -11, .28); e(CUT - .03, 'cutter', 5, .45, hit=1); hit(CUT, 1., 1.); e(CUT + .02, 'spark', -3, .12); e(31.62, 'whoosh', -8, .5); e(31.72, 'flame', 3, .95, hit=1); e(31.74, 'fire', -8, .9); e(32.45, 'whoosh', -10, .5); e(32.62, 'arc', -9, .7); e(DIES - .25, 'down', 0, .95); e(REDL, 'alert', -5, .32, fo=.05); hit(REDL, -5.)
    # up and down again
    e(33.72, 'whoosh', -5, .5); hit(33.82, -2.); e(33.86, 'sat', -2, 1.4, fi=.06); e(35.0, 'whoosh', -6, .5); e(35.10, 'rush', -7, 1.4, fi=.12); e(35.9, 'riser', -9, .64); e(36.45, 'whoosh', -8, .5); e(36.56, 'target', -2, .52); e(GOT, 'tock', 0, .3, hit=1); hit(GOT, 0., 1.); e(37.63, 'whoosh', -8, .5); e(TOPP - .72, 'tower', 0, 1.4); hit(TOPP, -1., 1.); e(38.78, 'whoosh', -8, .5); e(38.90, 'tower1', -1, 1.0, hit=1); hit(38.90, -3.)
    # who sees it
    e(39.85, 'whoosh', -6, .5); e(39.97, 'zap', -13, .6, fi=.05); e(40.50, 'whoosh', -8, .5); hit(40.60, -5.); e(40.62, 'door', -8, .5); e(41.62, 'whoosh', -6, .5); hit(41.72, -3.); e(43.10, 'whoosh', -10, .5); e(ALERT - .01, 'alert', 0, .62, hit=1); hit(ALERT, -3.); e(45.60, 'whoosh', -9, .5); e(45.70, 'vib', 1, .80, fo=.03); e(46.49, 'click', -3, .2); e(46.53, 'ding', -13, .5)
    # the highway
    e(46.85, 'whoosh', -5, .5); e(46.93, 'patrol', -1, 1.5, pan=-.25); hit(46.95, -3.); e(48.0, 'whoosh', -9, .5); e(48.10, 'boots', -3, 1.5); e(49.15, 'whoosh', -7, .5); hit(FOUND, -1.); e(FOUND, 'heart', -4, .5); e(50.30, 'whoosh', -9, .5); e(50.42, 'rushlow', -4, .9, fi=.1); e(51.22, 'whoosh', -10, .5); [e(51.36 + .5 * i, 'ping', -11, .4) for i in range(2)]
    e(52.30, 'whoosh', -6, .5); hit(52.40, -3.); e(52.50, 'steps', -8, 1.3)
    # Memphis
    e(53.78, 'whoosh', -7, .5); e(53.90, 'draw', -7, .75); e(53.92, 'tickup', -10, .64); e(ARR - .01, 'tock', -2, .3, hit=1); hit(ARR, -3.); e(55.05, 'whoosh', -6, .5); [e(at('a/l1', h) - .012, 'knock', g, d, off=o, fi=.003, fo=.06, hit=1) for h, o, d, g in ((.16, .035, .17, 4.5), (.36, .200, .19, 4), (.56, .400, .60, 4))]; hit(at('a/l1', .16), -6.); e(56.10, 'whoosh', -8, .5)
    # why
    e(57.30, 'whoosh', -9, .5); e(SHUT - .12, 'ward', -2, .9); e(59.0, 'baby', -5, .95, fi=.05); e(59.85, 'ding', -13, .5); e(61.15, 'whoosh', -8, .5); e(61.28, 'lapse', -2, 1.3)
    e(62.10, 'riser', -8, .42); hit(62.52, 1., 1.); e(62.52, 'cell', -4, 1.2, hit=1); e(62.62, 'candles', -4, 2.1); e(63.60, 'whoosh', -9, .5)
    # the choice
    e(64.60, 'whoosh', -7, .5); hit(64.72, -4.); e(64.76, 'heart', -4, .5); e(65.50, 'whoosh', -10, .5); e(65.62, 'heart', -6, .5); e(65.70, 'ding', -14, .5); e(66.30, 'whoosh', -8, .5); hit(66.42, -4.); e(67.42, 'whoosh', -8, .5); e(67.56, 'lock', -4, .6); e(END - .42, 'riser', -7, .42)
    return E
BEDS = [('hum', 0, 2.55, -14, 0), ('room', 2.45, 4.25, -13, 0), ('room', 5.3, 7.7, -15, 3.), ('night', 7.6, 9.05, -9, 0), ('hum', 8.95, 10.1, -13, 2.), ('room', 10.0, 13.95, -14, 5.), ('hum', 13.85, 15.0, -11, 4.), ('room', 14.9, 19.6, -15, 0), ('night', 23.0, 25.9, -12, 2.), ('hum', 25.8, 27.35, -11, 1.), ('night', 27.25, 30.75, -9, 0), ('hum', 30.7, 33.85, -13, 3.), ('rushlow', 33.8, 36.6, -8, 1.), ('hum', 36.5, 37.8, -13, 0), ('night', 37.7, 40.0, -10, 1.), ('hum', 39.9, 41.8, -9, 5.), ('center', 41.7, 46.4, -9, 0), ('night', 46.9, 52.45, -9, 0),
        ('hum', 52.4, 55.2, -13, 2.), ('night', 55.1, 56.25, -13, 3.), ('river', 56.15, 57.45, -7, 0), ('room', 57.35, 61.3, -13, 0), ('room', 62.5, 64.75, -12, 2.), ('hum', 64.7, END, -13, 0)]
# sfx/music.wav is joined by tools/medley.py on bar lines (139.7 beats, bars of 1.718 s from 0.000): m2 0-24.05 | m4 without drums, its beat comes in at 30.92 | its first bars again at 58.41 | m2, the loud second half, from 61.85
SONG = 'music.wav'; MUSIC = [(0., END, 0., '')]; MUFFLE = [(5.155, 6.86)]; DROP = [(SLAM, .20), (CUT, .16), (GOT, .18), (ALERT, .16), (62.52, .22)]; LIFT = {"First night, he doesn't charge it.": 1.6, 'His dot disappears.': 1.6, "He's gone.": 1.8, 'His lawyer said he wanted to see his son born.': 2.2, 'So... was that love?': 1.2, 'Because the box only knows where the box is.': .8}
SOFTER = []; QUIET = [(24.15, 24.95, -2.), (28.40, 28.70, -1.5), (59.30, 61.10, -4.5)]   # the softest words of the film: the music steps back under them
BREAK = [w('off'), w('and'), w('five'), w('in'), w('makes'), w('or'), w('and', 2), w('twelve'), w('Pings'), w('the', 4)]
DEESS = 4.5   # the compressor lifts the s sounds of the narrator: they step back by up to so many dB
def draw(im, t, B):
    """what is inside: a thin line from the part to its name"""
    a = at('a/c1')
    if a <= t < at('a/c2'):
        for i, (k, s, x, y, ox, oy) in enumerate((('gps', 'GPS CHIP', 824, None, 46, 94), ('modem', 'MODEM', 165, 560, -38, -22), ('batt', 'BATTERY', 188, None, -138, 4))):   # the lines end on the edge of the part, its print stays readable
            d = t - a - .42 - .26 * i
            if d < 0: continue
            px, py = B.PIN('a/c1', (k,), t - a); px += ox; py += oy; y = py if y is None else y; u = B.ss_(d / .12); q = B.text(s, B.INTER, 50, B.YEL, 8, 1); near = abs(py - y) < 75; yy = y if near else y + (36 if py > y else -36); xx = (x + (1 if px > x else -1) * (q.shape[1] / 2 + 6)) if near else min(max(px, x - 60), x + 60)
            B.cv2.line(im, (int(px), int(py)), (int(px + (xx - px) * u), int(py + (yy - py) * u)), (255, 255, 255), 4, B.cv2.LINE_AA); B.cv2.circle(im, (int(px), int(py)), 9, B.YEL, -1, B.cv2.LINE_AA); B.put(im, q, x, y, B.slam(d, .25), min(1., d / .06))
    a = at('a/o4', .06)
    if t >= a:
        for i, (s, c, x) in enumerate((('LOVE', (236, 160, 0), 275), ('RECKLESS', RED_, 700))):
            d = t - a - .30 * i
            if d >= 0: B.put(im, B.box((s,), c, 92), x, 330, B.slam(d, .35), min(1., d / .06))
