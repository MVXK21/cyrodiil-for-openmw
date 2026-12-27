"""How evenly do creatures move? In Morrowind's format the animation itself carries a creature forward. python tests/gait.py FILE.kf ... prints, for each kind of walking and running,
the average speed and the slowest and fastest moment of the loop, as a share of the average."""
import struct,sys,math
def kf(fn):
    b=open(fn,'rb').read();p=b.index(b'\n')+1;ver,n=struct.unpack_from('<II',b,p);p+=8
    if ver!=0x04000002:raise ValueError('version %x'%ver)
    u=lambda f:None
    def rd(f):
        nonlocal p
        v=struct.unpack_from('<'+f,b,p);p+=struct.calcsize('<'+f);return v if len(v)>1 else v[0]
    def st():
        nonlocal p
        l=rd('I');s=b[p:p+l].decode('cp1252');p+=l;return s
    B=[]
    def keys(c,w): # key times and values; w: numbers in a value
        nonlocal p
        if not c:return 0,[],0
        t=rd('I');k=w*{1:1,2:3,3:1}[t]+(3 if t==3 else 0) if not(w==4 and t==2) else 4;o=[];q=p
        for _ in range(c):o.append(struct.unpack_from('<%df'%(1+k),b,p));p+=4*(1+k)
        return t,o,q
    for i in range(n):
        T=st();d={'T':T}
        if T=='NiSequenceStreamHelper':st();rd('ii')
        elif T=='NiTextKeyExtraData':rd('iI');c=rd('I');d['keys']=[(rd('f'),st()) for _ in range(c)]
        elif T=='NiStringExtraData':rd('iI');d['s']=st()
        elif T=='NiKeyframeController':d['next'],fl,f,ph,a,z,tg=rd('iHffffi');d['ctl']=(fl,f,ph,a,z);d['data']=rd('i')
        elif T=='NiKeyframeData':
            c=rd('I')
            if c:
                t=struct.unpack_from('<I',b,p)[0]
                if t==4:
                    p+=4
                    p+=0
                    for _ in range(3):
                        rd('') if 0 else None
                        m=rd('I');keys(m,1)
                else:keys(c,4)
            c=rd('I');d['tr']=keys(c,3);c=rd('I');keys(c,1)
        else:raise ValueError(T)
        B.append(d)
    return b,B
def order(B): # controllers and names of bones run side by side
    names=[d['s'] for d in B if d['T']=='NiStringExtraData'];ctl=[d for d in B if d['T']=='NiKeyframeController'];return dict(zip(names,ctl))
def at(tk,t):
    ty,k,_=tk
    if t<=k[0][0]:return k[0][1:4]
    for a,c in zip(k,k[1:]):
        if t<=c[0]:
            f=(t-a[0])/(c[0]-a[0]) if c[0]>a[0] else 1
            if ty==2:
                h=(2*f**3-3*f*f+1,f**3-2*f*f+f,-2*f**3+3*f*f,f**3-f*f)
                return tuple(h[0]*a[1+i]+h[1]*a[7+i]+h[2]*c[1+i]+h[3]*c[4+i] for i in range(3))
            return tuple(a[1+i]+f*(c[1+i]-a[1+i]) for i in range(3))
    return k[-1][1:4]
def loops(B):
    T=next(d['keys'] for d in B if d['T']=='NiTextKeyExtraData');o={}
    for t,s in T:
        for l in s.replace('\r','\n').split('\n'):
            l=l.strip().lower()
            if ': ' in l or ':' in l:
                g,e=l.split(':',1);o[g.strip(),e.strip()]=t
    r={}
    for g in {g for g,_ in o}:
        a=o.get((g,'loop start'),o.get((g,'start')));z=o.get((g,'loop stop'),o.get((g,'stop')))
        if a is not None and z is not None and z>a:r[g]=(a,z,o.get((g,'start')),o.get((g,'stop')))
    return r
def gaits(fn):
    b,B=kf(fn);R=order(B);root=next((R[n] for n in('Bip01','Root Bone','root bone','bip01') if n in R),None)
    if not root or not B[root['data']]['tr'][1]:return {}
    k=B[root['data']]['tr'];o={}
    for g,(a,z,s,e) in loops(B).items():
        if g in('walkforward','runforward','swimwalkforward','swimrunforward'):
            N=24;P=[at(k,a+(z-a)*i/N) for i in range(N+1)];tot=math.hypot(P[-1][0]-P[0][0],P[-1][1]-P[0][1])
            f=[(P[-1][i]-P[0][i])/tot if tot else 0 for i in(0,1)];v=[((q[0]-p[0])*f[0]+(q[1]-p[1])*f[1])*N/(z-a) for p,q in zip(P,P[1:])];m=tot/(z-a)
            o[g]=(m,min(v),max(v),z-a,sum(1 for q in k[1] if a<=q[0]<=z))
    return o
if __name__=='__main__':
    for fn in sys.argv[1:]:
        try:
            for g,(m,lo,hi,d,c) in sorted(gaits(fn).items()):print('%-24s %-16s speed %6.1f  slowest %5.0f%% fastest %5.0f%%  loop %.2f s, %d keys'%(fn.replace('\\','/').split('/')[-1],g,m,100*lo/m if m else 0,100*hi/m if m else 0,d,c))
        except Exception as e:print(fn.split('/')[-1],'?',repr(e)[:90])
