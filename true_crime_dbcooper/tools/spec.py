# Build proj/www/shots.json for the D.B. Cooper video (vo/vo.wav = 67.96 s).
# Row: start, module, variant, cam, extras. A row ends where the next starts.
# Spoken words are burnt in mid-screen by engine.html (words.json). Cards at the top = facts NOT spoken.
import json, os
END = 68.60
TOP = 0.11
def card(*lines, at=0.1, size=80, step=0.4): return {'card': {'lines': list(lines), 'y': TOP, 'at': at, 'size': size, 'step': step}}
def place(t, s, at=0.1): return {'place': {'t': t, 's': s, 'y': 0.13, 'at': at}}
A = 'sky'
R = [
 (0.00, A, 'air', 'hook', {'fig': 'hook', **card('HE JUMPED.', 'NEVER FOUND.', at=0.0, size=104, step=0.5)}),
 (2.40, A, 'air', 'step', {'fig': 'step'}),
 (4.35, A, 'air', 'storm', {'flash': [0.45, 1.1]}),
 (6.05, 'case', '', 'cash', {}),
 (8.30, A, 'forest', 'canopy', {'flash': [0.2, 0.9, 1.4], 'exposure': 1.6, **card('STILL UNSOLVED')}),
 (9.95, 'cabin', 'airport', 'board', place('PORTLAND AIRPORT', 'NOV. 24, 1971')),
 (12.00, 'cabin', 'airport', 'counter', {}),
 (13.40, 'cabin', 'airport', 'ticket', {'exposure': 0.3}),
 (15.05, 'cabin', '', 'cooper', {'exposure': 1.1}),
 (16.70, 'cabin', '', 'drink', {'flash': [0.5]}),
 (17.80, 'cabin', '', 'aisle', card('FLIGHT 305', 'BOEING 727', size=72)),
 (19.30, 'cabin', '', 'note', {'exposure': 1.0}),
 (21.00, 'cabin', '', 'cooper2', {}),
 (22.80, 'cabin', '', 'notecu', {}),
 (24.80, 'cabin', '', 'case', {}),
 (26.15, 'cabin', '', 'casecu', {}),
 (27.95, 'case', '', 'demand', {}),
 (29.60, 'case', '', 'cash2', {}),
 (31.20, A, 'ground', 'chutes', {}),
 (32.30, A, 'ground', 'truck', place('SEATTLE', 'TACOMA AIRPORT')),
 (34.70, 'case', '', 'cash', {}),
 (35.75, A, 'ground', 'walk', {}),
 (37.20, 'cabin', '', 'empty', {'empty': 1}),
 (38.25, A, 'ground', 'takeoff', {}),
 (39.85, A, 'air', 'low', {'stairs': 0, **card('UNDER 10,000 FT', size=76)}),
 (41.10, A, 'air', 'storm', {'stairs': 0, 'flash': [0.6]}),
 (42.05, A, 'forest', 'flyover', {'flash': [1.2], **card('8:13 PM', size=84)}),
 (44.35, A, 'air', 'stairs', {}),
 (45.75, A, 'air', 'step', {'fig': 'step'}),
 (46.85, A, 'air', 'fall', {'fig': 'fall', 'exposure': 1.3, 'flash': [0.15, 0.7]}),
 (47.85, A, 'dawn', 'search', card('CASE NAME: NORJAK', size=72)),
 (49.75, 'case', '', 'file', {'stamp': 0.3}),
 (50.40, A, 'dawn', 'clearing', {'exposure': 1.7}),
 (51.10, A, 'dawn', 'floor', {}),
 (52.30, 'case', '', 'cal', {'yr': [1971, 1980], 'flipEnd': 1.2}),
 (53.80, 'river', '', 'wide', place('COLUMBIA RIVER', 'FEBRUARY 1980')),
 (55.75, 'river', '', 'dig', {}),
 (58.65, 'river', '', 'macro', {}),
 (59.65, 'case', '', 'serial', {}),
 (61.25, A, 'forest', 'dark', {'flash': [0.3]}),
 (62.25, 'cabin', '', 'cooper2', card('IDENTITY UNKNOWN', size=76)),
 (63.10, 'case', '', 'closed', {'stamp': 1.6, **card('ONLY UNSOLVED', 'U.S. HIJACKING', size=76)}),
 (65.90, A, 'dawn', 'walkaway', {}),
 (67.15, A, 'forest', 'canopy', {'flash': [0.1, 0.8], 'exposure': 1.6, **card('↓ YOUR THEORY', size=88, at=0.05)}),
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
