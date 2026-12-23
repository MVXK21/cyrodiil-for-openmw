"""Does a tree run through a building? Buildings become shells of 48-unit voxels (from their real meshes, cached), trees become points
sampled over their trunk and leaf triangles."""
import hashlib,struct,re,os,math,pickle,random,collections,time
from multiprocessing import Pool
import obnif,config,hidden
from tes4 import z
V=48;CACHE=config.WORK+'/voxels.pickle';_b=None
def key(x,y,q):return (int(x//V)+2048)<<24|(int(y//V)+2048)<<12|(int(q//V)+2048)
def sample(a,b,c,step):
    n=max(1,int(max(math.dist(a,b),math.dist(b,c),math.dist(a,c))/step)+1)
    for i in range(n+1):
        for j in range(n+1-i):
            u,w=i/n,j/n;yield tuple(a[k]+(b[k]-a[k])*u+(c[k]-a[k])*w for k in range(3))
def voxelise(m):
    global _b
    _b=_b or obnif.Bsa();d=_b.get(m)
    if not d:return m,None
    try:g,_=obnif.tris(d)
    except Exception:g=None
    if not g:return m,None
    s=set();P=[p for v,_ in g for p in v]
    for v,t in g:
        for i,j,k in t:
            for x,y,q in sample(v[i],v[j],v[k],V*.8):s.add(key(x,y,q))
    return m,(s,[min(p[a] for p in P) for a in range(3)],[max(p[a] for p in P) for a in range(3)])
def stamp():
    "Changes whenever the mesh archive or the code that reads it does, so an old cache is never used by mistake."
    s=os.stat(obnif.BSA);h=hashlib.sha1(b'%d'%s.st_size)
    for f in(__file__,obnif.__file__):h.update(open(f,'rb').read().replace(b'\r',b''))
    return h.hexdigest()
def voxels(models,procs=1):
    D={}
    if os.path.exists(CACHE):
        with open(CACHE,'rb') as f:k,D=pickle.load(f)
        if k!=stamp():D={}
    todo=[m for m in models if not D.get(m)] # unreadable ones are tried again
    if todo:
        if procs>1: # only from this file's own main: on Windows every worker runs the main script again
            with Pool(procs) as p:D.update(p.imap_unordered(voxelise,todo,8))
        else:D.update(map(voxelise,todo))
        with open(CACHE+'.tmp','wb') as f:pickle.dump((stamp(),D),f)
        os.replace(CACHE+'.tmp',CACHE)
    return D
def used(R):
    "Models of every visible building piece in Cyrodiil and its city worlds."
    HID=hidden.hidden(R);B={r.id:r for r in R if r.type in('STAT','DOOR','ACTI')};W={r.id for r in R if r.type=='WRLD' and r.d().get(b'WNAM')==struct.pack('<I',0x3c)}|{0x3c};n=set()
    for r in R:
        if r.type=='REFR' and r.world in W and r.id not in HID:n.add(struct.unpack('<I',r.d()[b'NAME'])[0])
    return sorted(m for m in {z(B[i].d().get(b'MODL',b'\0')).lower() for i in n if i in B} if re.match(r'architecture|dungeons',m))
def rot(rx,ry,rz):  # engine order for objects: about -Z, then -Y, then -X
    cx,sx,cy,sy,cz,sz=math.cos(rx),math.sin(rx),math.cos(ry),math.sin(ry),math.cos(rz),math.sin(rz)
    Z=((cz,sz,0),(-sz,cz,0),(0,0,1));Y=((cy,0,-sy),(0,1,0),(sy,0,cy));X=((1,0,0),(0,cx,sx),(0,-sx,cx))
    mul=lambda A,B:tuple(tuple(sum(A[i][k]*B[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    return mul(X,mul(Y,Z))
class Buildings:
    def __init__(s,refs):  # refs: (world,model,(x,y,z,rx,ry,rz),scale)
        D=voxels(sorted({r[1] for r in refs}));s.g=collections.defaultdict(list);s.skipped=collections.Counter()
        for w,m,(x,y,q,rx,ry,rz),sc in refs:
            if not D.get(m):s.skipped[m]+=1;continue
            vox,lo,hi=D[m];M=rot(rx,ry,rz)
            c=[tuple(sum(M[a][k]*(p[k])*sc for k in range(3))+(x,y,q)[a] for a in range(3)) for p in((i,j,l) for i in(lo[0],hi[0]) for j in(lo[1],hi[1]) for l in(lo[2],hi[2]))]
            L=[min(p[a] for p in c)-V for a in range(3)];H=[max(p[a] for p in c)+V for a in range(3)];e=(L,H,vox,M,(x,y,q),sc)
            for i in range(int(L[0]//1024),int(H[0]//1024)+1):
                for j in range(int(L[1]//1024),int(H[1]//1024)+1):s.g[w,i,j].append(e)
    def near(s,w,x,y,r,z0=-1e9,z1=1e9):
        o={}
        for i in range(int((x-r)//1024),int((x+r)//1024)+1):
            for j in range(int((y-r)//1024),int((y+r)//1024)+1):
                for e in s.g.get((w,i,j),()):
                    L,H=e[0],e[1]
                    if L[0]<x+r and H[0]>x-r and L[1]<y+r and H[1]>y-r and L[2]<z1 and H[2]>z0:o[id(e)]=e
        return list(o.values())
    @staticmethod
    def hit(E,p):
        for L,H,vox,M,o,sc in E:
            if L[0]<p[0]<H[0] and L[1]<p[1]<H[1] and L[2]<p[2]<H[2]:
                a=[(p[i]-o[i])/sc for i in range(3)]
                if key(*(sum(M[k][i]*a[k] for k in range(3)) for i in range(3))) in vox:return True
        return False
def treepoints(path,seed=1):
    """(trunk points, leaf points, reach, height) of a Tamriel Data mesh, in model space with the base at z=0."""
    b=config.mesh(path)
    if b is None:return None
    S=[];T=((0,0,0),(1,0,0,0,1,0,0,0,1),1)
    for m in re.finditer(rb'\x0a\0\0\0NiTriShape|\x0e\0\0\0NiTriShapeData|\x0b\0\0\0NiTriStrips|\x0f\0\0\0NiTriStripsData',b):
        n=m.group()[4:];e=m.end()
        if b[e:e+4]==b'Data':continue
        try:
            if not n.endswith(b'Data'):
                l=struct.unpack_from('<I',b,e)[0]
                if l>200:continue
                o=e+4+l+10;T=(struct.unpack_from('<3f',b,o),struct.unpack_from('<9f',b,o+12),struct.unpack_from('<f',b,o+48)[0]);continue
            k,has=struct.unpack_from('<HI',b,e)
            if not has or not k:continue
            v=struct.unpack_from('<%df'%(3*k),b,e+6);o=e+6+12*k
            h=struct.unpack_from('<I',b,o)[0];o+=4+(12*k if h else 0)+16
            h=struct.unpack_from('<I',b,o)[0];o+=4+(16*k if h else 0)
            u,h=struct.unpack_from('<HI',b,o);o+=6+(8*k*(u&63) if h else 0)
            nt=struct.unpack_from('<H',b,o)[0];o+=2;tr=[]
            if n==b'NiTriShapeData':
                o+=4;q=struct.unpack_from('<%dH'%(3*nt),b,o);tr=[q[i:i+3] for i in range(0,3*nt,3)]
            else:
                ns=struct.unpack_from('<H',b,o)[0];ln=struct.unpack_from('<%dH'%ns,b,o+2);o+=2+2*ns
                for l in ln:q=struct.unpack_from('<%dH'%l,b,o);o+=2*l;tr+=[q[i:i+3] for i in range(l-2)]
        except struct.error:continue
        t,r,s=T;P=[tuple(t[a]+s*(r[3*a]*v[i]+r[3*a+1]*v[i+1]+r[3*a+2]*v[i+2]) for a in range(3)) for i in range(0,3*k,3)]
        if tr and all(i<k for x in tr for i in x):S.append((P,tr))
    if not S:return None
    lo=min(p[2] for P,_ in S for p in P);rnd=random.Random(seed);trunk=[];leaf=[]
    for P,tr in S:
        base=min(p[2] for p in P)-lo<60;pts=[q for a,b_,c in tr for q in sample(P[a],P[b_],P[c],45)]
        (trunk if base else leaf).extend(pts)
    if not leaf:leaf=trunk
    thin=lambda l,n:rnd.sample(l,n) if len(l)>n else l
    # one point per 40-unit box first, so dense detail does not crowd out the rest
    uniq=lambda l:list({(int(p[0]//40),int(p[1]//40),int(p[2]//40)):p for p in l}.values())
    trunk=thin(uniq(trunk),600);leaf=thin(uniq(leaf),220);A=trunk+leaf
    return trunk,leaf,max(math.hypot(p[0],p[1]) for p in A),max(p[2] for p in A)-lo
if __name__=='__main__': # step 1 of the build
    import tes4
    config.ready();t=time.time();m=used(tes4.load());D=voxels(m,min(8,os.cpu_count() or 1));bad=[k for k in m if not D.get(k)]
    print('building models',len(m),'unreadable',len(bad),'%.0f s'%(time.time()-t))
    if bad:raise SystemExit('These building models cannot be read, so trees could run through them: '+', '.join(bad[:20]))
