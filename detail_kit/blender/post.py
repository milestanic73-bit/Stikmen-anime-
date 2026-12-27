"""grade + glow of a finished frame (numpy + PIL only): python3 post.py IN OUT [glow] [title.png]"""
import sys, numpy as np; from PIL import Image, ImageFilter
def grade(im, glow=.55, th=.80, con=1.12, vig=.30, cool=.03):
    a = np.asarray(im.convert('RGB')).astype(np.float32) / 255; W, H = im.size; L = a.max(2); h = a * np.clip((L - th) / (1 - th), 0, 1)[..., None]; g = np.zeros_like(a)
    for r, k in ((W / 160, .50), (W / 45, .34), (W / 14, .24)): g += k * np.asarray(Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
    a = 1 - (1 - a) * (1 - np.clip(g * glow * np.array([.86, .93, 1.12], np.float32), 0, 1)); y = a @ np.array([.3, .59, .11], np.float32); a = np.clip((a - .42) * con + .42 - .012, 0, 1); s = (1 - y)[..., None] ** 2; a = a * (1 - s * cool * np.array([1.4, .3, -1.6], np.float32)); Y, X = np.mgrid[0:H, 0:W]; d = np.sqrt(((X / W - .5) / .75) ** 2 + ((Y / H - .48) / .78) ** 2); a *= (1 - vig * np.clip(d - .35, 0, 1) ** 1.6)[..., None]; return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
if __name__ == '__main__':
    im = grade(Image.open(sys.argv[1]), float(sys.argv[3]) if len(sys.argv) > 3 else .55)
    if len(sys.argv) > 4: t = Image.open(sys.argv[4]).convert('RGBA').resize(im.size, Image.LANCZOS); im = im.convert('RGBA'); im.alpha_composite(t); im = im.convert('RGB')
    im.save(sys.argv[2], quality=95)
