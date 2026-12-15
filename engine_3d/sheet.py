import sys,glob
from PIL import Image, ImageDraw
d=sys.argv[1]; out=sys.argv[2]; cols=int(sys.argv[3]) if len(sys.argv)>3 else 6
fs=sorted(glob.glob(d+'/*.jpg')); im=[Image.open(f) for f in fs]; w,h=im[0].size
rows=(len(im)+cols-1)//cols; s=Image.new('RGB',(w*cols,(h+20)*rows),'white'); dr=ImageDraw.Draw(s)
for i,(f,x) in enumerate(zip(fs,im)): X,Y=(i%cols)*w,(i//cols)*(h+20); s.paste(x,(X,Y)); dr.text((X+3,Y+h+3),f.split('/')[-1][:40],fill='black')
s.save(out,quality=82)
