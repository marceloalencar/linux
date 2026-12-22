import json,subprocess,os,difflib,tempfile,re
C='/tmp/claude-0/s/726407945954/scratchpad/clean'
d=json.load(open(C+'/class.json')); H=d['H']; topics=d['topics']; res=d['res']
def git(*a,inp=None,env=None,ok=(0,)):
    r=subprocess.run(['git']+list(a),capture_output=True,input=inp,env=env)
    if r.returncode not in ok: raise SystemExit(' '.join(a)+'\n'+r.stderr.decode())
    return r.stdout
def show(r,f): return git('show',f'{r}:{f}').decode('utf8','surrogateescape')
def lines(s): return s.splitlines(True)
def force_drop(f,A,B):
    if f=='drivers/staging/android/ashmem.c': return True
    if f=='kernel/signal.c' and any('ptrace_signal_wake_up' in l for l in A): return True
    return False
idx=C+'/idx'; env=dict(os.environ,GIT_INDEX_FILE=idx)
newprev=H; oldprev=H; log=[]
for t in topics:
    git('read-tree',t,env=env)
    changed=[]
    # files modified by this topic: filter hunks
    for f,hs in res.get(t,{}).items():
        a=lines(show(oldprev,f)); b=lines(show(t,f))
        out=[]; pos=0; dropped=0
        for k,i1,i2,j1,j2 in hs:
            out+=a[pos:i1]
            drop = k in ('ws','comment') or force_drop(f,a[i1:i2],b[j1:j2])
            if drop: out+=a[i1:i2]; dropped+=1
            else: out+=b[j1:j2]
            pos=i2
        out+=a[pos:]
        filtered=''.join(out)
        # merge onto new previous version
        base=show(oldprev,f); ours=show(newprev,f)
        if ours==base: new=filtered
        else:
            with tempfile.TemporaryDirectory() as td:
                for n,c in (('o',ours),('b',base),('t',filtered)): open(f'{td}/{n}','w',encoding='utf8',errors='surrogateescape').write(c)
                r=subprocess.run(['git','merge-file','-p','--quiet',f'{td}/o',f'{td}/b',f'{td}/t'],capture_output=True)
                if r.returncode!=0: raise SystemExit('conflict '+f+' at '+t[:12])
                new=r.stdout.decode('utf8','surrogateescape')
        if dropped: changed.append(f)
        mode=git('ls-tree',t,'--',f).decode().split()[0]
        blob=git('hash-object','-w','--stdin',inp=new.encode('utf8','surrogateescape')).decode().strip()
        git('update-index','--cacheinfo',f'{mode},{blob},{f}',env=env)
    # files carried from earlier cleaned topics but not touched here
    for f in git('diff','--name-only',newprev,oldprev).decode().split():
        if f in res.get(t,{}): continue
        if git('diff','--quiet',oldprev,t,'--',f,ok=(0,1))==b'' and subprocess.run(['git','diff','--quiet',oldprev,t,'--',f]).returncode==0:
            ent=git('ls-tree',newprev,'--',f).decode().split()
            if ent: git('update-index','--cacheinfo',f'{ent[0]},{ent[2]},{f}',env=env)
        else: raise SystemExit('touched-not-modified '+f)
    tree=git('write-tree',env=env).decode().strip()
    meta=git('log','-1','--format=%an%x00%ae%x00%aD%x00%cn%x00%ce%x00%cD%x00%B',t).decode().split('\0')
    msg=meta[6].rstrip('\n')+'\n'
    if changed:
        msg+=('\nCompared with the release as published (branch sm-t110-topics),\n'
              'whitespace-only and comment-only changes to existing upstream files\n'
              'are left out here, to keep the diff against upstream small.\n')
        if any(f in ('drivers/staging/android/ashmem.c','kernel/signal.c') for f in changed):
            msg+=('Samsung\'s older variants of upstream fixes that are already in the\n'
                  'tree are left out too: the ashmem name handling (same deadlock fix\n'
                  'as c1d43119ece8) and the signal_wake_up() call in\n'
                  'ptrace_trap_notify(), which undid part of the ptrace race fix\n'
                  'b08d81801e15 (CVE-2013-0871).\n')
    e=dict(os.environ,GIT_AUTHOR_NAME=meta[0],GIT_AUTHOR_EMAIL=meta[1],GIT_AUTHOR_DATE=meta[2],GIT_COMMITTER_NAME=meta[3],GIT_COMMITTER_EMAIL=meta[4],GIT_COMMITTER_DATE=meta[5])
    nc=git('commit-tree',tree,'-p',newprev,inp=msg.encode(),env=e).decode().strip()
    log.append((t[:12],nc[:12],len(changed)))
    oldprev=t; newprev=nc
# replay commits after the last topic
for c in git('rev-list','--reverse',f'{topics[-1]}..sm-t110-rebase').decode().split():
    out=git('merge-tree','--write-tree',f'--merge-base={c}^',newprev,c,ok=(0,1)).decode().split()
    if subprocess.run(['git','merge-tree','--write-tree',f'--merge-base={c}^',newprev,c],capture_output=True).returncode: raise SystemExit('conflict replay '+c)
    meta=git('log','-1','--format=%an%x00%ae%x00%aD%x00%cn%x00%ce%x00%cD%x00%B',c).decode().split('\0')
    e=dict(os.environ,GIT_AUTHOR_NAME=meta[0],GIT_AUTHOR_EMAIL=meta[1],GIT_AUTHOR_DATE=meta[2],GIT_COMMITTER_NAME=meta[3],GIT_COMMITTER_EMAIL=meta[4],GIT_COMMITTER_DATE=meta[5])
    newprev=git('commit-tree',out[0],'-p',newprev,inp=meta[6].encode(),env=e).decode().strip()
    log.append((c[:12],newprev[:12],'replay'))
for l in log: print(*l)
open(C+'/new_head','w').write(newprev)
