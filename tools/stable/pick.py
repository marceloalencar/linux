#!/usr/bin/env python3
# pick.py FILE CHOICES : resolve diff3 conflict blocks in order; choice o=ours t=theirs b=base
import sys,re
f=sys.argv[1]; ch=list(sys.argv[2]) if len(sys.argv)>2 else []
L=open(f,encoding='utf8',errors='surrogateescape').read().split('\n')
out=[];i=0;k=0
while i<len(L):
    if L[i].startswith('<<<<<<< '):
        o=[];b=[];t=[];cur=o;i+=1
        while not L[i].startswith('>>>>>>> '):
            if L[i].startswith('||||||| '): cur=b
            elif L[i]=='=======' : cur=t
            else: cur.append(L[i])
            i+=1
        c=ch[k] if k<len(ch) else (ch[-1] if ch else 't'); k+=1
        out+={'o':o,'t':t,'b':b,'x':o+t,'y':t+o}[c]
    else: out.append(L[i])
    i+=1
open(f,'w',encoding='utf8',errors='surrogateescape').write('\n'.join(out))
print(f,'blocks',k)
