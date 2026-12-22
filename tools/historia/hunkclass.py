import subprocess, sys, re
S='/tmp/claude-0/s/726407945954/scratchpad'
def run(args, cwd, inp=None):
    return subprocess.run(args, cwd=cwd, input=inp, capture_output=True)
for c in open(sys.argv[1]).read().split():
    patch = run(['git','show','--format=','-U3',c], '/home/user/linux').stdout.decode('utf-8','replace')
    files = re.split(r'(?m)^(?=diff --git )', patch)
    deleted = set(open(S+'/sam_deleted.txt').read().split())
    subj = run(['git','log','-1','--format=%h %ad %an: %s','--date=short',c],'/home/user/linux').stdout.decode().strip()
    print('==', subj)
    for f in files:
        if not f.startswith('diff --git'): continue
        hdr, *hunks = re.split(r'(?m)^(?=@@ )', f)
        path = hdr.split()[3][2:] if len(hdr.split())>3 else '?'
        if path in deleted:
            print(f'   {path}: arquivo apagado pela Samsung ({len(hunks)} trechos)'); continue
        res=[]
        for h in hunks:
            p = (hdr + h).encode()
            inT = run(['git','apply','--check','-R','-C1','-'], S+'/t110wt', p).returncode==0
            inPre = run(['git','apply','--check','-C1','-'], S+'/prewt', p).returncode==0
            add = sum(1 for l in h.splitlines() if l.startswith('+'))
            rem = sum(1 for l in h.splitlines() if l.startswith('-'))
            res.append(('PRESENTE' if inT else ('AUSENTE' if inPre and run(['git','apply','--check','-C1','-'], S+'/t110wt', p).returncode==0 else 'DIFERENTE'), add, rem))
        print(f'   {path}: ' + ', '.join(f'{k}(+{a}/-{r})' for k,a,r in res))
