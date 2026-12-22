#!/usr/bin/env python3
"""Score how much of each upstream commit is present in the Samsung tree (HEAD) but not in base.

Output TSV per commit:
  sha, files, hunks, hunks_exact_head, hunks_in_base, add_total, add_new, del_total, del_gone, score
- hunks_exact_head: hunk reverse-applies on HEAD (with -C1 relaxed context)
- hunks_in_base: hunk reverse-applies on base (already there; not Samsung's)
- add_new: '+' lines present in HEAD file and absent in base file
- del_gone: '-' lines absent from HEAD file and present in base file
- score: (add_new + del_gone) / (add_total + del_total)
"""
import os, re, subprocess, sys, tempfile
from multiprocessing import Pool

REPO = '/home/user/linux'
S = '/tmp/claude-0/s/726407945954/scratchpad'
BASEWT = S + '/base-wt'
BASE = '29f10ea7fd0'

def git(*a, cwd=REPO, inp=None):
    return subprocess.run(['git', *a], cwd=cwd, input=inp, capture_output=True).stdout

_cache = {}
def lines_of(rev, path):
    k = (rev, path)
    if k not in _cache:
        out = git('show', f'{rev}:{path}')
        _cache[k] = set(l.strip() for l in out.decode('utf-8', 'replace').splitlines())
    return _cache[k]

def significant(l):
    s = l.strip()
    return len(s) > 3 and s not in ('{', '}', '};', 'break;', 'return;', 'else', '} else {', 'return 0;', '#endif', '#else')

def apply_check(patch, cwd, reverse=True):
    with tempfile.NamedTemporaryFile('wb', dir=S + '/tmp', delete=False) as f:
        f.write(patch); p = f.name
    try:
        args = ['apply', '--check', '-C1']
        if reverse: args.append('-R')
        r = subprocess.run(['git', *args, p], cwd=cwd, capture_output=True)
        return r.returncode == 0
    finally:
        os.unlink(p)

def split_hunks(patch):
    """yield (file_header_bytes, hunk_bytes, path) for each hunk in a text patch."""
    files = re.split(rb'(?m)^(?=diff --git )', patch)
    for fb in files:
        if not fb.startswith(b'diff --git'): continue
        m = re.search(rb'(?m)^\+\+\+ (?:b/(.*)|/dev/null)$', fb)
        mm = re.search(rb'(?m)^--- (?:a/(.*)|/dev/null)$', fb)
        path = (m.group(1) if m and m.group(1) else (mm.group(1) if mm else b'')).decode()
        parts = re.split(rb'(?m)^(?=@@ )', fb)
        header, hunks = parts[0], parts[1:]
        for h in hunks:
            yield header, h, path

def score(sha):
    patch = git('show', '--format=', '--no-renames', sha)
    if b'GIT binary patch' in patch or not patch.strip():
        return None
    files = set(); nh = he = hb = 0
    at = an = dt = dg = 0
    for header, h, path in split_hunks(patch):
        files.add(path); nh += 1
        head_l = lines_of('HEAD', path); base_l = lines_of(BASE, path)
        for l in h.decode('utf-8', 'replace').splitlines()[1:]:
            if l.startswith('+') and significant(l[1:]):
                at += 1
                s = l[1:].strip()
                if s in head_l and s not in base_l: an += 1
            elif l.startswith('-') and significant(l[1:]):
                dt += 1
                s = l[1:].strip()
                if s not in head_l and s in base_l: dg += 1
        hp = header + h
        if apply_check(hp, REPO): he += 1
        if apply_check(hp, BASEWT): hb += 1
    tot = at + dt
    sc = (an + dg) / tot if tot else 0.0
    return (sha, len(files), nh, he, hb, at, an, dt, dg, round(sc, 3))

def quick(sha):
    """cheap line-only prefilter"""
    patch = git('show', '--format=', '--no-renames', sha)
    at = an = dt = dg = 0
    for header, h, path in split_hunks(patch):
        head_l = lines_of('HEAD', path); base_l = lines_of(BASE, path)
        for l in h.decode('utf-8', 'replace').splitlines()[1:]:
            if l.startswith('+') and significant(l[1:]):
                at += 1; s = l[1:].strip()
                if s in head_l and s not in base_l: an += 1
            elif l.startswith('-') and significant(l[1:]):
                dt += 1; s = l[1:].strip()
                if s not in head_l and s in base_l: dg += 1
    tot = at + dt
    return sha, ((an + dg) / tot if tot else 0.0)

if __name__ == '__main__':
    shas = [l.split()[0] for l in open(sys.argv[1]) if l.strip()]
    thr = float(sys.argv[2]) if len(sys.argv) > 2 else 0.3
    with Pool(os.cpu_count()) as p:
        q = p.map(quick, shas, chunksize=8)
    keep = [s for s, v in q if v >= thr]
    print(f'# prefilter: {len(keep)} of {len(shas)} with line score >= {thr}', file=sys.stderr)
    with Pool(os.cpu_count()) as p:
        for r in p.imap_unordered(score, keep, chunksize=2):
            if r: print('\t'.join(map(str, r)), flush=True)
