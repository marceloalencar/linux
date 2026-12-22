import subprocess,sys,os,difflib
G=sys.argv[1]; T='sm-t110-split'
def g(args,repo=None):
    return subprocess.run(['git']+(['-C',repo] if repo else [])+args,capture_output=True).stdout.decode('utf8','replace')
t110=g(['diff','--name-only','sm-t110-split~1',T]).split()
vpaths=g(['log','--all','--format=','--name-only','--','*rt5033*','*rt8973*','*rt9455*','*rtfled*','*flashlight*','*rt8547*','*zinitix*','*bt4*','*bt5*'],G).split()
vpaths=sorted(set(vpaths))
for tf in t110:
    b=os.path.basename(tf)
    cands=[v for v in vpaths if os.path.basename(v)==b]
    if not cands: continue
    tl=g(['show',f'{T}:{tf}']).splitlines()
    best=None
    for v in cands:
        revs=g(['log','--all','--format=%H %ad %an','--date=short','--',v],G).splitlines()
        for r in revs:
            h=r.split()[0]
            c=g(['show',f'{h}:{v}'],G).splitlines()
            if not c: continue
            d=sum(1 for l in difflib.unified_diff(tl,c,n=0) if l[:1] in '+-' and not l.startswith(('+++','---')))
            if best is None or d<best[0]: best=(d,r,v,len(revs))
    print(f'{tf}\t{len(tl)}\t{best[0]}\t{best[2]}\t{best[3]} versoes\t{best[1]}',flush=True)
