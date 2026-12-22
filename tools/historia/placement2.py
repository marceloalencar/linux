#!/usr/bin/env python3
# For rebuilt commit C and its original O: for each change block (run of +/- lines),
# compare the nearest context line before and after it in C's diff vs O's diff.
import subprocess, sys, re
R='/home/user/linux'
def diff(rev, files):
    a=['git','-C',R,'diff','-U3',f'{rev}^',rev,'--']+files
    return subprocess.run(a,capture_output=True).stdout.decode('utf8','replace')
def blocks(d):
    out={}  # (file, changed-lines tuple) -> (before, after)
    for fpart in re.split(r'(?m)^(?=diff --git )', d):
        m=re.match(r'diff --git a/(\S+)',fpart)
        if not m: continue
        f=m.group(1)
        for h in re.split(r'(?m)^(?=@@ )', fpart)[1:]:
            lines=h.splitlines()[1:]
            i=0
            while i<len(lines):
                if lines[i][:1] in '+-':
                    j=i
                    while j<len(lines) and lines[j][:1] in '+-': j+=1
                    chg=tuple(l.strip() for l in lines[i:j])
                    before=next((lines[k][1:].strip() for k in range(i-1,-1,-1) if lines[k][:1]==' ' and lines[k][1:].strip()),None)
                    after=next((lines[k][1:].strip() for k in range(j,len(lines)) if lines[k][:1]==' ' and lines[k][1:].strip()),None)
                    out.setdefault((f,chg),[]).append((before,after))
                    i=j
                else: i+=1
    return out
for line in open(sys.argv[1]):
    c,o,st=line.rstrip('\n').split('\t')
    if st!='CONTEXTO-REDUZIDO': continue
    files=subprocess.run(['git','-C',R,'show','--format=','--name-only',c],capture_output=True,text=True).stdout.split()
    bc=blocks(diff(c,files)); bo=blocks(diff(o,files))
    bad=[]
    for k,v in bc.items():
        ov=bo.get(k)
        if ov is None: bad.append((k[0],'bloco-diferente',k[1][:1])); continue
        for (b,a) in v:
            if (b,a) not in ov:
                okb=any(b==x[0] for x in ov); oka=any(a==x[1] for x in ov)
                bad.append((k[0],'dois' if not okb and not oka else ('antes' if not okb else 'depois'),k[1][:1], b, a))
    subj=subprocess.run(['git','-C',R,'log','-1','--format=%an | %s',c],capture_output=True,text=True).stdout.strip()
    print(f"{c[:12]}\t{'SUSPEITO' if bad else 'ok'}\t{len(bad)}\t{subj[:70]}")
    for b in bad: print("\t\t"+"\t".join(str(x)[:70] for x in b))
