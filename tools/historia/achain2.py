import subprocess, os, sys, re
S='/tmp/claude-0/s/726407945954/scratchpad'; R='/home/user/linux'
IDX=S+'/achain2.index'
env=dict(os.environ, GIT_INDEX_FILE=IDX)
FINAL='sm-t110-split'
def git(*a, inp=None, e=None):
    return subprocess.run(['git','-C',R]+list(a), input=inp, capture_output=True, env=e or os.environ)
tcache={}
def tlines(path):
    if path not in tcache:
        r=git('show',f'{FINAL}:{path}')
        L=[''.join(l.split()) for l in r.stdout.decode('utf8','replace').splitlines()] if r.returncode==0 else None
        pos={}
        if L is not None:
            cnt={}
            for i,l in enumerate(L): cnt[l]=cnt.get(l,0)+1
            for i,l in enumerate(L):
                if l and cnt[l]==1: pos[l]=i
        tcache[path]=(L,pos)
    return tcache[path]
def placement_ok(diff):
    # for each added block in the applied diff, check its order against neighbours in FINAL
    for fpart in re.split(r'(?m)^(?=diff --git )', diff):
        m=re.match(r'diff --git a/(\S+) b/(\S+)',fpart)
        if not m: continue
        path=m.group(2)
        L,pos=tlines(path)
        if L is None: return False, path+': ausente no final'
        if 'new file mode' in fpart.split('@@')[0]: continue
        for h in re.split(r'(?m)^(?=@@ )', fpart)[1:]:
            lines=h.splitlines()[1:]
            i=0
            while i<len(lines):
                if lines[i][:1]=='+':
                    j=i
                    while j<len(lines) and lines[j][:1] in '+-': j+=1
                    blk=[''.join(l[1:].split()) for l in lines[i:j] if l[:1]=='+']
                    bp=[pos[b] for b in blk if b in pos]
                    if bp:
                        b0=min(bp); b1=max(bp)
                        before=[pos[''.join(l[1:].split())] for l in lines[:i] if l[:1]==' ' and ''.join(l[1:].split()) in pos]
                        after=[pos[''.join(l[1:].split())] for l in lines[j:] if l[:1]==' ' and ''.join(l[1:].split()) in pos]
                        if before and before[-1]>b0: return False, f'{path}: bloco antes do vizinho anterior'
                        if after and after[0]<b1: return False, f'{path}: bloco depois do vizinho seguinte'
                    i=j
                elif lines[i][:1]=='-':
                    i+=1
                else: i+=1
    return True,''
base=sys.argv[1]; cands=[l.strip() for l in open(sys.argv[2]) if l.strip()]
head=git('rev-parse',base).stdout.decode().strip()
git('read-tree',head,e=env)
applied=[]; rej={}; pending=cands
for p in range(3):
    nxt=[]
    for c in pending:
        patch=git('diff','--binary','--full-index',c+'^',c).stdout
        if not patch.strip(): continue
        ok=False
        for C in ('3','2','1'):
            r=git('apply','--cached','-C'+C,'-',inp=patch,e=env)
            if r.returncode==0: ok=True; break
        if not ok: nxt.append(c); rej[c]='nao-aplica'; continue
        tree=git('write-tree',e=env).stdout.decode().strip()
        d=git('diff','-U5',head,tree).stdout.decode('utf8','replace')
        good,why=placement_ok(d)
        if not good:
            git('read-tree',head,e=env); nxt.append(c); rej[c]='posicao: '+why; continue
        f=lambda fmt: git('log','-1','--format='+fmt,'--date=raw',c).stdout.decode().strip()
        msg=git('log','-1','--format=%B',c).stdout.decode().rstrip('\n')+'\n(cherry picked from commit %s)\n'%c
        ce=dict(os.environ, GIT_AUTHOR_NAME=f('%an'), GIT_AUTHOR_EMAIL=f('%ae'), GIT_AUTHOR_DATE=f('%ad'),
                GIT_COMMITTER_NAME=f('%cn'), GIT_COMMITTER_EMAIL=f('%ce'), GIT_COMMITTER_DATE=f('%cd'))
        n=subprocess.run(['git','-C',R,'commit-tree',tree,'-p',head],input=msg.encode(),capture_output=True,env=ce).stdout.decode().strip()
        head=n; applied.append((c,n,C)); rej.pop(c,None)
    print(f'passada {p}: aplicados {len(applied)}, pendentes {len(nxt)}', flush=True)
    if len(nxt)==len(pending): break
    pending=nxt
open(S+'/achain2_applied.tsv','w').write(''.join(f'{c}\t{n}\t-C{C}\n' for c,n,C in applied))
open(S+'/achain2_failed.tsv','w').write(''.join(f'{c}\t{rej.get(c,"")}\n' for c in pending))
print('HEAD',head)
