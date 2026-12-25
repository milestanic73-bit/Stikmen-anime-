# grid.py name x0 y0 x1 y1 scale out : crop of a source image with a pixel grid, for tracing
import sys; from PIL import Image, ImageDraw, ImageFont
n,x0,y0,x1,y1,s,o=sys.argv[1],*map(int,sys.argv[2:6]),float(sys.argv[6]),sys.argv[7]
im=Image.open(f'gen/raw/{n}.png').convert('RGBA').crop((x0,y0,x1,y1)); im=im.resize((int(im.width*s),int(im.height*s)))
bg=Image.new('RGBA',im.size,(110,150,190,255)); bg.alpha_composite(im); d=ImageDraw.Draw(bg); F=ImageFont.load_default(15); st=50 if s>=1 else 100
for x in range((x0+st-1)//st*st,x1,st): X=(x-x0)*s; d.line((X,0,X,im.height),fill=(255,0,255,110) if x%100 else (255,255,0,255),width=1); x%100==0 and d.text((X+2,1),str(x),fill=(255,255,255),font=F,stroke_width=2,stroke_fill=(0,0,0))
for y in range((y0+st-1)//st*st,y1,st): Y=(y-y0)*s; d.line((0,Y,im.width,Y),fill=(255,0,255,110) if y%100 else (255,255,0,255),width=1); y%100==0 and d.text((1,Y+1),str(y),fill=(255,255,255),font=F,stroke_width=2,stroke_fill=(0,0,0))
bg.convert('RGB').save(o,quality=88)
