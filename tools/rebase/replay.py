import subprocess,json,os,sys,re
R='/tmp/claude-0/s/726407945954/scratchpad/rb'
B='29f10ea7fd02'; T='sm-t110-topics'; A='aosp/android-3.4'
def git(*a,inp=None,env=None,ok=False):
    r=subprocess.run(['git']+list(a),capture_output=True,input=inp,env=env)
    if r.returncode and not ok: raise SystemExit(f'git {" ".join(a[:4])}: {r.stderr.decode()[:500]}')
    return r if ok else r.stdout.decode('utf8','surrogateescape').strip()
stf=R+'/state.json'
if os.path.exists(stf): st=json.load(open(stf))
else:
    lst=git('rev-list','--reverse','--first-parent',f'{B}..{T}').split()
    eq=set(l.split()[1] for l in git('cherry',A,T).splitlines() if l.startswith('-'))
    st={'list':lst,'i':0,'head':open(R+'/prelude_head').read().strip(),'eq':sorted(eq),'log':[]}
eq=set(st['eq'])
def meta(c):
    f=git('log','-1','--format=%an%x00%ae%x00%ad%x00%cn%x00%ce%x00%cd','--date=raw',c).split('\x00')
    return dict(os.environ,GIT_AUTHOR_NAME=f[0],GIT_AUTHOR_EMAIL=f[1],GIT_AUTHOR_DATE=f[2],GIT_COMMITTER_NAME=f[3],GIT_COMMITTER_EMAIL=f[4],GIT_COMMITTER_DATE=f[5]),f[3]
def message(c,merge=False):
    m=git('cat-file','commit',c)
    m=m.split('\n\n',1)[1].rstrip('\n')
    env,cn=meta(c)
    if merge or '(cherry picked from commit' in m or cn=='Marcelo Alencar': return m+'\n',env
    last=m.split('\n\n')[-1].split('\n')
    tr=len(m.split('\n\n'))>1 and all(re.match(r'^[A-Za-z0-9-]+: |^\(cherry picked from',l) for l in last if l.strip())
    full=git('rev-parse',c)
    return m+('\n' if tr else '\n\n')+f'(cherry picked from commit {full})\n',env
def save(): json.dump(st,open(stf,'w'),indent=0)
def resolved(c,r):
    d=f'{R}/resolve/{c[:12]}'
    out=r.stdout.decode('utf8','surrogateescape')
    conf=sorted(set(l.split('\t')[1] for l in out.split('\n\n')[0].splitlines()[1:] if '\t' in l))
    if not os.path.isdir(d) or not conf: return None
    have=set()
    for root,_,fs in os.walk(d):
        for f in fs:
            if f!='.delete': have.add(os.path.relpath(os.path.join(root,f),d))
    dl=set(open(d+'/.delete').read().split()) if os.path.exists(d+'/.delete') else set()
    if not set(conf)<=(have|dl): return None
    tree=out.split()[0]; env=dict(os.environ,GIT_INDEX_FILE=R+'/idx')
    git('read-tree',tree,env=env)
    for p in sorted(have):
        h=git('hash-object','-w',f'{d}/{p}')
        lt=git('ls-tree',tree,'--',p).split(); mode=lt[0] if lt else '100644'
        git('update-index','--cacheinfo',f'{mode},{h},{p}',env=env)
    if os.path.exists(d+'/.delete'):
        for p in open(d+'/.delete').read().split():
            git('update-index','--force-remove',p,env=env)
    return git('write-tree',env=env)
while st['i']<len(st['list']):
    c=st['list'][st['i']]; head=st['head']
    ps=git('rev-parse',c+'^@').split()
    subj=git('log','-1','--format=%s',c)
    if len(ps)>1:
        m=ps[1]
        if git('merge-base','--is-ancestor',m,head,ok=True).returncode==0:
            st['log'].append([c,'merge-ja-contido',subj]); st['i']+=1; save(); continue
        r=git('merge-tree','--write-tree',head,m,ok=True)
        if r.returncode!=0:
            r=git('merge-tree','--write-tree',f'--merge-base={ps[0]}',head,c,ok=True)
        rt=resolved(c,r) if r.returncode!=0 else None
        if r.returncode!=0 and not rt:
            save(); print('CONFLITO merge',c[:12],subj); print(r.stdout.decode()[:3000]); sys.exit(1)
        tree=rt or r.stdout.decode().split()[0]
        msg,env=message(c,True)
        head=git('commit-tree',tree,'-p',head,'-p',m,inp=msg.encode(),env=env)
        st['log'].append([c,'merge',subj,head])
    else:
        skip={l.split()[0]:l.split(None,1)[1].strip() for l in open(R+'/skip.txt') if l.strip()} if os.path.exists(R+'/skip.txt') else {}
        sk=[v for k,v in skip.items() if c.startswith(k)]
        if sk:
            st['log'].append([c,'ja-no-android-3.4 (manual: '+sk[0]+')',subj]); st['i']+=1; save(); continue
        if c in eq:
            st['log'].append([c,'ja-no-android-3.4',subj]); st['i']+=1; save(); continue
        r=git('merge-tree','--write-tree',f'--merge-base={ps[0]}',head,c,ok=True)
        rt=resolved(c,r) if r.returncode!=0 else None
        if r.returncode!=0 and not rt:
            save(); print('CONFLITO',c[:12],subj); print(r.stdout.decode()[:3000]); sys.exit(1)
        tree=rt or r.stdout.decode().split()[0]
        if tree==git('rev-parse',head+'^{tree}'):
            st['log'].append([c,'vazio',subj]); st['i']+=1; save(); continue
        msg,env=message(c)
        head=git('commit-tree',tree,'-p',head,inp=msg.encode(),env=env)
        st['log'].append([c,'ok',subj,head])
    st['head']=head; st['i']+=1; save()
print('FIM',st['head'])
