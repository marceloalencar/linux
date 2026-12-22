# resolve every conflict in given files as theirs + ours (new class goes before GPU entries)
import sys,re
for p in sys.argv[1:]:
    s=open(p).read()
    while '<<<<<<< ' in s:
        i=s.index('<<<<<<< '); m=s.index('\n=======\n',i); e=s.index('\n',s.index('\n>>>>>>> ',m)+1)+1
        ours=s[s.index('\n',i)+1:m+1]; theirs=s[m+9:s.index('\n>>>>>>> ',m)+1]
        s=s[:i]+theirs+ours+s[e:]
    open(p,'w').write(s)
