# Build proj/www/shots.json for the Gardner heist video from the tightened VO timeline (vo/vo.wav = 135.75 s).
# Each row: start, module, variant, cam, extra keys. A row ends where the next one starts. B rows = Higgsfield B-roll (file, offset).
# On-screen text = only words the narration does NOT say, placed at the top (y 0.10-0.20); the owner adds spoken captions mid-screen.
import json, os
END = 136.30
B = 'broll'
TOP = 0.12
def card(*lines, at=0.1, size=84, step=0.45): return {'card': {'lines': list(lines), 'y': TOP, 'at': at, 'size': size, 'step': step}}
def tag(t, s, at=0.15): return {'tag': {'t': t, 's': s, 'at': at, 'y': 0.1}}
def place(t, s, at=0.1): return {'place': {'t': t, 's': s, 'y': 0.17, 'at': at}}
R = [
 (0.00, 'room', 'night', 'hook', card("WORLD'S BIGGEST", 'ART THEFT', at=0.0, size=88, step=0.35)),
 (1.90, 'guard', '', 'crt', {}),
 (3.30, 'out', 'street', 'walkin', {}),
 (4.60, 'room', 'night', 'storm', {}),
 (6.50, 'room', 'day', 'emptyP', card('UNSOLVED SINCE 1990', size=76)),
 (8.50, 'out', 'court', 'court', place('BOSTON, MA', 'OPENED 1903')),
 (10.80, 'out', 'court', 'courtUp', {}),
 (12.70, 'room', 'day', 'dayW', {'exposure': 1.45}),
 (15.50, 'doc', '', 'will', tag('ISABELLA STEWART GARDNER', '1840 – 1924')),
 (17.60, 'room', 'day', 'empty', {}),
 (19.10, B, 'b1', '0.0', {}),
 (21.10, B, 'b1', '2.0', {}),
 (22.80, 'out', 'courtN', 'courtN', card('NIGHT SHIFT')),
 (25.40, 'guard', '', 'office', card('UNARMED')),
 (27.50, 'out', 'street', 'door', place('PALACE ROAD', 'SIDE ENTRANCE')),
 (29.70, 'guard', '', 'crt', {}),
 (32.79, 'out', 'street', 'door', {}),
 (35.40, 'guard', '', 'office', card('AGAINST PROTOCOL', at=0.3)),
 (37.30, 'guard', '', 'buzz', {}),
 (39.40, B, 'b2', '0.0', {}),
 (41.30, 'guard', '', 'crt', {}),
 (43.70, 'guard', '', 'step', {}),
 (45.20, 'guard', '', 'panic', card('PANIC BUTTON', at=0.3)),
 (48.45, 'doc', '', 'cuffs', {}),
 (49.80, 'guard', '', 'clock', {'clock': [27, 33]}),
 (51.70, 'out', 'base', 'base', {}),
 (54.40, 'room', 'night', 'wideN', {}),
 (56.20, 'room', 'night', 'walk', card('2ND FLOOR')),
 (58.40, 'guard', '', 'clock', {'clock': [34, 52]}),
 (59.90, 'room', 'night', 'storm', tag('1633', 'OIL ON CANVAS · 160 × 128 CM')),
 (61.80, 'room', 'night', 'cut', {}),
 (63.60, B, 'b3', '0.5', {}),
 (65.00, 'room', 'night', 'lady', {'gone': True, **tag('1633', 'ALSO CUT FROM ITS FRAME')}),
 (66.90, 'room', 'night', 'concertC', tag('c. 1665', 'OIL ON CANVAS · 72 × 65 CM')),
 (69.00, 'room', 'night', 'concert', {}),
 (70.80, 'room', 'night', 'concertC', {'big': {'t': '$250,000,000', 'count': [0, 250000000, 0.3, 1.6], 'pre': '$', 's': 'ESTIMATED VALUE', 'y': 0.15, 'size': 110, 'at': 0.2}}),
 (73.70, 'room', 'blue', 'manet', {'gone': True, **tag('CHEZ TORTONI', 'ÉDOUARD MANET · c. 1878')}),
 (74.70, 'room', 'day', 'empty', card('5 WORKS ON PAPER', size=80)),
 (76.20, 'doc', '', 'gu', tag('GU', 'SHANG DYNASTY · c. 1200 BC')),
 (77.70, 'doc', '', 'eagle', card("NAPOLEON'S", 'IMPERIAL GUARD', at=0.3, size=80)),
 (80.50, 'room', 'night', 'wideN', {}),
 (82.30, 'room', 'night', 'selfLeft', card('WHY?', at=0.6)),
 (84.40, 'room', 'night', 'selfLeft2', {}),
 (86.10, 'room', 'blue', 'blueroom', {}),
 (87.70, 'room', 'blue', 'sensor', card('0 MOTION RECORDED', at=0.4, size=76)),
 (90.30, B, 'b4', '0.5', {}),
 (91.90, 'guard', '', 'clock', {'clock': [103, 105]}),
 (93.60, B, 'b1', '1.4', {}),
 (95.60, B, 'b2', '1.9', {}),
 (97.60, 'out', 'base', 'baseM', {}),
 (100.50, 'doc', '', 'news', {}),
 (102.20, 'room', 'day', 'emptyW', {}),
 (104.20, 'doc', '', 'file', {}),
 (106.90, 'doc', '', 'reward', {}),
 (109.40, 'room', 'day', 'emptyP', card('NEVER CLAIMED', at=0.3)),
 (112.00, 'doc', '', 'file', card('23 YEARS LATER', at=0.1)),
 (114.20, 'out', 'street', 'walkin', {}),
 (115.60, 'doc', '', 'suspects', {'st': 1.6}),
 (118.80, 'room', 'day', 'empty', card('0 ARRESTS')),
 (120.20, 'room', 'day', 'emptyP', {}),
 (122.06, 'doc', '', 'will', {}),
 (124.00, 'room', 'day', 'emptyW', {}),
 (125.80, 'room', 'day', 'empty', {}),
 (127.20, 'out', 'courtN', 'courtN', {}),
 (129.90, 'out', 'base', 'base', {}),
 (131.00, B, 'b3', '2.6', {}),
 (131.85, 'room', 'secret', 'secret', card('?', at=0.5, size=120)),
 (134.00, 'room', 'night', 'concertC', card('↓ YOUR THEORY', at=0.1)),
]
out = []
for i, (t0, mod, var, cam, ex) in enumerate(R):
    t1 = R[i + 1][0] if i + 1 < len(R) else END
    s = {'mod': mod, 'variant': var, 'cam': cam, 't0': round(t0, 3), 't1': round(t1, 3)}
    if mod == B: s = {'mod': B, 'file': var, 'off': float(cam), 't0': s['t0'], 't1': s['t1']}
    s.update(ex); out.append(s)
here = os.path.dirname(os.path.abspath(__file__))
json.dump(out, open(os.path.join(here, '../proj/www/shots.json'), 'w'), indent=0)
lens = [s['t1'] - s['t0'] for s in out]
br = [(s['t1'] - s['t0'], s['off'] + s['t1'] - s['t0']) for s in out if s['mod'] == B]
print(len(out), 'shots, max', round(max(lens), 2), 'min', round(min(lens), 2), '| broll max', round(max(b[0] for b in br), 2), 'end-in-clip max', round(max(b[1] for b in br), 2))
