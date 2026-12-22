#!/usr/bin/env python3
# Adaptive applier: applies source commits onto a base, index-only, using the FINAL
# tree (SM-T110) as a guide to place hunks whose context differs.
# usage: adapt.py <base-commit> <candidates-file> <out-prefix>
import subprocess, os, sys, re

S = '/tmp/claude-0/s/726407945954/scratchpad'
R = '/home/user/linux'
FINAL = 'sm-t110-split'
base, candf, outp = sys.argv[1], sys.argv[2], sys.argv[3]
IDX = outp + '.index'
ENV = dict(os.environ, GIT_INDEX_FILE=IDX)


def git(*a, inp=None, e=None, check=False):
    r = subprocess.run(['git', '-C', R] + list(a), input=inp, capture_output=True, env=e or os.environ)
    if check and r.returncode != 0:
        raise RuntimeError(' '.join(a) + ': ' + r.stderr.decode('utf8', 'replace'))
    return r


BUILD = re.compile(r'(^|/)(Makefile|Kconfig[^/]*|Kbuild)$|^arch/arm/tools/mach-types$|^arch/arm/configs/')
ARIEL_PATHS = set(subprocess.run(['git', '-C', R, 'ls-tree', '-r', '--name-only', 'ariel/master'], capture_output=True).stdout.decode().splitlines())
STATS = {}
STRICT = os.environ.get('STRICT') == '1'
OVERWRITTEN = set()


def norm(l):
    return ''.join(l.split())


# ---------- FINAL tree lookups ----------
tcache = {}


def final_info(path):
    if path not in tcache:
        r = git('show', f'{FINAL}:{path}')
        if r.returncode != 0:
            tcache[path] = (None, {}, {})
        else:
            L = [norm(x) for x in r.stdout.decode('utf8', 'replace').splitlines()]
            cnt = {}
            for l in L:
                cnt[l] = cnt.get(l, 0) + 1
            pos = {l: i for i, l in enumerate(L) if l and cnt[l] == 1}
            tcache[path] = (L, pos, cnt)
    return tcache[path]


# ---------- placement verification (same as achain2) ----------
def placement_ok(diff):
    for fpart in re.split(r'(?m)^(?=diff --git )', diff):
        m = re.match(r'diff --git a/(\S+) b/(\S+)', fpart)
        if not m:
            continue
        path = m.group(2)
        if path in OVERWRITTEN:
            continue
        hdr = fpart.split('\n@@')[0]
        if 'deleted file mode' in hdr:
            if final_info(path)[0] is not None:
                return False, path + ': apagado mas existe no final'
            continue
        L, pos, _ = final_info(path)
        if L is None:
            if 'new file mode' in hdr and path not in ARIEL_PATHS:
                continue
            return False, path + ': ausente no final'
        if 'new file mode' in hdr:
            continue
        for h in re.split(r'(?m)^(?=@@ )', fpart)[1:]:
            lines = h.splitlines()[1:]
            i = 0
            while i < len(lines):
                if lines[i][:1] == '+':
                    j = i
                    while j < len(lines) and lines[j][:1] in '+-':
                        j += 1
                    blk = [norm(l[1:]) for l in lines[i:j] if l[:1] == '+']
                    bp = [pos[b] for b in blk if b in pos]
                    if bp:
                        before = [pos[norm(l[1:])] for l in lines[:i] if l[:1] == ' ' and norm(l[1:]) in pos]
                        after = [pos[norm(l[1:])] for l in lines[j:] if l[:1] == ' ' and norm(l[1:]) in pos]
                        lo = before[-1] if before else -1
                        hi = after[0] if after else 10**9
                        good = sum(1 for p in bp if lo < p < hi)
                        if good * 2 < len(bp) or (len(bp) <= 2 and good < len(bp)):
                            return False, f'{path}: bloco fora da ordem do final'
                    i = j
                else:
                    i += 1
    return True, ''


# ---------- hunk-level adaptive placement ----------
def parse_groups(fpatch):
    """Split a single-file patch into change groups with their context."""
    groups = []
    for h in re.split(r'(?m)^(?=@@ )', fpatch)[1:]:
        lines = [l for l in h.split('\n')[1:] if not l.startswith('\\')]
        if lines and lines[-1] == '':
            lines = lines[:-1]
        i = 0
        while i < len(lines):
            if lines[i][:1] in '+-':
                j = i
                while j < len(lines) and lines[j][:1] in '+-':
                    j += 1
                before = [l[1:] for l in lines[:i] if l[:1] == ' ']
                after = [l[1:] for l in lines[j:] if l[:1] == ' ']
                rem = [l[1:] for l in lines[i:j] if l[:1] == '-']
                add = [l[1:] for l in lines[i:j] if l[:1] == '+']
                groups.append((before, rem, add, after))
                i = j
            else:
                i += 1
    return groups


def find_unique_seq(cur_n, seq_n):
    """Index where seq_n occurs contiguously exactly once in cur_n, else None."""
    if not seq_n:
        return None
    hits = []
    n = len(seq_n)
    first = seq_n[0]
    for k in range(len(cur_n) - n + 1):
        if cur_n[k] == first and cur_n[k:k + n] == seq_n:
            hits.append(k)
            if len(hits) > 1:
                return None
    return hits[0] if hits else None


def unique_index(cur_n, l):
    hits = [k for k, x in enumerate(cur_n) if x == l]
    return hits[0] if len(hits) == 1 else None


def place_addition(cur, path, before, add, after):
    cur_n = [norm(x) for x in cur]
    add_n = [norm(x) for x in add]
    nonblank = [a for a in add_n if a]
    structural = all(re.match(r'^(#\s*(if|ifdef|ifndef|else|elif|endif)\b.*|[{}();,]*|else|break;|return;|)$', a) or len(a) < 4 for a in add_n)
    if nonblank and not structural and find_unique_seq(cur_n, add_n) is not None:
        return None, 'ja-presente'
    L, pos, cnt = final_info(path)
    # 1) guided by FINAL: anchor = nearest preceding FINAL line unique in both files
    if L is not None and nonblank:
        k = find_unique_seq(L, add_n)
        if k is None:
            # tolerate blank-line differences: locate by first nonblank line
            f = nonblank[0]
            k = pos.get(f)
            if k is not None:
                k = k - add_n.index(f)
        if k is not None and k >= 0:
            # map current lines (unique in both files) to FINAL positions
            cc = {}
            for x in cur_n:
                cc[x] = cc.get(x, 0) + 1
            pairs = [(ci, pos[x]) for ci, x in enumerate(cur_n) if x and cc[x] == 1 and x in pos]
            kend = k + len(add_n)
            befores = [ci for ci, tp in pairs if tp < k]
            afters = [ci for ci, tp in pairs if tp >= kend]
            if befores:
                idx = max(befores) + 1
                if afters and min(afters) < idx:
                    # order in current disagrees with FINAL around this spot
                    idx = None
            elif afters:
                idx = min(afters)
            else:
                idx = None
            if idx is not None:
                # keep paragraph separation: block ending in blank goes after a blank line
                if add_n and add_n[-1] == '' and idx < len(cur_n) and cur_n[idx] == '' and (idx == 0 or cur_n[idx - 1] != ''):
                    idx += 1
                return idx, 'final'
    # 2) original context: nearest context line (either side) unique in the current file
    for d, l in enumerate(reversed(before)):
        ln = norm(l)
        if not ln:
            continue
        ci = unique_index(cur_n, ln)
        if ci is None:
            continue
        between = [norm(x) for x in before[len(before) - d:]] if d else []
        if cur_n[ci + 1:ci + 1 + d] == between:
            return ci + 1 + d, 'contexto'
        return ci + 1, 'contexto'
    for d, l in enumerate(after):
        ln = norm(l)
        if not ln:
            continue
        ci = unique_index(cur_n, ln)
        if ci is None:
            continue
        between = [norm(x) for x in after[:d]]
        if d and cur_n[ci - d:ci] == between:
            return ci - d, 'contexto-seguinte'
        return ci, 'contexto-seguinte'
    return None, 'sem-ancora'


def adapt_file(cur, path, fpatch):
    cur = list(cur)
    for before, rem, add, after in parse_groups(fpatch):
        cur_n = [norm(x) for x in cur]
        if rem:
            # try with growing trimmed context: rem plus nearest context lines
            rem_n = [norm(x) for x in rem]
            k = None
            for nb in (len(before), 1, 0):
                b = [norm(x) for x in before[len(before) - nb:]] if nb else []
                for na in (len(after), 1, 0):
                    a = [norm(x) for x in after[:na]] if na else []
                    kk = find_unique_seq(cur_n, b + rem_n + a)
                    if kk is not None:
                        k = kk + len(b)
                        break
                if k is not None:
                    break
            if k is None:
                if STRICT:
                    return None, f'{path}: linhas removidas nao encontradas'
                if any(norm(x) and norm(x) in set(cur_n) for x in rem):
                    if BUILD.search(path):
                        STATS['build-drop'] = STATS.get('build-drop', 0) + 1
                        continue
                    return None, f'{path}: linhas removidas nao encontradas'
                if add:
                    idx, how = place_addition(cur, path, before, add, after)
                    if idx is None:
                        if how == 'ja-presente':
                            continue
                        if BUILD.search(path):
                            STATS['build-drop'] = STATS.get('build-drop', 0) + 1
                            continue
                        return None, f'{path}: {how}'
                    cur[idx:idx] = add
                continue
            cur[k:k + len(rem)] = add
        else:
            idx, how = place_addition(cur, path, before, add, after)
            if idx is None:
                if how == 'ja-presente' and not STRICT:
                    continue
                if BUILD.search(path) and not STRICT:
                    STATS['build-drop'] = STATS.get('build-drop', 0) + 1
                    continue
                return None, f'{path}: {how}'
            cur[idx:idx] = add
    return cur, ''


def split_patch(patch):
    out = []
    for fpart in re.split(r'(?m)^(?=diff --git )', patch):
        m = re.match(r'diff --git a/(\S+) b/(\S+)', fpart)
        if m:
            out.append((m.group(1), m.group(2), fpart))
    return out


def index_blob(path):
    r = git('ls-files', '-s', '--', path, e=ENV)
    s = r.stdout.decode().split()
    return (s[0], s[1]) if s else (None, None)


def ngroups(d):
    out = {}
    for fp in re.split(r'(?m)^(?=diff --git )', d):
        m = re.match(r'diff --git a/\S+ b/(\S+)', fp)
        if not m:
            continue
        f = m.group(1)
        if 'new file mode' in fp.split('\n@@')[0]:
            continue
        for h in re.split(r'(?m)^(?=@@ )', fp)[1:]:
            L = h.splitlines()[1:]
            i = 0
            while i < len(L):
                if L[i][:1] in '+-':
                    j = i
                    while j < len(L) and L[j][:1] in '+-':
                        j += 1
                    b = next((norm(L[k][1:]) for k in range(i - 1, -1, -1) if L[k][:1] == ' ' and norm(L[k][1:])), None)
                    a = next((norm(L[k][1:]) for k in range(j, len(L)) if L[k][:1] == ' ' and norm(L[k][1:])), None)
                    out.setdefault((f, tuple(norm(x) for x in L[i:j])), []).append((b, a, [x[1:] for x in L[i:j] if x[:1] == '+']))
                    i = j
                else:
                    i += 1
    return out


def final_neigh(path, add):
    L, pos, cnt = final_info(path)
    if L is None:
        return None
    add_n = [norm(x) for x in add]
    k = find_unique_seq(L, add_n)
    if k is None:
        nb = [a for a in add_n if a and a in pos]
        if not nb:
            return None
        k = pos[nb[0]] - add_n.index(nb[0])
    e = k + len(add_n)
    b = next((L[t] for t in range(k - 1, -1, -1) if L[t]), None)
    a = next((L[t] for t in range(e, len(L)) if L[t]), None)
    return b, a


def neighbours_ok(c, head, tree):
    # Rule: a side (before/after) is constrained when the original neighbour
    # line exists in the pre-apply file. A constrained side must match the
    # original or the FINAL neighbour. Blocks without unique lines (only
    # preprocessor/braces/blank) need both sides constrained and matching.
    orig = ngroups(git('diff', '-U3', c + '^', c).stdout.decode('utf8', 'replace'))
    new = ngroups(git('diff', '-U3', head, tree).stdout.decode('utf8', 'replace'))
    cache = {}
    for k, v in new.items():
        ov = orig.get(k, [])
        if k[0] not in cache:
            r = git('show', f'{head}:{k[0]}')
            cache[k[0]] = set(norm(x) for x in r.stdout.decode('utf8', 'replace').splitlines()) if r.returncode == 0 else set()
        pre = cache[k[0]]
        for b, a, add in v:
            if any(b == x[0] and a == x[1] for x in ov):
                continue
            fn = final_neigh(k[0], add) if add else None
            okb = any(b == x[0] for x in ov) or (fn is not None and b == fn[0])
            oka = any(a == x[1] for x in ov) or (fn is not None and a == fn[1])
            if okb and oka:
                continue
            structural = all(re.match(r'^(#\s*(if|ifdef|ifndef|else|elif|endif)\b.*|[{}();,]*|else|break;|return;|)$', x[1:]) or len(x[1:]) < 4 for x in k[1])
            if not ov:
                return False, f'{k[0]}: bloco sem correspondente no original'
            bcons = any(x[0] in pre for x in ov if x[0])
            acons = any(x[1] in pre for x in ov if x[1])
            if fn is None or find_unique_seq(final_info(k[0])[0] or [], [norm(x) for x in add]) is None:
                return False, f'{k[0]}: bloco ausente no final com vizinhos diferentes'
            if structural and not (okb and oka):
                return False, f'{k[0]}: bloco estrutural com vizinhos diferentes'
            if (bcons and not okb) or (acons and not oka):
                return False, f'{k[0]}: vizinhos nao conferem'
    return True, ''


def apply_commit(c):
    patch = git('diff', '--binary', '--full-index', c + '^', c).stdout
    if not patch.strip():
        return False, 'vazio', ''
    head_tree = git('write-tree', e=ENV).stdout.decode().strip()
    for C in ('3', '2', '1'):
        if git('apply', '--cached', '-C' + C, '-', inp=patch, e=ENV).returncode == 0:
            t = git('write-tree', e=ENV).stdout.decode().strip()
            if placement_ok(git('diff', '-U5', head_tree, t).stdout.decode('utf8', 'replace'))[0]:
                return True, '', '-C' + C
            git('read-tree', head_tree, e=ENV, check=True)
            break
    # per-file
    mode_used = 'adapt'
    text = patch.decode('utf8', 'replace')
    for a, b, fpart in split_patch(text):
        fb = fpart.encode('utf8')
        ok = False
        before_tree = git('write-tree', e=ENV).stdout.decode().strip()
        for C in ('3', '2', '1'):
            if git('apply', '--cached', '-C' + C, '-', inp=fb, e=ENV).returncode == 0:
                t = git('write-tree', e=ENV).stdout.decode().strip()
                if placement_ok(git('diff', '-U5', before_tree, t).stdout.decode('utf8', 'replace'))[0]:
                    ok = True
                else:
                    git('read-tree', before_tree, e=ENV, check=True)
                break
        if ok:
            continue
        hdr = fpart.split('\n@@')[0]
        if 'GIT binary patch' in fpart:
            return False, f'{b}: binario', ''
        if not STRICT and b.startswith('arch/arm/configs/') and final_info(b)[0] is None and index_blob(b)[1] is None:
            STATS['defconfig-drop'] = STATS.get('defconfig-drop', 0) + 1
            continue
        if 'new file mode' in hdr:
            mode, sha = index_blob(b)
            r = git('ls-tree', c, '--', b)
            if sha is not None and STRICT:
                return False, f'{b}: ja existe', ''
            if sha is not None:
                m_, t_, s_ = r.stdout.decode().split('\t')[0].split()
                git('update-index', '--cacheinfo', f'{m_},{s_},{b}', e=ENV, check=True)
                STATS['substitui'] = STATS.get('substitui', 0) + 1
                OVERWRITTEN.add(b)
                continue
            m_, t_, s_ = r.stdout.decode().split('\t')[0].split()
            git('update-index', '--add', '--cacheinfo', f'{m_},{s_},{b}', e=ENV, check=True)
            continue
        if 'deleted file mode' in hdr:
            git('update-index', '--force-remove', '--', a, e=ENV)
            continue
        if a != b:
            return False, f'{a}->{b}: renomeado', ''
        mode, sha = index_blob(b)
        if sha is None:
            return False, f'{b}: nao existe', ''
        content = git('cat-file', 'blob', sha).stdout.decode('utf8', 'surrogateescape')
        trail = content.endswith('\n')
        cur = content.split('\n')
        if trail:
            cur = cur[:-1]
        new, why = adapt_file(cur, b, fpart)
        if new is None:
            return False, why, ''
        data = '\n'.join(new) + ('\n' if trail else '')
        nsha = git('hash-object', '-w', '--stdin', inp=data.encode('utf8', 'surrogateescape')).stdout.decode().strip()
        git('update-index', '--cacheinfo', f'{mode},{nsha},{b}', e=ENV, check=True)
    return True, '', mode_used


def main():
    cands = [l.strip() for l in open(candf) if l.strip()]
    head = git('rev-parse', base).stdout.decode().strip()
    git('read-tree', head, e=ENV, check=True)
    applied, rej = [], {}
    pending = cands
    for p in range(3):
        nxt = []
        for c in pending:
            STATS.clear(); OVERWRITTEN.clear()
            ok, why, how = apply_commit(c)
            if STATS:
                how = how + ' ' + ','.join(f'{k}={v}' for k, v in sorted(STATS.items()))
            if not ok:
                git('read-tree', head, e=ENV, check=True)
                nxt.append(c); rej[c] = why
                continue
            tree = git('write-tree', e=ENV).stdout.decode().strip()
            if tree == git('rev-parse', head + '^{tree}').stdout.decode().strip():
                git('read-tree', head, e=ENV, check=True)
                nxt.append(c); rej[c] = 'sem efeito'
                continue
            d = git('diff', '-U5', head, tree).stdout.decode('utf8', 'replace')
            good, w2 = placement_ok(d)
            if good:
                good, w2 = neighbours_ok(c, head, tree)
            if not good:
                git('read-tree', head, e=ENV, check=True)
                nxt.append(c); rej[c] = 'posicao: ' + w2
                continue
            f = lambda fmt: git('log', '-1', '--format=' + fmt, '--date=raw', c).stdout.decode().strip()
            msg = git('log', '-1', '--format=%B', c).stdout.decode('utf8', 'surrogateescape').rstrip('\n') + \
                '\n(cherry picked from commit %s)\n' % c
            ce = dict(os.environ, GIT_AUTHOR_NAME=f('%an'), GIT_AUTHOR_EMAIL=f('%ae'), GIT_AUTHOR_DATE=f('%ad'),
                      GIT_COMMITTER_NAME=f('%cn'), GIT_COMMITTER_EMAIL=f('%ce'), GIT_COMMITTER_DATE=f('%cd'))
            n = subprocess.run(['git', '-C', R, 'commit-tree', tree, '-p', head],
                               input=msg.encode('utf8', 'surrogateescape'), capture_output=True, env=ce).stdout.decode().strip()
            head = n
            applied.append((c, n, how)); rej.pop(c, None)
        print(f'passada {p}: aplicados {len(applied)}, pendentes {len(nxt)}', flush=True)
        if len(nxt) == len(pending):
            break
        pending = nxt
    open(outp + '_applied.tsv', 'w').write(''.join(f'{c}\t{n}\t{h}\n' for c, n, h in applied))
    open(outp + '_failed.tsv', 'w').write(''.join(f'{c}\t{rej.get(c, "")}\n' for c in pending))
    open(outp + '_head', 'w').write(head + '\n')
    print('HEAD', head)



