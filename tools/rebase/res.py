# res.py <commit12> <path> <hunk-index> <replacement-file|-ours|-theirs> ...: resolve diff3 conflict in w/<path>, write into resolve/<commit>/<path>
import sys,os,re
R='/tmp/claude-0/s/726407945954/scratchpad/rb'
c,p=sys.argv[1],sys.argv[2]; reps=sys.argv[3:]
src=f'{R}/resolve/{c}/{p}' if os.path.exists(f'{R}/resolve/{c}/{p}') else f'{R}/w/{p}'
t=open(src,encoding='utf8',errors='surrogateescape').read()
blocks=list(re.finditer(r'<<<<<<< ours\n(.*?)\|\|\|\|\|\|\| base\n(.*?)=======\n(.*?)>>>>>>> theirs\n',t,re.S))
out=[];last=0
for i,m in enumerate(blocks):
    r=reps[i] if i<len(reps) else reps[-1]
    rep={'-ours':m.group(1),'-theirs':m.group(3),'-both':m.group(1)+m.group(3)}.get(r)
    if rep is None: rep=open(r).read()
    out.append(t[last:m.start()]); out.append(rep); last=m.end()
out.append(t[last:]); res=''.join(out)
assert '<<<<<<<' not in res
os.makedirs(os.path.dirname(f'{R}/resolve/{c}/{p}'),exist_ok=True)
open(f'{R}/resolve/{c}/{p}','w',encoding='utf8',errors='surrogateescape').write(res)
print('resolvido',p,len(blocks),'bloco(s)')
