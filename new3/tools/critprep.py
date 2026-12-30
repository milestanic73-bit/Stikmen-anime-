"""critprep.py FILM VIDEO DIR [names]: material for the critic: every frame (540x960) as DIR/f/0000.jpg ..., one sheet per named shot (every 2nd frame, numbers on them), half-second sheets half_1.jpg ..."""
import sys, os, subprocess, glob
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ThreadPoolExecutor as TP
sys.path.insert(0, '/home/user/stikmen-anime-/new3/tools'); import film
F, V, D = sys.argv[1:4]; N = sys.argv[4].split(',') if len(sys.argv) > 4 and sys.argv[4] else []; os.makedirs(D + '/f', exist_ok=True); P = film.load(F)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '3', '-i', V, '-vf', 'scale=540:960:flags=area', '-start_number', '0', '-q:v', '3', D + '/f/%04d.jpg'], check=True)
n = len(glob.glob(D + '/f/*.jpg')); fo = ImageFont.load_default(20)
def sheet(fr, out, w=270, cols=8):
    h = w * 16 // 9; r = -(-len(fr) // cols); o = Image.new('RGB', (cols * (w + 3), r * (h + 3)))
    for i, q in enumerate(fr):
        a = Image.open(f'{D}/f/{q:04d}.jpg').resize((w, h), 1); d = ImageDraw.Draw(a); d.text((5, 3), str(q), fill=(0, 255, 0), font=fo, stroke_width=2, stroke_fill=(0, 0, 0)); o.paste(a, ((i % cols) * (w + 3), (i // cols) * (h + 3)))
    o.save(out, quality=86)
J = [(list(range(0, n, 15))[i:i + 32], f'{D}/half_{i // 32 + 1}.jpg') for i in range(0, len(range(0, n, 15)), 32)]
for c in P.CUTS:
    s = c['n'].split('/')[1]
    if s in N: J.append((list(range(c['fa'], min(n, c['fb']), 2)), f'{D}/{s}.jpg'))
with TP(3) as ex: list(ex.map(lambda j: sheet(*j), J))
print(n, 'frames;', ' '.join(os.path.basename(j[1]) for j in J)); print({c['n'].split('/')[1]: (c['fa'], c['fb'] - 1) for c in P.CUTS})
