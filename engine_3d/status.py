import json,os,sys
S=json.load(open('www/shots.json'))
done=[];todo=[];missing=[]
for i,s in enumerate(S):
    if os.path.exists('out/shots/%03d.mp4'%i): done.append(i)
    elif os.path.exists('www/m_'+s['mod']+'.js'): todo.append(i)
    else: missing.append((i,s['mod']))
print('done',len(done),'todo',len(todo),'missing',len(missing))
print('TODO',','.join(map(str,todo)))
print('MISSING',sorted(set(m for _,m in missing)))
