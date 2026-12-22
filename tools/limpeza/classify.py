import subprocess, difflib, re, json, sys
C='/tmp/claude-0/s/726407945954/scratchpad/clean'
def git(*a, binary=False):
    r=subprocess.run(['git']+list(a),capture_output=True)
    if r.returncode: raise SystemExit(r.stderr.decode())
    return r.stdout if binary else r.stdout.decode('utf8','surrogateescape')
topics=git('log','--reverse','--format=%H','--grep=^Samsung SM-T110 Opensource:','sm-t110-rebase').split()
H=git('rev-parse',topics[0]+'^').strip()
CUR={'c':True}
def norm_ws(lines):
    if CUR['c']: return ''.join(''.join(l.split()) for l in lines)
    return ' '.join(''.join(lines).split())
ATTR=re.compile(r'copyright|author|licen[cs]e|\bgpl\b|written by|based on|maintainer|@[a-z0-9.-]+\.[a-z]{2,}|\(c\)',re.I)
def strip_comments(lines):
    out=[]
    for l in lines:
        s=re.sub(r'/\*.*?\*/','',l)
        s=re.sub(r'//.*$','',s)
        if re.match(r'^\s*(\*($|\s|/)|/\*)',s) or re.search(r'\*/\s*$',s): 
            # comment line (continuation / opening / closing)
            s=re.sub(r'^.*\*/','',s) if '*/' in s else ''
            if re.match(r'^\s*/\*',l): s=''
        out.append(s)
    return out
def hunks(a,b):
    sm=difflib.SequenceMatcher(None,a,b,autojunk=False)
    return [op for op in sm.get_opcodes() if op[0]!='equal']
res={}; stats={'ws':0,'comment':0,'keep':0}
prev=H
for t in topics:
    files=git('diff','--name-only','--diff-filter=M',prev,t).split()
    for f in files:
        a=git('show',f'{prev}:{f}').splitlines(True); b=git('show',f'{t}:{f}').splitlines(True)
        hs=[]
        CUR['c']=f.endswith(('.c','.h'))
        for tag,i1,i2,j1,j2 in hunks(a,b):
            A=a[i1:i2]; B=b[j1:j2]
            if ATTR.search(''.join(A+B)): k='keep'
            elif CUR['c'] and norm_ws(A)==norm_ws(B): k='ws'
            elif CUR['c'] and norm_ws(strip_comments(A))==norm_ws(strip_comments(B)): k='comment'
            else: k='keep'
            stats[k]+=1; hs.append([k,i1,i2,j1,j2])
        res.setdefault(t,{})[f]=hs
    prev=t
json.dump({'H':H,'topics':topics,'res':res},open(C+'/class.json','w'))
print(stats)
# files whose all hunks are noise
full=[(t[:12],f) for t in res for f,hs in res[t].items() if all(h[0]!='keep' for h in hs)]
print('files fully noise:',len(full))
