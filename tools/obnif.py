"""Reads Oblivion building meshes out of the BSA and returns their triangles in model space.
NIF 20.0.0.x has no block sizes, so blocks are located by their shape (orthonormal rotation, vertex count that matches the bounding sphere)
and the result is only trusted when the number found equals the number of blocks the file header lists."""
import struct,re,zlib,math,threading
import config
BSA=config.need(config.OBLIVION,'Oblivion - Meshes.bsa')
class Bsa:
    def __init__(s,fn=BSA):
        s.f=open(fn,'rb');h=s.f.read(36);_,ver,off,fl,nfo,nfi,lfo,lfi,_=struct.unpack('<4s8I',h);s.fl=fl;s.ver=ver;s.lock=threading.Lock()
        fr=[struct.unpack('<QII',s.f.read(16)) for _ in range(nfo)];L=[]
        for _,n,_ in fr:
            k=s.f.read(1)[0];d=s.f.read(k)[:-1].decode('cp1252').lower()
            for _ in range(n):
                q=struct.unpack('<QII',s.f.read(16));L.append((d,q[1],q[2]))
        nm=s.f.read(lfi).split(b'\0');s.ix={d+'\\'+nm[i].decode('cp1252').lower():(a,b) for i,(d,a,b) in enumerate(L)}
    def get(s,p):
        e=s.ix.get('meshes\\'+p.lower())
        if not e:return None
        return s.read('meshes\\'+p.lower())
    def read(s,p): # full path; safe to call from several threads
        n,o=s.ix[p];comp=bool(s.fl&4)^bool(n&0x40000000);
        with s.lock:s.f.seek(o);b=s.f.read(n&0x3fffffff)
        if s.fl&0x100 and s.ver>=0x68:b=b[1+b[0]:]
        return zlib.decompress(b[4:]) if comp else b
def types(b):
    p=b.index(b'\n')+1;ver=struct.unpack_from('<I',b,p)[0];p+=4
    if ver>=0x14000004:p+=1
    p+=4;n=struct.unpack_from('<I',b,p)[0];p+=4
    uv=0
    if ver in(0x14000005,0x14000004,0x0A020000,0x0A01006A):
        uv=struct.unpack_from('<I',b,p)[0]
        if 0<uv<=11:
            p+=4
            for _ in range(3):p+=1+b[p]
        else:p-=0;uv=0
    k=struct.unpack_from('<H',b,p)[0];p+=2;T=[]
    for _ in range(k):l=struct.unpack_from('<I',b,p)[0];T.append(b[p+4:p+4+l].decode());p+=4+l
    idx=struct.unpack_from('<%dH'%n,b,p);p+=2*n
    return ver,[T[i&0x7fff] for i in idx],p
SHAPE=('NiTriStrips','NiTriShape');NODES=('NiNode','BSFadeNode','NiBillboardNode','NiSwitchNode','NiLODNode','NiBSAnimationNode','NiBSParticleNode')+SHAPE
OTHER=('NiParticleSystem','NiMeshParticleSystem','NiParticles','NiPointLight','NiDirectionalLight','NiSpotLight','NiAmbientLight','NiCamera') # same header, no mesh
def ortho(b,o):
    m=struct.unpack_from('<13f',b,o)
    t,r,s=m[:3],m[3:12],m[12]
    if not(.01<s<100) or any(not abs(v)<=1.0005 for v in r) or any(not abs(v)<1e5 for v in t):return None
    for i in range(3):
        for j in range(i,3):
            if abs(sum(r[3*i+k]*r[3*j+k] for k in range(3))-(i==j))>.002:return None
    return t,r,s
def named(b,o,n):
    "True if a full object header (name, extra data list, controller, flags) ends right before the transform at o."
    ok=lambda v:v==0xffffffff or v<n
    if not ok(struct.unpack_from('<I',b,o-6)[0]):return False
    for k in range(9):
        e=o-10-4*k
        if e<4:return False
        if struct.unpack_from('<I',b,e)[0]==k and all(ok(v) for v in struct.unpack_from('<%dI'%k,b,e+4)):
            for l in range(129):
                if e-4-l<0:break
                if struct.unpack_from('<I',b,e-4-l)[0]==l and all(31<c<127 or c in(9,10,13) for c in b[e-l:e]):return 2 if l else 1
    return 0
def found(b,T,p0,av):
    "Every node and shape: where its transform starts, the transform, and where the list of its children or its data starts"
    # nodes and shapes: name, extra data, controller, flags, transform
    A=[];o=p0;end=len(b)-60
    ident=struct.pack('<9f',1,0,0,0,1,0,0,0,1);cand=[]
    if b.count(ident,p0)>=1:
        q=b.find(ident,p0)
        while q>=0:cand.append(q-12);q=b.find(ident,q+1)
    def grab(cs):
        r=[]
        for o in cs:
            x=ortho(b,o) if o>=p0 else None
            if not x:continue
            q=o+52;np=struct.unpack_from('<I',b,q)[0]
            if np>16 or o<p0+16 or not named(b,o,len(T)):continue
            q+=4+4*np+4 # properties, collision
            r.append((o,x,q))
        if len(r)>len(av):r=[c for c in r if named(b,c[0],len(T))>1] # chance matches have an empty name
        return r
    A=grab(cand)
    if len(A)!=len(av):A=grab(range(p0,end))
    return A
def heads(b):
    "Number of a node or shape -> where its transform starts, and the numbers of its properties"
    _,T,p=types(b);av=[i for i,t in enumerate(T) if t in NODES+OTHER];A=found(b,T,p,av)
    if len(A)!=len(av):raise ValueError('not all parts found')
    return{i:(o,struct.unpack_from('<%di'%struct.unpack_from('<I',b,o+52)[0],b,o+56)) for i,(o,_,_) in zip(av,A)}
def tris(b,at=None):
    "at: a list that gets, for each piece of geometry, where its triangles are written (start, end)"
    ver,T,p0=types(b);av=[(i,t) for i,t in enumerate(T) if t in NODES+OTHER];dt=[(i,t) for i,t in enumerate(T) if t in('NiTriStripsData','NiTriShapeData')]
    # geometry data, located by vertex count + centre/radius check
    G=[];p=p0
    for m in re.finditer(rb'(?=\0\0\0\0(..)..\x01)',b[p0:],re.S):
        if len(G)==len(dt):break
        try:
            o=p0+m.start()
            if o<p:continue
            n=struct.unpack('<H',m.group(1))[0];q=o+9
            if n<3 or q+12*n+4>len(b):continue
            nuv,hn=struct.unpack_from('<HB',b,q+12*n)
            if hn>1:continue
            e=q+12*n+3+(12*n if hn else 0)+(24*n if hn and nuv&0xf000 else 0)
            if e+17>len(b):continue
            c=struct.unpack_from('<4f',b,e)
            if not(0<c[3]<1e5):continue
            v=struct.unpack_from('<%df'%(3*n),b,q)
            if any(not abs(x)<1e5 for x in v[:30]):continue
            far=max((v[i]-c[0])**2+(v[i+1]-c[1])**2+(v[i+2]-c[2])**2 for i in range(0,3*n,3))**.5
            if not(.4*c[3]<=far<=1.05*c[3]+1):continue
            e+=16;hc=b[e];e+=1+(16*n if hc==1 else 0)+8*n*(nuv&63)+2+(4 if ver>=0x14000004 else 0);k=struct.unpack_from('<H',b,e)[0];e+=2;tr=[];first=e-2
            kind=dt[len(G)][1] if len(G)<len(dt) else None
            if kind=='NiTriStripsData':
                ns=struct.unpack_from('<H',b,e)[0];e+=2
                if ns>4000:continue
                ln=struct.unpack_from('<%dH'%ns,b,e);e+=2*ns+1
                for l in ln:
                    s=struct.unpack_from('<%dH'%l,b,e);e+=2*l
                    tr+=[(s[i],s[i+1],s[i+2]) for i in range(l-2) if s[i]!=s[i+1]!=s[i+2]!=s[i]]
            elif kind:
                e+=4;hs=b[e];e+=1
                if hs:s=struct.unpack_from('<%dH'%(3*k),b,e);e+=6*k;tr=[s[i:i+3] for i in range(0,3*k,3)]
            if any(i>=n for t in tr for i in t):continue
            G.append((v,tr));p=e
            if at is not None:at.append((first,e,v))
        except struct.error:continue
    A=found(b,T,p0,av)
    if len(A)!=len(av) or len(G)!=len(dt):return None,(len(A),len(av),len(G),len(dt))
    N={i:(t,x,q) for (i,t),(o,x,q) in zip(av,A)};D={i:g for (i,_),g in zip(dt,G)};out=[]
    kids={}
    for i,(t,x,q) in N.items():
        if t in SHAPE+OTHER:kids[i]=[]
        else:
            k=struct.unpack_from('<I',b,q)[0]
            if k>2000:return None,('children',k)
            kids[i]=[c for c in struct.unpack_from('<%di'%k,b,q+4) if c in N]
    child={c for l in kids.values() for c in l}
    def ap(f,v):
        t,r,s=f;return tuple(t[a]+s*(r[3*a]*v[0]+r[3*a+1]*v[1]+r[3*a+2]*v[2]) for a in range(3))
    def go(i,ch):
        t,x,q=N[i];ch=[x]+ch
        if t in SHAPE:
            d=struct.unpack_from('<i',b,q)[0]
            if d in D:
                v,tr=D[d];P=[]
                for j in range(0,len(v),3):
                    w=v[j:j+3]
                    for f in ch:w=ap(f,w)
                    P.append(w)
                out.append((P,tr))
        for c in kids[i]:go(c,ch)
    for i in N:
        if i not in child:go(i,[])
    return out,None
