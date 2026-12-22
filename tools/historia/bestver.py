import subprocess,sys
S='/tmp/claude-0/s/726407945954/scratchpad'
def run(*a): return subprocess.run(['git']+list(a),capture_output=True).stdout.decode('utf8','replace')
refs=[r for r in run('for-each-ref','--format=%(refname)','refs/remotes').split() if not any(x in r for x in ('/origin/','/lt02','/pxa986'))]
T='sm-t110-split'
for f in open(S+'/added_in_remotes.txt').read().split():
    tl=int(run('show',f'{T}:{f}').count('\n'))
    revs=run('log','--format=%H %ad %an','--date=short',*refs,'--',f).splitlines()[:300]
    best=None
    for r in revs:
        h=r.split()[0]
        n=run('diff','--numstat',h,T,'--',f).split()
        if not n: d=0
        elif n[0]=='-': continue
        else: d=int(n[0])+int(n[1])
        if best is None or d<best[0]: best=(d,r)
    if best: print(f'{best[0]}\t{tl}\t{len(revs)}\t{f}\t{best[1][:80]}',flush=True)
