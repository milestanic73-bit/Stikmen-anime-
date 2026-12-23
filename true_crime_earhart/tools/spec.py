# Build proj/www/shots.json for the Amelia Earhart video (vo/vo.wav ~79.5 s).
# Row: start, module, variant, cam, extras. A row ends where the next starts. No shot longer than 1.5 s.
# Spoken words are burnt in mid-screen by engine.html (words.json). Cards at the top = facts NOT spoken.
import json, os
END = 79.95
TOP = 0.11
def card(*lines, at=0.1, size=80, step=0.4): return {'card': {'lines': list(lines), 'y': TOP, 'at': at, 'size': size, 'step': step}}
def place(t, s, at=0.1): return {'place': {'t': t, 's': s, 'y': 0.13, 'at': at}}
def name(at=0.0, out=99, size=190, flash=True): return {'name': {'lines': ['AMELIA', 'EARHART'], 'at': at, 'out': out, 'size': size, 'y': 0.4, 'flash': flash, 'step': 0.14}}
D, S, C, MP, SH = 'air', 'air', 'cockpit', 'map', 'ship'
R = [
 (0.00, 'air', 'dawn', 'hero', {**name(0.0, 1.0), 'capFrom': 1.12}),
 (1.15, C, '', 'amelia', {'sun': 1.2}),
 (2.05, 'air', 'dawn', 'beauty', {}),
 (3.05, 'air', 'dawn', 'sunrise', card('JULY 2, 1937', at=0.05, size=86)),
 (4.15, 'air', 'dawn', 'below', {}),
 (5.35, C, '', 'wide', {'micUp': 1}),
 (6.30, C, '', 'radio', {'tune': 1}),
 (7.30, SH, 'radio', 'speaker', {'talk': 1}),
 (8.60, C, '', 'window', {}),
 (9.95, C, '', 'fuel', {'fuel': 0.2, 'drain': 0.1}),
 (11.10, SH, 'radio', 'dial', {'sig': 0.6, 'sig2': 0.0}),
 (12.20, 'air', 'dawn', 'vanish', {}),
 (13.25, MP, 'table', 'atlantic', {'atl': 1, **card('1932', at=0.05, size=90)}),
 (14.55, MP, 'papers', 'paper1', {}),
 (16.05, MP, 'globe', 'globe', {'k0': 0.0, 'k1': 0.45, 'rot0': 1.2, 'spin': 0.9}),
 (17.45, MP, 'globe', 'globe2', {'k0': 0.45, 'k1': 0.82, 'rot0': 3.0, 'spin': 0.8}),
 (18.75, MP, 'globe', 'globe', {'k0': 0.82, 'k1': 1.0, 'rot0': 4.6, 'spin': 0.9}),
 (19.70, 'air', 'dawn', 'side', card('LOCKHEED ELECTRA 10E', at=0.05, size=70)),
 (20.80, 'air', 'dawn', 'prop', {}),
 (21.50, C, '', 'noonan', {}),
 (22.45, C, '', 'chart', {}),
 (23.30, MP, 'table', 'route', {'route': [0.0, 0.7]}),
 (24.55, MP, 'table', 'route2', {'route': [0.7, 1.0]}),
 (25.05, MP, 'table', 'remain', {'done': 1, 'remain': 1, **card('LAE, NEW GUINEA', at=0.1, size=70)}),
 (26.35, 'air', 'sea', 'ocean', {}),
 (27.45, MP, 'table', 'leg', {'leg': 1, 'done': 1, **card('LAE → HOWLAND', '2,556 MILES', at=0.05, size=72)}),
 (28.90, 'air', 'sea', 'pov', {}),
 (29.70, SH, 'sea', 'island', place('HOWLAND ISLAND', 'CENTRAL PACIFIC')),
 (30.85, SH, 'sea', 'speck', {}),
 (31.85, SH, 'sea', 'beach', {}),
 (32.75, SH, 'sea', 'beach2', {}),
 (33.60, C, '', 'window', {**card('NO RADAR.', 'NO SATELLITES.', at=0.05, size=70, step=0.3)}),
 (34.75, 'air', 'sea', 'search1', card('YES OR NO? ↓', at=0.3, size=96)),
 (35.60, C, '', 'window', card('YES OR NO? ↓', at=0.0, size=96)),
 (36.45, SH, 'sea', 'ship', card('USCG ITASCA', at=0.1, size=76)),
 (37.80, SH, 'radio', 'radio', {}),
 (38.85, SH, 'radio', 'dial', {'sig': 0.15, 'sig2': 0.55}),
 (39.85, SH, 'radio', 'operator', {}),
 (40.85, SH, 'radio', 'dial', {'sig': 0.55, 'sig2': 0.95}),
 (41.55, SH, 'radio', 'speaker', {'talk': 1}),
 (42.50, C, '', 'amelia', {'shake': 1}),
 (43.45, C, '', 'radio', {'tune': 1.5}),
 (44.20, SH, 'radio', 'clock', {'clock': [8, 43], 'sec': 2, **card('LAST CONTACT', at=0.1, size=80)}),
 (45.00, SH, 'radio', 'log', {}),
 (45.75, C, '', 'amelia', {'micUp': 1, 'shake': 1.5}),
 (46.75, SH, 'radio', 'speaker', {'talk': 1}),
 (47.45, MP, 'table', 'line', {'lop': 1}),
 (48.90, 'air', 'sea', 'search1', {'bank': 0.12}),
 (50.25, MP, 'table', 'line2', {'lop': 2}),
 (51.75, SH, 'radio', 'dial', {'sig': 0.5, 'sig2': 0.0}),
 (52.70, 'air', 'sea', 'empty', {}),
 (53.70, 'air', 'sea', 'navy', card('JULY 2 – 19, 1937', at=0.1, size=76)),
 (54.95, MP, 'table', 'grid', {'grid': 1}),
 (56.10, 'air', 'sea', 'navy2', {}),
 (57.55, 'air', 'sea', 'waves', {}),
 (58.60, SH, 'sea', 'beach2', {}),
 (59.50, MP, 'papers', 'lost', card('DECLARED DEAD: 1939', at=0.15, size=74)),
 (60.60, MP, 'table', 'remain', {'qm': 1, 'done': 1}),
 (61.65, C, '', 'fuel', {'fuel': 0.05, 'drain': 0.05}),
 (62.80, 'air', 'sea', 'empty', {}),
 (64.05, SH, 'atoll', 'atoll', place('NIKUMARORO ISLAND', '400 MILES FROM HOWLAND')),
 (65.40, SH, 'atoll', 'palms', {}),
 (66.85, SH, 'atoll', 'box', {}),
 (68.00, MP, 'papers', 'bones', {}),
 (69.50, MP, 'papers', 'japanp', {}),
 (70.80, MP, 'table', 'japan', {'qm': 1, 'done': 1, **card('SAIPAN?', at=0.2, size=86)}),
 (72.30, 'air', 'sunset', 'sunset', {}),
 (73.30, 'air', 'under', 'deep', {}),
 (74.60, 'air', 'under', 'deep2', {}),
 (75.80, C, '', 'amelia', {'sun': 1.2, **card('↓ YOUR THEORY', at=0.1, size=90)}),
 (76.60, 'air', 'dawn', 'below', card('↓ YOUR THEORY', at=0.0, size=90)),
 (77.35, 'air', 'dawn', 'hero2', {**name(0.0, 1.1, size=170, flash=False), 'capFrom': 1.1}),
 (78.50, 'air', 'dawn', 'vanish', card('↓ TELL ME BELOW', at=0.05, size=86)),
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
bad = [(s['t0'], round(s['t1'] - s['t0'], 2)) for s in out if s['t1'] - s['t0'] > 1.51]
if bad: print('TOO LONG', bad)
