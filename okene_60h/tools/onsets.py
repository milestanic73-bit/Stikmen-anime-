"""onsets.py: captions must light up with the first sound of a word, not with its first vowel. forced alignment of the script with vo/vo.wav (pocketsphinx, any python that has it), then the first moment with real sound between the aligned start and the old one.
 python3 tools/onsets.py [alignment.json]   changes "start" in vo/words.json, the old value stays in "s0" """
import json, re, sys, os, subprocess, numpy as np
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = json.load(open(D + '/vo/words.json')); SR = 16000
A = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', D + '/vo/vo.wav', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16)
X = {'okene': 'OW K EH N EY', 'harrison': 'HH EH R IH S AH N', 'tugboat': 'T AH G B OW T', 'boxers': 'B AA K S ER Z', 'offshore': 'AO F SH AO R', 'decompression': 'D IY K AH M P R EH SH AH N', 'creeping': 'K R IY P IH NG'}
cl = lambda t: re.sub(r"[^a-z' ]", '', t.lower().replace('-', ' ')).strip()
def align():
    from pocketsphinx import Decoder
    d = Decoder(lm=None, samprate=SR, loglevel='FATAL', beam=1e-120, wbeam=1e-120, pbeam=1e-120)
    for q in W: [d.add_word(t, X[t], True) for t in cl(q['text']).split() if d.lookup_word(t) is None]
    d.set_align_text(' '.join(cl(q['text']) for q in W)); d.start_utt(); d.process_raw(A.tobytes(), full_utt=True); d.end_utt(); s = [x.start_frame / 100 for x in d.seg() if x.word[0] not in '<[(']; o = []; i = 0
    for q in W: o.append(s[i]); i += len(cl(q['text']).split())
    assert i == len(s); return o
P = [q[1] for q in json.load(open(sys.argv[1]))] if len(sys.argv) > 1 else align(); x = A / 32768.; h = int(.005 * SR); r = 10 * np.log10(np.convolve(x ** 2, np.ones(2 * h) / (2 * h), 'same')[::h] + 1e-9); mv = []
for i, (q, p) in enumerate(zip(W, P)):
    s0 = q.setdefault('s0', q['start']); lo = max(p, s0 - .24, W[i - 1]['start'] + .05 if i else 0.);   # after a pause the aligned start lies in the silence
    k = r[int(s0 / .005):int(max(q['end'], s0 + .06) / .005) + 1].max() - 27; n = s0
    if lo < s0: n = next((j * .005 for j in range(int(lo / .005), int(s0 / .005)) if r[j:j + 3].min() > k), s0)
    q['start'] = round(n, 3); mv.append(n - s0)
json.dump(W, open(D + '/vo/words.json', 'w'), indent=0); mv = np.array(mv); print(len(W), 'words, moved by', mv.mean().round(3), 'on average, most', mv.min().round(3), 'order ok', all(a['start'] < b['start'] for a, b in zip(W, W[1:])), 'ends ok', all(q['end'] > q['start'] + .03 for q in W))
