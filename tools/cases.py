"""Display cases with their lid up. Oblivion plays an animation; OpenMW cannot, and a door that is used simply vanishes for five seconds, the case with it. So every kind of case gets a second model
that stands as the first does at the end of that animation. scripts/cyrodiil/objects.lua puts it in the place of the closed one and back."""
import struct,re,math
import obnif
def pose(b):
    "What moves when the case is opened: name of the node -> (place, turn as a quaternion) at the end; None where nothing is said"
    _,T,_=obnif.types(b);at=[m.start()-4 for m in re.finditer(rb'(?<=\x04\0\0\0)Open',b)];seq=T.index('NiControllerSequence');out={}
    for p in at:
        q=p+8;n,_=struct.unpack_from('<II',b,q);q+=8
        if not 0<n<40:continue
        L=[];ok=True
        for _ in range(n):
            i,c,_,pal,name=struct.unpack_from('<iiBiI',b,q);q+=33
            if not(0<=i<len(T) and T[i]=='NiTransformInterpolator' and 0<=pal<len(T) and T[pal]=='NiStringPalette'):ok=False;break
            L.append((i,name))
        if not ok:continue
        # behind the sequence come its interpolators, their keys and the names, in the order of their numbers
        for start in range(q+20,q+120):
            D={};x=start;k=seq+1
            try:
                while True:
                    if T[k]=='NiTransformInterpolator':D[k]=(struct.unpack_from('<8f',b,x),struct.unpack_from('<i',b,x+32)[0]);x+=36
                    elif T[k]=='NiTransformData':
                        r=struct.unpack_from('<I',b,x)[0];x+=4;rot=None
                        if r:
                            kind=struct.unpack_from('<I',b,x)[0];x+=4
                            if kind==4: # a turn about each axis on its own
                                e=[]
                                for _ in range(3):
                                    c,=struct.unpack_from('<I',b,x);x+=4
                                    if not c:e.append(0);continue
                                    kind=struct.unpack_from('<I',b,x)[0];x+=4
                                    if kind not in(1,2,3) or c>500:raise ValueError
                                    w={1:8,2:16,3:20}[kind];e.append(struct.unpack_from('<f',b,x+(c-1)*w+4)[0]);x+=c*w
                                mul=lambda p,q:(p[0]*q[0]-p[1]*q[1]-p[2]*q[2]-p[3]*q[3],p[0]*q[1]+p[1]*q[0]+p[2]*q[3]-p[3]*q[2],p[0]*q[2]-p[1]*q[3]+p[2]*q[0]+p[3]*q[1],p[0]*q[3]+p[1]*q[2]-p[2]*q[1]+p[3]*q[0])
                                A=[(math.cos(v/2),*(math.sin(v/2)*(i==j) for j in range(3))) for i,v in enumerate(e)];rot=mul(A[2],mul(A[1],A[0]));r=0
                            elif kind not in(1,2,3) or r>500:raise ValueError
                            w={1:20,2:20,3:32}.get(kind,0)
                            if r:rot=struct.unpack_from('<4f',b,x+(r-1)*w+4);x+=r*w
                        m=struct.unpack_from('<I',b,x)[0];x+=4;move=None
                        if m:
                            kind=struct.unpack_from('<I',b,x)[0];x+=4
                            if kind not in(1,2,3) or m>500:raise ValueError
                            w={1:16,2:40,3:28}[kind];move=struct.unpack_from('<3f',b,x+(m-1)*w+4);x+=m*w
                        s=struct.unpack_from('<I',b,x)[0];x+=4
                        if s:kind=struct.unpack_from('<I',b,x)[0];x+=4+s*{1:8,2:16,3:20}[kind]
                        D[k]=(rot,move)
                    elif T[k]=='NiStringPalette':
                        l=struct.unpack_from('<I',b,x)[0];names=b[x+4:x+4+l]
                        if not 5<l<2000 or struct.unpack_from('<I',b,x+4+l)[0]!=l:raise ValueError
                        D['names']=names;x+=8+l
                    else:raise ValueError
                    k+=1
                    if k>seq+80:raise ValueError
                    if 'names' in D and all(i in D for i,_ in L):break
            except(ValueError,struct.error,KeyError,IndexError):continue
            if 'names' not in D or not all(i in D for i,_ in L):continue
            for i,o in L:
                name=D['names'][o:D['names'].index(b'\0',o)].decode('latin1');(v,data)=D[i];rot,move=D.get(data,(None,None)) if data>=0 else (None,None)
                if rot is None and abs(v[3])<2:rot=v[3:7]
                if move is None and abs(v[0])<1e5:move=v[:3]
                out[name]=(move,rot)
            return out
    raise SystemExit('a display case looks different from those that are known')
def opened(b):
    P=pose(b);left=set(P);out=bytearray(b)
    for i,(o,_) in obnif.heads(b).items(): # o: where the transform starts. Before it: name, extra data, controller, two bytes of flags
        for name in sorted(left):
            n=name.encode('latin1')
            if not any(b[o-10-4*e-len(n)-4:o-10-4*e]==struct.pack('<I',len(n))+n and struct.unpack_from('<I',b,o-10-4*e)[0]==e for e in range(5)):continue
            move,rot=P[name];left.discard(name)
            if move:struct.pack_into('<3f',out,o,*move)
            if rot:w,x,y,z=rot;struct.pack_into('<9f',out,o+12,1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x),2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y))
            break
    a,c=obnif.tris(b)[0],obnif.tris(bytes(out))[0]
    if left or sum(any(math.dist(p,q)>5 for p,q in zip(x[0],y[0])) for x,y in zip(a,c))<4:raise SystemExit('a display case looks different from those that are known')
    return bytes(out)
