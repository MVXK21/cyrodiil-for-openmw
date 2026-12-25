"""Is there paving, a platform, a floor or a step over this spot of soil? Plants that we add must not grow through it. Oblivion's own trees are not asked: they stand in
planters and in holes of the paving. Looks at the real triangles of building models, straight up from the ground.
Developers: python pave.py ../Cyrodiil/CyrodiilWorld.esm lists the added plants of a finished world that do."""
import collections,math,os,pickle,re,struct,sys
import obnif,collide,config
LOW,HIGH=-15,200 # how far below and above the ground a floor counts
CELL=64;_b=None;_m=None;_new=0;CACHE=config.WORK+'/pave.pickle'
def flats(m):
    "The level triangles of a model, by squares of its own ground plan."
    global _b,_m,_new
    if _m is None:
        _m={}
        if os.path.exists(CACHE):
            with open(CACHE,'rb') as f:k,d=pickle.load(f)
            if k==collide.stamp():_m=d
    if m not in _m:
        _b=_b or obnif.Bsa();b=_b.get(m);g=obnif.tris(b)[0] if b else None;q=collections.defaultdict(list);_new+=1
        for P,tr in g or ():
            for a,c,d in tr:
                a,c,d=P[a],P[c],P[d];u=[c[i]-a[i] for i in range(3)];v=[d[i]-a[i] for i in range(3)];n=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]);l=math.sqrt(sum(x*x for x in n))
                if l<1e-6 or abs(n[2])/l<.6:continue
                X=[p[0] for p in(a,c,d)];Y=[p[1] for p in(a,c,d)]
                for i in range(int(min(X)//CELL),int(max(X)//CELL)+1):
                    for j in range(int(min(Y)//CELL),int(max(Y)//CELL)+1):q[i,j].append((a,c,d))
        _m[m]=dict(q)
    return _m[m]
def save():
    if _new:
        with open(CACHE+'.tmp','wb') as f:pickle.dump((collide.stamp(),_m),f)
        os.replace(CACHE+'.tmp',CACHE)
class Paving:
    def __init__(s,refs): # refs: (world, model, (x,y,z,rx,ry,rz), scale), as for collide.Buildings
        s.g=collections.defaultdict(list);D=collide.voxels(sorted({r[1] for r in refs}))
        for w,m,(x,y,q,rx,ry,rz),sc in refs:
            if not D.get(m):continue
            _,lo,hi=D[m];M=collide.rot(rx,ry,rz);c=[tuple(sum(M[a][k]*p[k]*sc for k in range(3))+(x,y,q)[a] for a in range(3)) for p in((i,j,l) for i in(lo[0],hi[0]) for j in(lo[1],hi[1]) for l in(lo[2],hi[2]))]
            L=[min(p[a] for p in c) for a in range(3)];H=[max(p[a] for p in c) for a in range(3)]
            for i in range(int(L[0]//512),int(H[0]//512)+1):
                for j in range(int(L[1]//512),int(H[1]//512)+1):s.g[w,i,j].append((L,H,m,M,(x,y,q),sc))
    def over(s,w,x,y,g,r=25):
        "Height of a floor over (or level with) the ground g at this spot or r units beside it, else None."
        for L,H,m,M,o,sc in s.g.get((w,int(x//512),int(y//512)),()):
            if not(L[0]-r<x<H[0]+r and L[1]-r<y<H[1]+r and L[2]<g+HIGH and H[2]>g+LOW):continue
            F=flats(m)
            for a,b in((0,0),(r,0),(-r,0),(0,r),(0,-r)):
                h=s.hit(F,M,o,sc,x+a,y+b,g)
                if h is not None:s.last=m;return h
        return None
    @staticmethod
    def hit(F,M,o,sc,x,y,g):
        # the upright line through the spot, in the model's own space: from its foot, one step up is M's third row
        d=(x-o[0],y-o[1],g-o[2]);p=[sum(M[k][i]*d[k] for k in range(3))/sc for i in range(3)];u=[M[2][i]/sc for i in range(3)]
        steps=(0,) if abs(u[0])+abs(u[1])<1e-4 else range(LOW,HIGH+1,int(CELL/2)) # a leaning model: the line passes over several squares
        for t in dict.fromkeys(q for k in steps for q in F.get((int((p[0]+u[0]*k)//CELL),int((p[1]+u[1]*k)//CELL)),())):
            a,b,c=t;e=[b[i]-a[i] for i in range(3)];f=[c[i]-a[i] for i in range(3)]
            n=(u[1]*f[2]-u[2]*f[1],u[2]*f[0]-u[0]*f[2],u[0]*f[1]-u[1]*f[0]);q=sum(e[i]*n[i] for i in range(3))
            if abs(q)<1e-9:continue
            v=[p[i]-a[i] for i in range(3)];s=sum(v[i]*n[i] for i in range(3))/q
            if not 0<=s<=1:continue
            k=(v[1]*e[2]-v[2]*e[1],v[2]*e[0]-v[0]*e[2],v[0]*e[1]-v[1]*e[0]);t_=sum(u[i]*k[i] for i in range(3))/q
            if t_<0 or s+t_>1:continue
            z=sum(f[i]*k[i] for i in range(3))/q
            if LOW<=z<=HIGH:return g+z
        return None
if __name__=='__main__':
    import tes4,json,time;from tes4 import z;t0=time.time()
    R=tes4.load(sys.argv[1]);B={r.id:r for r in R};LIFT=json.load(open(config.DATA+'/treelift.json'));refs=[];pl=[];W={r.id:z(r.d()[b'EDID']) for r in R if r.type=='WRLD'}
    for r in R:
        if r.type!='REFR' or not r.world:continue
        d=r.d();b=B.get(struct.unpack('<I',d[b'NAME'])[0]);p=struct.unpack('<6f',d[b'DATA']);s=struct.unpack('<f',d[b'XSCL'])[0] if b'XSCL' in d else 1.
        if not b:continue
        e=z(b.d().get(b'EDID',b''));m=z(b.d().get(b'MODL',b'')).lower()
        if e.startswith('PCT_'):pl.append((r,e[4:],p,s))
        elif b.type in('STAT','DOOR','ACTI') and re.match('architecture|dungeons',m):refs.append((r.world,m,p,s))
    P=Paving(refs);C=collections.Counter();L=[]
    for r,m,p,s in pl:
        kind='grass' if r.id>=0xD00000 else 'ours' if r.id>=0xA00000 else "Oblivion's own"
        g=p[2]-LIFT.get(m,0)*s if m in LIFT else p[2]
        h=P.over(r.world,p[0],p[1],g)
        if h is not None:C[kind,W[r.world]]+=1;L.append((kind,W[r.world],'%06x'%r.id,m,[round(v) for v in p[:2]],'ground',round(g),'floor',round(h),P.last.split('\\')[-1]))
    save();print('buildings',len(refs),'plants',len(pl),'through a floor',sum(C.values()),'%.0f s'%(time.time()-t0))
    for k,n in sorted(C.items()):print(' ',*k,n)
    for l in L:
        if l[0]!='grass' or '-a' in sys.argv:print(*l)
