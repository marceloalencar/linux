import subprocess,sys
def show(repo,ref,path):
    r=subprocess.run(['git','-C',repo,'show',f'{ref}:{path}'],capture_output=True); return r.stdout.decode('utf8','replace') if r.returncode==0 else None
def ls(repo,ref,path):
    return subprocess.run(['git','-C',repo,'ls-tree','-r','--name-only',ref,path],capture_output=True,text=True).stdout.split()
N,ref,npre,tpre=sys.argv[1:5]; T='/home/user/linux'
nf=ls(N,ref,npre); tf=ls(T,'sm-t110-split',tpre)
nmap={f[len(npre):]:f for f in nf}
norm=lambda s:[x for x in (''.join(l.split()) for l in s.splitlines()) if x]
tl=common=onlyN=nt=0
for f in tf:
    rel=f[len(tpre):]; t=norm(show(T,'sm-t110-split',f) or '')
    tl+=len(t)
    if rel in nmap:
        ns=norm(show(N,ref,nmap[rel])); S=set(ns); common+=sum(x in S for x in t); TS=set(t); onlyN+=sum(x not in TS for x in ns)
    else: nt+=1
print(f'{npre}@{ref[:12]}: T110 {tl} linhas, presentes {common} ({common/max(1,tl):.0%}), linhas a remover {onlyN}, arquivos T110 sem par {nt}/{len(tf)}')
