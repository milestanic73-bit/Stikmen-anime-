import json
S = json.load(open('/home/claude/vo/sents.json'))
END = 532.129
st = [s['t0'] for s in S]

def sh(mod, cam, w=1, **kw):
    d = dict(mod=mod, cam=cam, w=w); d.update(kw); return d

# (first sentence index of the group, [sub-shots split by weight])
SPEC = [
 (0,  [sh('arena','intro', variant='')]),
 (1,  [sh('airport','walk',3.2), sh('clouds','away',1.6)]),
 (2,  [sh('fbi','poster',3.4), sh('fbi','wall',2.6)]),
 (3,  [sh('street','walk', label=dict(t='RUJA IGNATOVA', s='GEBOREN IN BULGARIEN, 1980', y=0.30))]),
 (4,  [sh('map','pan', p=dict(mode='bg_de'))]),
 (5,  [sh('campus','campus', place=dict(t='OXFORD', s='ENGLAND'))]),
 (6,  [sh('doc','push', p=dict(doc='diploma'))]),
 (7,  [sh('city','est', variant='mckinsey', w=1.2), sh('room','meeting', variant='office', w=1.5, label=dict(t='McKINSEY', s='UNTERNEHMENSBERATUNG', y=0.28))]),
 (8,  [sh('doc','slide', p=dict(doc='degrees'))]),
 (9,  [sh('city','est', variant='sofia', w=3, place=dict(t='SOFIA, BULGARIEN', s='2014')), sh('arena','logo', variant='sofia', w=2.9)]),
 (10, [sh('screen','logo', p=dict(ui='onecoin_logo', dev='wall'))]),
 (11, [sh('arena','greenwood', variant='sofia', label=dict(t='SEBASTIAN GREENWOOD', s='STAR DES NETWORK-MARKETINGS', y=0.27))]),
 (12, [sh('network','one')]),
 (14, [sh('network','grow')]),
 (15, [sh('network','top', big=dict(t='5 %', s='VON JEDEM VERKAUF', y=0.2, at=0.6))]),
 (16, [sh('screen','packages', p=dict(ui='packages', dev='monitor'))]),
 (17, [sh('screen','chart_wide', p=dict(ui='chart', dev='monitor', c0=0.0, c1=0.12))]),
 (18, [sh('screen','chart', p=dict(ui='chart', dev='monitor', c0=0.12, c1=1.0))]),
 (20, [sh('arena','exterior', place=dict(t='WEMBLEY ARENA, LONDON', s='JUNI 2016'))]),
 (21, [sh('arena','dark')]),
 (22, [sh('arena','walkon',3.0), sh('arena','face',2.6), sh('arena','mid',2.8)]),
 (23, [sh('arena','face2', label=dict(t='DIE KRYPTO-KÖNIGIN', s='SO NANNTE MAN SIE', y=0.26))]),
 (24, [sh('arena','talk', big=dict(t='BITCOIN-KILLER', y=0.2, at=2.2, size=96))]),
 (25, [sh('arena','shout')]),
 (26, [sh('arena','jump')]),
 (27, [sh('map','pan', p=dict(mode='uk'), big=dict(t='', count=[0, 30, 0.6, 4.0], suf=' MIO. €', pre='≈ ', y=0.2, s='AUS GROSSBRITANNIEN'))]),
 (28, [sh('screen','degrees', p=dict(ui='presentation', dev='monitor'), w=1), sh('doc','push', p=dict(doc='forbes'), w=1.1)]),
 (29, [sh('doc','close', p=dict(doc='forbes'))]),
 (30, [sh('doc','tear', p=dict(doc='forbes_tear'))]),
 (31, [sh('arena','talk2')]),
 (32, [sh('arena','wide', variant='dubai', place=dict(t='DUBAI', s=''), w=1), sh('arena','wide2', variant='macau', place=dict(t='MACAU', s=''), w=1), sh('arena','wide', variant='singapore', place=dict(t='SINGAPUR', s=''), w=1)]),
 (33, [sh('arena','igor', variant='dubai', w=1.2, label=dict(t='IGOR ALBERTS', s='VERKÄUFER AUS DEN NIEDERLANDEN', y=0.1)), sh('room','phone', variant='office', w=1), sh('room','team', variant='office', w=1)]),
 (34, [sh('room','money', variant='office', big=dict(t='', count=[0, 1000000, 0.3, 2.8], suf=' €', y=0.2, s='PRO MONAT'))]),
 (35, [sh('screen','calc', p=dict(ui='calc', dev='phone'))]),
 (37, [sh('sea','villa', variant='villa', w=1), sh('sea','yacht', variant='yacht', w=1.1)]),
 (38, [sh('vault','door', variant='vault')]),
 (39, [sh('city','est', variant='norway', place=dict(t='NORWEGEN', s='OKTOBER 2016'))]),
 (40, [sh('room','laptop', variant='cabin', label=dict(t='BJØRN BJERCKE', s='BLOCKCHAIN-EXPERTE', y=0.27))]),
 (41, [sh('screen','offer', p=dict(ui='joboffer', dev='laptop'))]),
 (42, [sh('room','call', variant='cabin')]),
 (43, [sh('screen','chat', p=dict(ui='noblockchain', dev='phone'))]),
 (45, [sh('vault','open', variant='vault')]),
 (47, [sh('vault','logo', variant='vault')]),
 (48, [sh('room','close', variant='cabin')]),
 (49, [sh('screen','typing', p=dict(ui='typing', dev='monitor'))]),
 (50, [sh('vault','servers', variant='servers')]),
 (51, [sh('vault','servers2', variant='servers')]),
 (52, [sh('screen','email', p=dict(ui='email_fake', dev='monitor'))]),
 (53, [sh('doc','push', p=dict(doc='indictment'))]),
 (54, [sh('doc','highlight', p=dict(doc='indictment'))]),
 (56, [sh('city','est', variant='glasgow', w=1, place=dict(t='GLASGOW', s='SCHOTTLAND')), sh('room','sofa', variant='living', w=1.4, label=dict(t='JEN McADAM', s='GLASGOW', y=0.27))]),
 (57, [sh('screen','jen_video', p=dict(ui='jen_video', dev='laptop'))]),
 (59, [sh('screen','balance', p=dict(ui='jen_balance', dev='laptop'))]),
 (62, [sh('room','family', variant='living')]),
 (63, [sh('room','photo', variant='living')]),
 (64, [sh('screen','jen_chat', p=dict(ui='jen_chat', dev='laptop'))]),
 (66, [sh('room','fall', variant='living')]),
 (67, [sh('uganda','goats', place=dict(t='UGANDA', s=''))]),
 (68, [sh('uganda','mother')]),
 (69, [sh('uganda','alone')]),
 (70, [sh('screen','groups', p=dict(ui='groups', dev='phone'))]),
 (73, [sh('map','globe', p=dict(mode='world'), big=dict(t='', count=[0, 3.5, 0.3, 3.5], dec=1, suf=' MIO.', y=0.2, s='MENSCHEN WELTWEIT'))]),
 (75, [sh('screen','crack', p=dict(ui='glitch', dev='monitor'), place=dict(t='2017', s=''))]),
 (76, [sh('screen','postponed', p=dict(ui='postponed', dev='phone'))]),
 (78, [sh('arena','wide', variant='lisbon', place=dict(t='LISSABON', s='OKTOBER 2017'))]),
 (79, [sh('arena','emptymic', variant='lisbon')]),
 (82, [sh('screen','ringing', p=dict(ui='ringing', dev='phone'))]),
 (83, [sh('room','empty', variant='office')]),
 (84, [sh('city','est', variant='ny', w=1, place=dict(t='NEW YORK', s='12. OKTOBER 2017')), sh('doc','push', p=dict(doc='sealed'), w=1.4)]),
 (88, [sh('room','window', variant='apartment')]),
 (89, [sh('doc','push', p=dict(doc='passport'))]),
 (90, [sh('plane','seat', w=1.4, place=dict(t='SOFIA → ATHEN', s='25. OKTOBER 2017')), sh('airport','land', variant='athens', w=1)]),
 (93, [sh('screen','logo2', p=dict(ui='onecoin_logo', dev='wall'))]),
 (94, [sh('city','est', variant='vegas', place=dict(t='LAS VEGAS', s=''))]),
 (95, [sh('arena','konstantin', variant='vegas', label=dict(t='KONSTANTIN IGNATOV', s='RUJAS JÜNGERER BRUDER', y=0.27))]),
 (96, [sh('arena','konstantin2', variant='vegas', big=dict(t='„VERLASST SOFORT', s='DIESEN RAUM.“', y=0.2, at=1.6, size=78, color='#ffffff'))]),
 (98, [sh('airport','arrest', variant='lax', place=dict(t='LOS ANGELES', s='FLUGHAFEN'))]),
 (99, [sh('room','interro', variant='interro')]),
 (100, [sh('court','wide', place=dict(t='NEW YORK', s='GERICHTSSAAL'))]),
 (101, [sh('court','scott', label=dict(t='MARK SCOTT', s='ANWALT', y=0.27))]),
 (102, [sh('court','scott2', big=dict(t='50 MIO. MIT 50', y=0.2, at=1.2, size=90))]),
 (103, [sh('map','pan', p=dict(mode='money'), big=dict(t='', count=[0, 400, 0.6, 6.0], suf=' MIO. $', pre='≈ ', y=0.2))]),
 (104, [sh('sea','luxury', variant='luxury')]),
 (105, [sh('court','jury', w=1), sh('court','verdict', w=0.6, big=dict(t='10 JAHRE', s='GEFÄNGNIS', y=0.22, size=130, color='#ff5a4a'))]),
 (107, [sh('sea','thai', variant='thai', place=dict(t='THAILAND', s=''))]),
 (108, [sh('court','greenwood', big=dict(t='', count=[0, 300, 0.3, 3.2], suf=' MIO. $', pre='> ', y=0.2, s='VERDIENT'), w=1.2), sh('court','verdict', w=0.8, big=dict(t='20 JAHRE', s='GEFÄNGNIS', y=0.22, size=130, color='#ff5a4a', at=1.0))]),
 (111, [sh('street','prison', variant='prison')]),
 (112, [sh('fbi','lineup')]),
 (113, [sh('fbi','wanted', place=dict(t='FBI TEN MOST WANTED', s='2022'))]),
 (115, [sh('fbi','reward', big=dict(t='', count=[0, 5, 0.3, 2.5], suf=' MIO. $', pre='BIS ZU ', y=0.2, s='BELOHNUNG'))]),
 (116, [sh('street','guards', variant='night', w=1), sh('fbi','morph', w=1)]),
 (117, [sh('city','est', variant='athens', place=dict(t='ATHEN', s='GRIECHENLAND', y=0.16))]),
 (118, [sh('map','pan', p=dict(mode='rumors'))]),
 (119, [sh('arena','pageant', variant='pageant', place=dict(t='BUKAREST', s='RUMÄNIEN'))]),
 (120, [sh('doc','push', p=dict(doc='police'), place=dict(t='2023', s=''))]),
 (121, [sh('sea','night', variant='night', w=1.2), sh('sea','night2', variant='night', w=1)]),
 (122, [sh('doc','bottle', p=dict(doc='bottle'))]),
 (123, [sh('sea','empty', variant='night')]),
 (125, [sh('street','mist', variant='mist')]),
 (126, [sh('room','investigator', variant='office')]),
 (128, [sh('screen','balances', p=dict(ui='balances', dev='wall'))]),
 (129, [sh('fbi','final')]),
 (130, [sh('fbi','final2', big=dict(t='46', s='JAHRE ALT – IRGENDWO', y=0.2, size=150, color='#ffffff'))]),
]

shots = []
for gi, (si, subs) in enumerate(SPEC):
    t0 = 0.0 if gi == 0 else st[si]
    t1 = st[SPEC[gi + 1][0]] if gi + 1 < len(SPEC) else END
    W = sum(s['w'] for s in subs)
    a = t0
    for k, s in enumerate(subs):
        b = t1 if k == len(subs) - 1 else a + (t1 - a) * 0 + (t1 - t0) * s['w'] / W
        d = {kk: vv for kk, vv in s.items() if kk != 'w'}
        d['t0'] = round(a, 3); d['t1'] = round(b, 3); d['sent'] = si
        d.setdefault('variant', '')
        d.setdefault('p', {})
        shots.append(d); a = b
# quantize to frames
for s in shots:
    s['t0'] = round(round(s['t0'] * 30) / 30, 4); s['t1'] = round(round(s['t1'] * 30) / 30, 4)
json.dump(shots, open('/home/claude/proj/www/shots.json', 'w'), ensure_ascii=False, indent=0)
mods = {}
for s in shots: mods.setdefault(s['mod'], set()).add(s['cam'])
print(len(shots), 'shots; avg', round(END / len(shots), 2))
for m, c in mods.items(): print(m, sorted(c))
