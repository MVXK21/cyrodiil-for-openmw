"""What is drawn of a plant: the triangles of a Morrowind-format mesh (NIF 4.0.0.2) in model space, with the transforms of all nodes above them. Collision
shapes and hidden parts are left out. Also finds the few models that only Morrowind's own archives hold."""
import re,struct
import config
IDENT=(0,0,0),(1,0,0,0,1,0,0,0,1),1.
_arch=None
def archives():
    "Every mesh in Morrowind's own archives: name -> (file, offset, size)."
    global _arch
    if _arch is None:
        _arch={}
        for n in('Morrowind.bsa','Tribunal.bsa','Bloodmoon.bsa'):
            fn=config.need(config.MORROWIND,n)
            with open(fn,'rb') as f:
                v,h,k=struct.unpack('<3I',f.read(12));assert v==0x100
                S=struct.unpack('<%dI'%(2*k),f.read(8*k));N=struct.unpack('<%dI'%k,f.read(4*k));t=f.read(h-12*k)
            for i in range(k):_arch[t[N[i]:t.index(b'\0',N[i])].decode('cp1252').lower()]=(fn,12+h+8*k+S[2*i+1],S[2*i])
    return _arch
def content(path):
    path=path.replace('\\','/');b=config.mesh(path)
    if b is None and (e:=archives().get('meshes\\'+path.lower().replace('/','\\'))):
        with open(e[0],'rb') as f:f.seek(e[1]);b=f.read(e[2])
    return b
def triangles(path,wood=False):
    "[(points, triangles)] of everything drawn, or None if there is no such model. wood: only what has no see-through picture, so no leaves"
    b=content(path)
    if b is None:return None
    K=[] # every block starts with the name of its kind; a match inside data or text is caught by the count in the header
    for m in re.finditer(rb'(.)\0\0\0((?:Ni|Root|Avoid|Bs|BS|Rotating)\w+)',b,re.S):
        n=m.group(1)[0]
        if len(m.group(2))>=n>4 and re.fullmatch(rb'\w+',m.group(2)[:n]):K.append((m.group(2)[:n].decode(),m.start()+4+n))
    e=b.index(b'\n')+5;want=struct.unpack_from('<I',b,e)[0]
    if len(K)!=want:raise ValueError('%s: %d blocks found, %d expected'%(path,len(K),want))
    def head(o):
        l=struct.unpack_from('<I',b,o)[0];name=b[o+4:o+4+l];o+=12+l;f=struct.unpack_from('<H',b,o)[0];v=struct.unpack_from('<13f',b,o+2);o+=2+52+12
        n=struct.unpack_from('<I',b,o)[0];leaf=any(0<=k<len(K) and K[k][0]=='NiAlphaProperty' for k in struct.unpack_from('<%di'%n,b,o+4));o+=4+4*n;box=struct.unpack_from('<I',b,o)[0];o+=4+(64 if box else 0)
        return f,(v[:3],v[3:12],v[12]),o,leaf
    def join(P,T):
        (p,q,s),(t,r,u)=P,T
        return tuple(p[a]+s*sum(q[3*a+k]*t[k] for k in range(3)) for a in range(3)),tuple(sum(q[3*a+k]*r[3*k+c] for k in range(3)) for a in range(3) for c in range(3)),s*u
    out=[];seen=set()
    def data(kind,o):
        k,has=struct.unpack_from('<HI',b,o);o+=6
        if not has or not k:return None
        v=struct.unpack_from('<%df'%(3*k),b,o);o+=12*k;h=struct.unpack_from('<I',b,o)[0];o+=4+(12*k if h else 0)+16
        h=struct.unpack_from('<I',b,o)[0];o+=4+(16*k if h else 0);u,h=struct.unpack_from('<HI',b,o);o+=6+(8*k*(u&63) if h else 0);nt=struct.unpack_from('<H',b,o)[0];o+=2;tr=[]
        if kind=='NiTriShapeData':q=struct.unpack_from('<%dH'%(3*nt),b,o+4);tr=[q[i:i+3] for i in range(0,3*nt,3)]
        else:
            ns=struct.unpack_from('<H',b,o)[0];ln=struct.unpack_from('<%dH'%ns,b,o+2);o+=2+2*ns
            for l in ln:q=struct.unpack_from('<%dH'%l,b,o);o+=2*l;tr+=[q[i:i+3] for i in range(l-2)]
        assert all(i<k for t in tr for i in t),path
        return v,tr
    def go(i,P,leaf=False):
        t,o=K[i];seen.add(i)
        if t in('RootCollisionNode','AvoidNode'):return
        f,T,o,l=head(o);leaf=leaf or l
        if f&1:return
        T=join(P,T)
        if t in('NiTriShape','NiTriStrips'):
            d=struct.unpack_from('<i',b,o)[0]
            if d>=0 and not(wood and leaf) and (g:=data(*K[d])):
                p,q,s=T;v=g[0];out.append(([tuple(p[a]+s*(q[3*a]*v[j]+q[3*a+1]*v[j+1]+q[3*a+2]*v[j+2]) for a in range(3)) for j in range(0,len(v),3)],g[1]))
        elif t.endswith('Node') or t in('NiBSAnimationNode','NiBSParticleNode'):
            n=struct.unpack_from('<I',b,o)[0];kids=struct.unpack_from('<%di'%n,b,o+4)
            for c in kids:
                if c>=0 and (K[c][0].endswith('Node') or K[c][0] in('NiTriShape','NiTriStrips')):go(c,T,leaf)
    go(0,((0,0,0),IDENT[1],1.) )
    return out or None
