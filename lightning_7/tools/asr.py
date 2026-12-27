"""asr.py FILE [words.json]: real speech recognition of the FINISHED sound (voice + music + effects), free, on this machine. compares it with the script word by word and the caption times with what is heard.
 100 % = nobody misses a word. needs: python -m venv V; V/bin/pip install sherpa-onnx numpy; V/bin/python tools/asr.py out/hit_7_times_v2.mp4   (first run downloads the model, 480 MB, from the sherpa-onnx releases on GitHub to ASR_DIR)"""
import sys, os, json, re, subprocess, difflib, time, numpy as np
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = 'sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8'; R = os.environ.get('ASR_DIR', os.path.expanduser('~/.cache/asr')); d = f'{R}/{M}/'
NUM = {'7': 'seven', '8': 'eight', '22': 'twenty two', '27': 'twenty seven', '7th': 'seventh', '22nd': 'twenty second'}; T = 'twenty thirty forty fifty sixty seventy eighty ninety'.split(); U = 'one two three four five six seven eight nine'.split()
def num(t):
    if re.fullmatch(r'1[89]\d\d', t): a, b = int(t[2]), int(t[3]); return ('eighteen ' if t[1] == '8' else 'nineteen ') + (T[a - 2] + (' ' + U[b - 1] if b else '') if a > 1 else t[2:])
    return NUM.get(t, t)
def hear(f):
    import sherpa_onnx
    if not os.path.exists(d + 'tokens.txt'): os.makedirs(R, exist_ok=True); subprocess.run(f'curl -sL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/{M}.tar.bz2 | tar xj --no-same-owner -C {R}', shell=True, check=True)
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
    r = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d + 'encoder.int8.onnx', decoder=d + 'decoder.int8.onnx', joiner=d + 'joiner.int8.onnx', tokens=d + 'tokens.txt', num_threads=2, model_type='nemo_transducer'); s = r.create_stream(); s.accept_waveform(16000, x); r.decode_stream(s); W = []
    for a, t in zip(s.result.tokens, s.result.timestamps):
        if a.startswith((' ', '▁')) or not W: W.append(dict(text='', start=t, end=t))
        W[-1]['text'] += a.strip(' ▁'); W[-1]['end'] = t + .08
    return W
def tok(L):
    o = []
    for w in L: p = num(re.sub(r"[^a-z0-9'\- ]", '', w['text'].strip().lower().replace('’', "'")).strip("'")).replace('-', ' ').split(); k = (w['end'] - w['start']) / max(1, len(p)); o += [(q, w['start'] + i * k) for i, q in enumerate(p)]
    return o
if __name__ == '__main__':
    t0 = time.time(); H = hear(sys.argv[1]); print(' '.join(w['text'] for w in H)); a, b = tok(json.load(open(sys.argv[2] if len(sys.argv) > 2 else D + '/vo/words.json'))), tok(H); m = difflib.SequenceMatcher(None, [x[0] for x in a], [x[0] for x in b], autojunk=False); ok = 0; dt = []
    for op, i, j, k, l in m.get_opcodes():
        if op == 'equal': ok += j - i; dt += [b[k + q][1] - a[i + q][1] for q in range(j - i)]
        else: print(f'  {a[min(i, len(a) - 1)][1]:.2f} s {op}:', ' '.join(x[0] for x in a[i:j]), '->', ' '.join(x[0] for x in b[k:l]))
    dt = np.array(dt); print(f'script {len(a)} words, heard {len(b)}, same {ok} = {100 * ok / len(a):.1f} %; caption against voice: median {np.median(dt):+.3f} s, 95 % within {np.percentile(abs(dt), 95):.2f} s; {time.time() - t0:.0f} s')
