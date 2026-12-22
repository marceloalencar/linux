import subprocess,sys,collections
A='a636fc98b8e2'; B='29f10ea7fd02'; T='sm-t110-split'
def run(*a): return subprocess.run(['git']+list(a),capture_output=True).stdout.decode('utf8','replace')
files=run('diff','--name-only',A,B).split()
out=[]
for f in files:
    revs=run('log','--format=%H','--first-parent' if False else '--topo-order',f'{A}..{B}','--',f).split()[::-1]
    cands=[A]+revs
    best=None
    tb=run('rev-parse',f'{T}:{f}').strip()
    for i,c in enumerate(cands):
        n=run('diff','--numstat',c,T,'--',f).split()
        d=(int(n[0])+int(n[1])) if n and n[0]!='-' else (0 if n==[] else 10**6)
        if best is None or d<best[0] or (d==best[0]): best=(d,i,c)
    d,i,c=best
    out.append((f,len(revs),i,d))
    print(f'{f}\t{len(revs)}\t{i}\t{d}',flush=True)
