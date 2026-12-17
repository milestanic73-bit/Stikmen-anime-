import sys,glob,subprocess
d,out,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 6
fs=sorted(glob.glob(d+'/*.jpg'))
args=[];
for f in fs: args+=['-i',f]
n=len(fs); rows=(n+cols-1)//cols
flt=''.join(f'[{i}:v]scale=270:480,drawtext=text=\'{i}\':x=6:y=6:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6[v{i}];' for i in range(n))
pad=cols*rows-n
for k in range(pad): flt+=f'color=black:s=270x480[p{k}];'
lay='|'.join(f'{(i%cols)*270}_{(i//cols)*480}' for i in range(cols*rows))
flt+=''.join(f'[v{i}]' for i in range(n))+''.join(f'[p{k}]' for k in range(pad))+f'xstack=inputs={cols*rows}:layout={lay}'
subprocess.run(['ffmpeg','-v','error','-y']+args+['-filter_complex',flt,'-frames:v','1',out],check=True)
for i,f in enumerate(fs): print(i,f.split('/')[-1])
