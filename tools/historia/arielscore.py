import subprocess, sys, re
R='/home/user/linux'
def g(*a): return subprocess.run(['git','-C',R]+list(a),capture_output=True).stdout.decode('utf8','replace')
A=S_ARIEL='/tmp/claude-0/s/726407945954/scratchpad/ariel'
def ga(*a): return subprocess.run(['git','-C',A]+list(a),capture_output=True).stdout.decode('utf8','replace')
cache={}
import re as _re
def mp(p):
    for a,b in [('drivers/media/i2c/soc_camera/','drivers/media/video/'),('drivers/media/platform/soc_camera/','drivers/media/video/'),
                ('drivers/media/v4l2-core/','drivers/media/video/'),('drivers/media/common/siano/','drivers/media/dvb/siano/'),
                ('drivers/media/usb/siano/','drivers/media/dvb/siano/'),('drivers/media/mmc/siano/','drivers/media/dvb/siano/'),
                ('drivers/media/i2c/','drivers/media/video/'),('drivers/media/platform/','drivers/media/video/'),
                ('drivers/media/usb/','drivers/media/video/')]:
        if p.startswith(a): return b+p[len(a):]
    return p
def lines(ref,path):
    k=(ref,path)
    if k not in cache: cache[k]=set(''.join(l.split()) for l in g('show',f'{ref}:{path}').splitlines())
    return cache[k]
hist=set(g('log','--format=%s','sm-t110-split~1').splitlines())
for c in sys.stdin.read().split():
    subj=ga('log','-1','--format=%s',c).strip()
    if subj in hist: continue
    d=ga('show','--format=',c)
    tot=new=old=0; rem=gone=0
    for f in re.split(r'(?m)^(?=diff --git )', d):
        if not f.startswith('diff --git'): continue
        path=mp(f.split()[3][2:])
        T=lines('sm-t110-split',path); P=lines('sm-t110-split~1',path)
        for l in f.splitlines():
            if l.startswith('+') and not l.startswith('+++'):
                a=''.join(l[1:].split())
                if len(a)<4: continue
                tot+=1
                if a in T and a not in P: new+=1
                elif a in P: old+=1
            elif l.startswith('-') and not l.startswith('---'):
                a=''.join(l[1:].split())
                if len(a)<4: continue
                rem+=1; gone+= a not in T
    if tot and new/tot>=0.3:
        print(f"{c[:12]}\t{new}/{tot}\tant={old}\trem_gone={gone}/{rem}\t{ga('log','-1','--format=%ad %an','--date=short',c).strip()} | {subj}")
