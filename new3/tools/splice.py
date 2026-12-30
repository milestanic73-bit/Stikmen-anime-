"""splice.py SHOT.mp4 F:picture.jpg ...: puts single pictures (1080x1920) in the place of frames F of a finished shot film"""
import sys, subprocess, numpy as np, cv2, os
V = sys.argv[1]; R = {int(a.split(':', 1)[0]): a.split(':', 1)[1] for a in sys.argv[2:]}; W, H = 1080, 1920
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', V, '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout, np.uint8).reshape(-1, H, W, 3).copy()
for f, p in R.items():
    b = cv2.imread(p)[..., ::-1]; assert b.shape == (H, W, 3), p; print(f, 'mean difference to the old picture', round(float(np.abs(a[f].astype(int) - b).mean()), 2), 'light', round(float(a[f].mean()), 2), '->', round(float(b.mean()), 2)); a[f] = b
o = V.replace('.mp4', '_new.mp4'); p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '8', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', o], stdin=subprocess.PIPE)
p.stdin.write(a.tobytes()); p.stdin.close(); assert p.wait() == 0; os.replace(o, V); print(len(a), 'frames')
