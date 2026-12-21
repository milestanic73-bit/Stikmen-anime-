# Build proj/www/shots.json for the Max Headroom signal-hijacking video (vo/vo.wav = 148.97 s).
# Row: start, module, variant, cam, extras. A row ends where the next starts.
# Spoken words are burnt in mid-screen by engine.html (words.json). Cards at the top = facts NOT spoken.
import json, os
END = 149.60
TOP = 0.11
def card(*lines, at=0.1, size=80, step=0.4): return {'card': {'lines': list(lines), 'y': TOP, 'at': at, 'size': size, 'step': step}}
def place(t, s, at=0.1): return {'place': {'t': t, 's': s, 'y': 0.13, 'at': at}}
def tag(t, s, at=0.15): return {'tag': {'t': t, 's': s, 'at': at, 'y': 0.1}}
M = 'home'
R = [
 # hook
 (0.00, M, '', 'screen', {'scr': 'mask', 'wild': 0.5, **card('TV HIJACKED', at=0.0, size=104)}),
 (1.40, 'city', '', 'street', {'beam': 'h'}),
 (2.80, 'city', '', 'sky', {}),
 (4.20, 'station', '', 'wall', {'scr': 'mask', 'wild': 0.4}),
 (5.20, M, '', 'tv', {'scr': 'mask', 'wild': 0.3}),
 (6.90, 'city', '', 'roof', {'nodish': False, **card('STILL UNSOLVED', size=80)}),
 # 9:14 pm
 (8.40, 'city', '', 'hancock', place('STATION 1 TRANSMITTER', '100 STORIES UP')),
 (10.70, M, '', 'clock', {'scr': 'news'}),
 (12.10, M, '', 'wide', {'scr': 'news'}),
 (14.10, M, '', 'tv', {'scr': 'news'}),
 (16.20, M, '', 'screen', {'scr': 'sports', **card('BEARS HIGHLIGHTS')}),
 (17.70, M, '', 'faces', {'scr': 'sports'}),
 (19.30, M, '', 'tv', {'scr': 'sports>black@0.75'}),
 (21.30, M, '', 'faces', {'scr': 'black', **card('DEAD AIR')}),
 (23.55, M, '', 'screen', {'scr': 'black>mask@0.6', 'wild': 0.2}),
 (25.40, M, '', 'screen', {'scr': 'mask', 'wild': 0.15, 'st': 2}),
 (27.20, M, '', 'side', {'scr': 'mask', 'wild': 0.2}),
 (29.05, M, '', 'screen', {'scr': 'mask', 'wild': 0.3, 'st': 5}),
 (31.00, M, '', 'faces', {'scr': 'mask', 'wild': 0.2}),
 (31.90, M, '', 'low', {'scr': 'mask', 'wild': 0.8, 'roll': 0.05, **card('SIGNAL INTRUSION', size=70)}),
 # the station
 (33.95, 'station', '', 'ctrl', {'scr': 'mask', **place('MASTER CONTROL', 'STATION 1')}),
 (35.80, 'station', '', 'mon', {'scr': 'mask', 'wild': 0.3}),
 (37.60, 'station', '', 'eng', {'scr': 'mask', 'alarm': 1}),
 (39.15, 'station', '', 'console', {'scr': 'mask', 'ring': 1}),
 (40.60, 'city', '', 'beam', {'beam': 'h', 'beamAt': 0.2}),
 (42.55, 'station', '', 'console', {'scr': 'mask'}),
 (44.40, 'station', '', 'knob', {'scr': 'mask', 'turn': [0.4, 1.4]}),
 (46.55, 'station', '', 'mon', {'scr': 'mask>news@0.5'}),
 (48.60, 'station', '', 'studio', {'scr': 'news', 'vf': 'news'}),
 (50.85, 'station', '', 'viewf', {'scr': 'news', 'vf': 'news', 'talk': 1}),
 (52.50, M, '', 'tv', {'scr': 'news', 'talk': 1}),
 # two hours later
 (54.40, M, '', 'wide', {'scr': 'news'}),
 (55.65, M, '', 'screen', {'scr': 'news>static@0.4'}),
 (56.45, 'city', '', 'sears', place('STATION 2', 'SAME NIGHT')),
 (59.00, M, 'late', 'clock', {'scr': 'scifi'}),
 (60.80, M, 'late', 'wide', {'scr': 'scifi'}),
 (62.00, M, 'late', 'screen', {'scr': 'scifi', **card('SCI-FI EPISODE', '"HORROR OF FANG ROCK"', size=58)}),
 (63.80, M, 'late', 'tv', {'scr': 'scifi>mask@0.5', 'wild': 0.4}),
 (65.60, M, 'late', 'low', {'scr': 'mask', 'wild': 0.3}),
 (67.40, M, 'late', 'screen', {'scr': 'mask', 'wild': 0.9, 'roll': -0.04}),
 (69.00, M, 'late', 'faces', {'scr': 'mask', 'wild': 0.5}),
 (70.60, M, 'late', 'screen', {'scr': 'mask', 'wild': 0.6, 'st': 3, **card('LIVE. UNCUT.', size=84)}),
 (72.40, 'station', '', 'wall', {'scr': 'mask', 'wild': 0.6, 'allmask': 1}),
 (73.80, M, 'late', 'screen', {'scr': 'can', 'wild': 0.5}),
 (75.40, M, 'late', 'side', {'scr': 'can', 'wild': 0.6}),
 (77.00, M, 'late', 'screen', {'scr': 'mask', 'wild': 1.0, 'roll': 0.06, 'st': 7}),
 (78.50, M, 'late', 'faces', {'scr': 'mask', 'wild': 0.8}),
 (79.65, 'city', '', 'santenna', {}),
 (81.80, 'city', '', 'sears', {}),
 (83.80, 'station', '', 'xmit', {'scr': 'mask', **card('1,450 FT UP', size=84)}),
 (85.60, 'station', '', 'xmitwin', {'scr': 'mask'}),
 (87.60, M, 'late', 'screen', {'scr': 'mask', 'wild': 1.2, 'st': 9}),
 (90.45, M, 'late', 'screen', {'scr': 'static'}),
 (91.80, M, 'late', 'tv', {'scr': 'static>scifi@0.3'}),
 (93.20, M, 'late', 'wide', {'scr': 'scifi'}),
 # how
 (94.55, 'city', '', 'roof', {}),
 (95.75, 'city', '', 'dish', {'beam': 'h', 'beamAt': 0.5, **card('"CAPTURE EFFECT"', size=74)}),
 (97.70, 'city', '', 'beam', {'beam': 'h'}),
 (99.30, 'city', '', 'street', {'beam': 'h'}),
 (101.30, 'city', '', 'antenna', {'beam': 'h'}),
 (103.80, 'city', '', 'figure', {'beam': 'h', **card('IDENTITY UNKNOWN', size=72)}),
 (105.80, 'city', '', 'dish', {'beam': 'h'}),
 (107.65, 'city', '', 'los', {'beam': 'hs'}),
 (109.60, 'city', '', 'hancock', {'beam': 'h'}),
 # investigation
 (111.40, 'case', '', 'file', {'stamp': 1.6, 'exposure': 0.55}),
 (113.90, 'case', '', 'penalty', {'exposure': 0.45}),
 (116.00, 'case', '', 'photo', {}),
 (117.85, 'case', '', 'board', {}),
 (119.60, 'case', '', 'photo', {}),
 (120.80, 'case', '', 'emp', {}),
 (122.80, 'case', '', 'hack', {}),
 (125.30, 'case', '', 'board', {}),
 (126.75, 'city', '', 'empty', {}),
 (128.05, 'case', '', 'cal', {'yr': [1987, 1992], 'stamp': 2.5, 'flipEnd': 1.8, 'exposure': 0.5}),
 (131.25, 'case', '', 'confess', {'stamp': 3.6, 'exposure': 0.45}),
 (133.60, 'case', '', 'board', {}),
 (135.85, M, 'empty', 'wide', {'scr': 'static', **card('NO ONE HAS EVER', 'BEEN IDENTIFIED', size=64)}),
 (137.15, M, 'empty', 'tv', {'scr': 'static'}),
 (139.00, 'city', '', 'empty', {'nodish': True}),
 (141.15, M, 'empty', 'window', {'scr': 'static'}),
 (143.10, M, 'empty', 'screen', {'scr': 'static>mask@0.7', 'wild': 0.4}),
 (145.20, M, 'empty', 'screen', {'scr': 'mask', 'wild': 0.2, 'st': 4}),
 (146.70, M, 'empty', 'screen', {'scr': 'mask', 'wild': 0.6, 'st': 11, **card('↓ YOUR THEORY', size=88)}),
]
out = []
for i, (t0, mod, var, cam, ex) in enumerate(R):
    t1 = R[i + 1][0] if i + 1 < len(R) else END
    s = {'mod': mod, 'variant': var, 'cam': cam, 't0': round(t0, 3), 't1': round(t1, 3)}
    s.update(ex); out.append(s)
here = os.path.dirname(os.path.abspath(__file__))
json.dump(out, open(os.path.join(here, '../proj/www/shots.json'), 'w'), indent=0)
lens = [s['t1'] - s['t0'] for s in out]
print(len(out), 'shots, max', round(max(lens), 2), 'min', round(min(lens), 2))
