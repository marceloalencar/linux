import subprocess, sys, re
for pf in sys.argv[1:]:
    patch = open(pf, encoding='utf-8', errors='replace').read()
    patch = patch[patch.find('diff --git'):]
    out=[]
    for f in re.split(r'(?m)^(?=diff --git )', patch):
        if not f.startswith('diff --git'): continue
        path = f.split()[3][2:]
        r = subprocess.run(['git','show','sm-t110-split:'+path], cwd='/home/user/linux', capture_output=True)
        T = set(''.join(l.split()) for l in r.stdout.decode('utf8','replace').splitlines())
        adds=[''.join(l[1:].split()) for l in f.splitlines() if l.startswith('+') and not l.startswith('+++')]
        adds=[a for a in adds if a]
        rems=[''.join(l[1:].split()) for l in f.splitlines() if l.startswith('-') and not l.startswith('---')]
        rems=[a for a in rems if a]
        out.append(f'{path}: +{sum(a in T for a in adds)}/{len(adds)} -gone {sum(a not in T for a in rems)}/{len(rems)}')
    print(pf.split('/')[-2][:12], '; '.join(out))
