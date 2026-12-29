"""asr.py FILM/vo/n1.mp3 ...: free speech recognition on this machine -> n1.wav (44.1 kHz mono) + n1_asr.json (word, start, end). The end of a word is where its sound really dies away"""
import json, os, subprocess, sys, numpy as np
A = os.environ.get('ASR', '/tmp/claude-0/s/807067845185/scratchpad/asr_local.py')
for p in sys.argv[1:]:
    b = p[:-4]; subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', p, '-ac', '1', '-ar', '44100', '-c:a', 'pcm_s16le', b + '.wav'], check=True); subprocess.run([sys.executable, A, p, b + '_asr.json'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); W = json.load(open(b + '_asr.json'))
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); e = 20 * np.log10(np.sqrt((x[:len(x) // 160 * 160].reshape(-1, 160) ** 2).mean(1)) + 1e-6)
    for w, n in zip(W, W[1:] + [None]):
        j = min(len(e), int((n['start'] - .02) * 100) if n else len(e)); i = max(int(w['start'] * 100) + 8, int(w['end'] * 100) - 6); k = i
        for q in range(i, j):   # on through the sound of the word, over gaps up to 60 ms
            if e[q] > -42: k = q + 1
            elif q - k > 6: break
        w['end'] = round(max(k / 100, w['start'] + .06), 3); w['start'] = round(w['start'], 3)
    json.dump(W, open(b + '_asr.json', 'w')); s = [round(b_['start'] - a['end'], 2) for a, b_ in zip(W, W[1:])]; print(p, f'{len(x) / 16000:.2f} s', len(W), 'words, spoken', round(sum(w['end'] - w['start'] for w in W), 2)); print('  ', ' '.join(w['text'] + (f"[{g}]" if g > .22 else '') for w, g in zip(W, s + [0])))
