"""Reads the log of the test 'deer': who moves by jerks? python tests/deer.py LOG [record to print in full]"""
import sys,collections,math,statistics as S
D=collections.defaultdict(list)
for l in open(sys.argv[1],encoding='utf8',errors='replace'):
    if '\tDE;' in l:
        q=l.split('DE;')[1].strip().split(';');D[q[0],q[1]].append((float(q[2]),float(q[3]),*map(float,q[4:8]),q[8],float(q[9]),float(q[10]),q[11],float(q[12])))
A=collections.defaultdict(list)
for (i,r),L in D.items():
    a=dict(n=len(L),move=[],jump=0,rise=0,snap=0,change=0,back=0,air=0,off=[]);pr=None
    for p,q in zip(L,L[1:]):
        dt=q[0]-p[0]
        if not 0<dt<.3:continue
        dx,dy,dz=(q[k]-p[k] for k in(2,3,4));h=math.hypot(dx,dy);v=h/dt;dy_=abs((q[5]-p[5]+math.pi)%(2*math.pi)-math.pi)
        if h>.3:a['move'].append(v)
        if v>2.5*max(q[8],p[8],20) and h>8:a['jump']+=1
        if abs(dz)>12 and abs(dz)>1.5*h:a['rise']+=1
        if dy_/dt>8:a['snap']+=1
        if p[6]!=q[6]:a['change']+=1
        if q[9]!='true':a['air']+=1
        if q[10]>-900:a['off'].append(q[10])
        if h>1 and pr and (dx*pr[0]+dy*pr[1])<-.3*h*math.hypot(*pr):a['back']+=1
        if h>1:pr=dx,dy
    A[r].append(a)
print('%-28s %3s %6s %5s %5s | per creature-minute: jump rise snap change back air%% | height'%('record','n','min','vmed','vmax'))
for r,l in sorted(A.items()):
    m=sum(a['n'] for a in l)*.05/60;v=[x for a in l for x in a['move']];o=[x for a in l for x in a['off']] or [0]
    print('%-28s %3d %6.1f %5.0f %5.0f | %5.1f %5.1f %5.1f %5.1f %5.1f %4.0f%% | %4.0f..%4.0f'%(r,len(l),m,S.median(v or [0]),max(v or [0]),*(sum(a[k] for a in l)/m for k in('jump','rise','snap','change','back')),100*sum(a['air'] for a in l)/max(1,sum(a['n'] for a in l)),min(o),max(o)))
if len(sys.argv)>2:
    k=next(k for k in D if sys.argv[2] in k[1])if len(sys.argv)<4 else [k for k in D if sys.argv[2] in k[1]][int(sys.argv[3])]
    for q in D[k][:900]:print('%.2f fr%.4f  %.1f %.1f %.1f yaw %.2f  %s %.2f  sp%.0f %s off %.1f'%q)
