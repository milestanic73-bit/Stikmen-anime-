# quiet.py file: list 0.3 s windows far below the speech level (nothing in the video may drop out)
import subprocess, sys, numpy as np
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-vn', '-af', 'pan=mono|c0=.5*c0+.5*c1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
n = 14400; q = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + n] ** 2)) + 1e-9) for i in range(0, len(x) - n, 2400)]); m = np.median(q); print('peak', round(float(np.abs(x).max()), 3), 'median', round(m, 1), 'len', round(len(x) / 48000, 2)); i = 0
while i < len(q):
    if q[i] < m - 9:
        j = i
        while j < len(q) and q[j] < m - 9: j += 1
        print('%.2f-%.2f min %.1f' % (i * .05, j * .05 + .3, q[i:j].min())); i = j
    else: i += 1
