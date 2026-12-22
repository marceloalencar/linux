import subprocess,sys
B='29f10ea7fd02'; SP='sm-t110-split'; A='aosp/android-3.4'; RB='sm-t110-rebase'
def sh(*a): return subprocess.run(a,capture_output=True,text=True,errors='replace').stdout
def added(a,b,f):
    out=[]
    for l in sh('git','diff','-U0',a,b,'--',f).splitlines():
        if l.startswith('+') and not l.startswith('+++'):
            t=l[1:].strip()
            if t and t not in ('{','}','};','#endif','#else','break;','return 0;','*/','/*','*','else','return;'): out.append(t)
    return out
for f in sys.argv[1:]:
    res=set(x.strip() for x in sh('git','show',f'{RB}:{f}').splitlines())
    ms=[x for x in added(B,SP,f) if x not in res]
    ma=[x for x in added(B,A,f) if x not in res]
    print(f'== {f}: samsung missing {len(ms)}, android-3.4 missing {len(ma)}')
    for x in ms[:15]: print('   S-', x)
    for x in ma[:15]: print('   A-', x)
