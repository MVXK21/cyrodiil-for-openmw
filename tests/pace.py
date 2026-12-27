"""Log of the test deer: how fast does each kind go, how fast should it, and how fast does its animation play? python tests/pace.py LOG"""
import sys,collections,math,statistics as S
D=collections.defaultdict(list)
for l in open(sys.argv[1],encoding='utf8',errors='replace'):
    if '\tDE;' in l:
        q=l.split('DE;')[1].strip().split(';');D[q[0],q[1]].append((float(q[2]),float(q[4]),float(q[5]),q[8],float(q[9]),float(q[10])))
R=collections.defaultdict(lambda:[0,0,0,0,[]])
for (i,r),L in D.items():
    for p,q in zip(L,L[1:]):
        dt=q[0]-p[0]
        if 0<dt<.3 and p[3]==q[3] and p[3] in('walkforward','runforward','swimwalkforward') and p[5]>5 and q[5]>5:
            a=R[r,p[3]];a[0]+=dt;a[1]+=math.hypot(q[1]-p[1],q[2]-p[2]);a[2]+=q[5]*dt
            if q[4]>p[4]:a[3]+=dt;a[4].append((q[4]-p[4])/dt)
for k,a in sorted(R.items()):
    if a[0]>1:print('%-26s %-16s %5.1f s  goes %5.0f  should %5.0f  animation x%.2f'%(*k,a[0],a[1]/a[0],a[2]/a[0],S.median(a[4] or [0])))
