"""The Emperor and the Elder Council in the White-Gold Tower. The year is 3E 427: Uriel Septim VII is alive and sits on his throne above the round table, and by day his council meets.
  faces     Oblivion keeps a face as 80 numbers that reshape a standard head. head() does the same and writes the result as a Morrowind head, with its own picture, that talks and blinks
  sitting   Oblivion's sitting pose for Morrowind's skeleton: seat(). Both skeletons are built alike, only the lengths differ. The people get a model of their own (Morrowind's skeleton with this
            animation beside it), so no setting of OpenMW is needed
  amulet    the Amulet of Kings round the Emperor's neck. OpenMW does not draw amulets on people, so it is a part of his robe, CYP_robe_emperor: amulet()
  people    the Emperor is CYP_EmperorUriel (CYP_UrielSeptim is an older stand-in, somebody else, below the city). data/council.txt:  ID | name | m or f | race | face from (ID in Project Cyrodiil) | what they wear
  the room  ROOM: what open_cities.py adds to the council chamber
Used by build_npcs.py (people, council_data.lua), open_cities.py (room) and build_assets.py (files). council.lua and seat.lua do the rest in the game."""
import struct,math,re,random
import tes3,tes4,obnif,config,numbering,talk
from tes4 import z
CELL=0x014684;OWN={'CYP_EmperorUriel':'UrielSeptim','CYP_Ocato':'Ocato'} # who has the face from Oblivion, and that person's editor ID there
X,TOP,BIG=920,6.5,1.3 # the throne: how far east of the middle of the room, height of the floor under it, and how much larger than the seats of the council
W=-math.pi/2 # looking west, at the entrance
ROOM=(('CYA_Throne',0x00ceec,(X,0,TOP+61*BIG,0,0,W),BIG),('CYA_ThroneStep1',0x0d3ac2,(925,0,-76,0,0,0),1),('CYA_ThroneStep2',0x0d3ac2,(905,0,-26,0,0,W),.65),
 ('CYA_ThroneCandle1',0x03c3c6,(985,-235,-16,0,0,0),1),('CYA_ThroneCandle2',0x03c3c6,(985,235,-16,0,0,0),1))
# --- a little arithmetic. Everything is rounded before it is written, so that it comes out the same on every PC
mul=lambda a,b:[[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)];tr=lambda a:[list(c) for c in zip(*a)];app=lambda a,v:[sum(a[i][k]*v[k] for k in range(3)) for i in range(3)]
ONE=[[1,0,0],[0,1,0],[0,0,1]];add=lambda a,b:[x+y for x,y in zip(a,b)];sub=lambda a,b:[x-y for x,y in zip(a,b)];cross=lambda a,b:[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];dot=lambda a,b:sum(x*y for x,y in zip(a,b))
def unit(v):l=math.sqrt(dot(v,v));return [x/l for x in v] if l>1e-9 else [0,0,1]
def rx(a):c,s=math.cos(a),math.sin(a);return [[1,0,0],[0,c,-s],[0,s,c]]
def rz(a):c,s=math.cos(a),math.sin(a);return [[c,-s,0],[s,c,0],[0,0,1]]
def qmat(q):w,x,y,z_=q;return [[1-2*(y*y+z_*z_),2*(x*y-w*z_),2*(x*z_+w*y)],[2*(x*y+w*z_),1-2*(x*x+z_*z_),2*(y*z_-w*x)],[2*(x*z_-w*y),2*(y*z_+w*x),1-2*(x*x+y*y)]]
def matq(m):
    t=m[0][0]+m[1][1]+m[2][2]
    if t>0:s=math.sqrt(t+1)*2;q=[s/4,(m[2][1]-m[1][2])/s,(m[0][2]-m[2][0])/s,(m[1][0]-m[0][1])/s]
    else:
        i=max(range(3),key=lambda k:m[k][k]);j,k=(i+1)%3,(i+2)%3;s=math.sqrt(max(1e-12,1+m[i][i]-m[j][j]-m[k][k]))*2;v=[0]*3;v[i]=s/4;v[j]=(m[j][i]+m[i][j])/s;v[k]=(m[k][i]+m[i][k])/s;q=[(m[k][j]-m[j][k])/s,*v]
    l=math.sqrt(sum(x*x for x in q));return [x/l for x in q]
# --- Oblivion's files
_b={}
def bsa(n):
    if n not in _b:_b[n]=obnif.Bsa(config.need(config.OBLIVION,'Oblivion - %s.bsa'%n))
    return _b[n]
mesh=lambda m:bsa('Meshes').read('meshes\\'+m.lower())
def blocks(b):
    "obnif.types, and the older format of the ears"
    p=b.index(b'\n')+1;v=struct.unpack_from('<I',b,p)[0]
    if v!=0x0A000100:return obnif.types(b)
    n,k=struct.unpack_from('<IH',b,p+4);p+=10;T=[]
    for _ in range(k):l=struct.unpack_from('<I',b,p)[0];T.append(b[p+4:p+4+l].decode());p+=4+l
    return v,[T[x&0x7fff] for x in struct.unpack_from('<%dH'%n,b,p)],p+2*n+4
def shape(m):
    "The one shape of a part of a face: corners, triangles, places in the picture"
    b=mesh(m)
    if blocks(b)[0]==0x0A000100:
        for q in range(100,len(b)-60):
            n=struct.unpack_from('<H',b,q)[0]
            if b[q+2]!=1 or not 50<n<3000 or q+3+12*n+20>len(b):continue
            v=struct.unpack_from('<%df'%(3*n),b,q+3)
            if any(not abs(x)<60 for x in v) or max(map(abs,v))<3:continue
            o=q+3+12*n;f,hn=struct.unpack_from('<HB',b,o)
            if hn>1:continue
            o+=3+12*n*hn;c=struct.unpack_from('<4f',b,o);o+=16
            if not 1<c[3]<100 or b[o]>1:continue
            o+=1+16*n*b[o]+8*n*(f&63)
            for e in(o,o+2):
                nt,ns=struct.unpack_from('<2H',b,e)
                if not 0<ns<200:continue
                ln=struct.unpack_from('<%dH'%ns,b,e+4)
                if sum(ln)-2*ns!=nt:continue
                e+=4+2*ns;T=[]
                for l in ln:s=struct.unpack_from('<%dH'%l,b,e);e+=2*l;T+=[(s[i],s[i+1],s[i+2]) for i in range(l-2) if len({s[i],s[i+1],s[i+2]})==3]
                u=struct.unpack_from('<%df'%(2*n),b,o-8*n);return [list(v[3*i:3*i+3]) for i in range(n)],T,[u[2*i:2*i+2] for i in range(n)]
        raise SystemExit(m+' cannot be read')
    L=shapes(m)
    if len(L)!=1:raise SystemExit(m+' cannot be read')
    return L[0]
def shapes(m):
    "All shapes of a model in the newer format, as they are before the skeleton moves them"
    b=mesh(m);at=[];r,_=obnif.tris(b,at);L=[]
    if not r or len(r)!=len(at):raise SystemExit(m+' cannot be read')
    for (_,T),(first,_,raw) in zip(r,at):n=len(raw)//3;u=struct.unpack_from('<%df'%(2*n),b,first-6-8*n);L.append(([list(raw[3*i:3*i+3]) for i in range(n)],[tuple(t) for t in T],[u[2*i:2*i+2] for i in range(n)]))
    return L
def reshape(m,face):
    "How far a face (50+30 numbers) moves the corners of a part"
    g=mesh(m[:-4]+'.egm');n,s,a=struct.unpack_from('<3I',g,8);D=[0.]*(3*n);o=64
    if g[:8]!=b'FREGM002' or (s,a)!=(50,30) or len(g)!=64+80*(4+6*n):raise SystemExit(m+': unknown kind of face data')
    for c in face:
        k=c*struct.unpack_from('<f',g,o)[0];q=struct.unpack_from('<%dh'%(3*n),g,o+4);o+=4+6*n
        if k:D=[d+k*x for d,x in zip(D,q)]
    return [D[3*i:3*i+3] for i in range(n)]
def looks(m,D):
    "Expressions: name -> how far each corner moves"
    b=mesh(m[:-4]+'.tri');nv,nt,nq,_,_,nuv,ext,nmd,nms,k=struct.unpack_from('<10I',b,8);o=64+12*(nv+k)+12*nt+16*nq
    o+=8*nuv+12*nt+16*nq if nuv else 8*nv if ext&1 else 0;R={}
    def name():
        nonlocal o;l=struct.unpack_from('<I',b,o)[0];s=b[o+4:o+4+l].rstrip(b'\0').decode();o+=4+l;return s
    for _ in range(nmd):s=name();f=struct.unpack_from('<f',b,o)[0];q=struct.unpack_from('<%dh'%(3*nv),b,o+4);o+=4+6*nv;R[s]=[[f*x for x in q[3*i:3*i+3]] for i in range(nv)]
    A=[add(struct.unpack_from('<3f',b,64+12*i),D[i]) for i in range(nv+k)];at=nv # blinking is kept as places for some of the corners
    for _ in range(nms):
        s=name();c=struct.unpack_from('<I',b,o)[0];ix=struct.unpack_from('<%dI'%c,b,o+4);o+=4+4*c;R[s]=[[0,0,0] for _ in range(nv)]
        for i in ix:R[s][i]=sub(A[at],A[i]);at+=1
    if o!=len(b) or at!=nv+k:raise SystemExit(m+': unknown kind of expressions')
    return R
class Picture:
    def __init__(s,w,h,px):s.w,s.h,s.px=w,h,px # px: rows of (r,g,b,a), one after the other
    def at(s,u,v): # between the points, 0 to 1
        x,y=u*s.w-.5,v*s.h-.5;i,j=math.floor(x),math.floor(y);a,b=x-i,y-j;c=lambda i,j:s.px[min(s.h-1,max(0,j))*s.w+min(s.w-1,max(0,i))]
        return [(p*(1-a)+q*a)*(1-b)+(r*(1-a)+t*a)*b for p,q,r,t in zip(c(i,j),c(i+1,j),c(i,j+1),c(i+1,j+1))]
def dds(p,size=256):
    b=bsa('Textures - Compressed').read('textures\\'+p.lower());h,w=struct.unpack_from('<2I',b,12);kind=b[84:88];o=128;n=16 if kind!=b'DXT1' else 8
    if kind not in(b'DXT1',b'DXT3',b'DXT5'):raise SystemExit(p+' is not compressed as expected')
    while w>size and w>4:o+=max(1,w//4)*max(1,h//4)*n;w//=2;h//=2 # the smaller copies follow
    px=[None]*(w*h);c565=lambda c:((c>>11)*255/31,(c>>5&63)*255/63,(c&31)*255/31)
    for by in range(0,h,4):
        for bx in range(0,w,4):
            al=[255]*16
            if kind==b'DXT5':
                a0,a1=b[o],b[o+1];bits=int.from_bytes(b[o+2:o+8],'little');T=[a0,a1]+([(a0*(7-i)+a1*i)/7 for i in range(1,7)] if a0>a1 else [(a0*(5-i)+a1*i)/5 for i in range(1,5)]+[0,255]);al=[T[bits>>3*i&7] for i in range(16)]
            elif kind==b'DXT3':bits=int.from_bytes(b[o:o+8],'little');al=[(bits>>4*i&15)*17 for i in range(16)]
            q=o+n-8;c0,c1,bits=struct.unpack_from('<HHI',b,q);A,B=c565(c0),c565(c1);P=[A,B]+([[(2*x+y)/3 for x,y in zip(A,B)],[(x+2*y)/3 for x,y in zip(A,B)]] if c0>c1 or n==16 else [[(x+y)/2 for x,y in zip(A,B)],(0,0,0)]);o+=n
            for i in range(16):px[(by+i//4)*w+bx+i%4]=(*P[bits>>2*i&3],al[i])
    return Picture(w,h,px)
def tga(pic):
    c=lambda x:min(255,max(0,int(x+.5)));return struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,pic.w,pic.h,32,8)+b''.join(bytes((c(b),c(g),c(r),c(a))) for y in range(pic.h-1,-1,-1) for r,g,b,a in pic.px[y*pic.w:(y+1)*pic.w])
def normals(V,F):
    N=[[0,0,0] for _ in V]
    for t in F:
        n=cross(sub(V[t[1]],V[t[0]]),sub(V[t[2]],V[t[0]]))
        for i in t:N[i]=add(N[i],n)
    same={}
    for i,v in enumerate(V):same.setdefault(tuple(round(x,3) for x in v),[]).append(i)
    out=[unit(n) for n in N]
    for l in same.values(): # corners in one place share the light, if they look the same way
        if len(l)>1:
            U={i:unit(N[i]) for i in l}
            for i in l:
                s=[0,0,0]
                for j in l:
                    if dot(U[i],U[j])>.2:s=add(s,N[j])
                out[i]=unit(s)
    return out
def outward(V,F,c): # strips do not tell which side is the front: the one away from the middle
    return [t if dot(sub([sum(V[i][k] for i in t)/3 for k in range(3)],c),cross(sub(V[t[1]],V[t[0]]),sub(V[t[2]],V[t[0]])))>=0 else t[::-1] for t in F]
FIT=.92;fit=lambda v:[round(-v[0]*FIT,4),round(-(v[1]-11.3)*FIT-7.9,4),round((v[2]-13.5)*FIT+8,4)] # into the space of Morrowind's heads, which look the other way
T_=lambda t:struct.pack('<I',len(t))+(t if isinstance(t,bytes) else t.encode());NONE=struct.pack('<i',-1);IDENT=struct.pack('<3f9f4f',0,0,0,1,0,0,0,1,0,0,0,1,1,0,0,0);HEAD=b'NetImmerse File Format, Version 4.0.0.2\n'
fl=lambda l:b''.join(struct.pack('<%df'%len(v),*(round(x,4) for x in v)) for v in l)
def nif(parts,name):
    "parts: (corners, light, triangles, places in the picture, picture, see-through?, [(from, to, blink?, how far)])"
    n=len(parts);moving=any(p[6] for p in parts);node=lambda k,nm,props,extra=-1,ctl=-1:T_(k)+T_(nm)+struct.pack('<ii',extra,ctl)+struct.pack('<H',4 if k=='NiTriShape' else 0)+IDENT+struct.pack('<I',len(props))+struct.pack('<%di'%len(props),*props)+struct.pack('<I',0)
    i=1+moving;kids=[];B=[]
    for k,(V,N,F,uv,pic,al,mo) in enumerate(parts):
        kids.append(i);r=i+1;ctl=r+4+bool(al);c=[(min(v[a] for v in V)+max(v[a] for v in V))/2 for a in range(3)]
        B+=[node('NiTriShape','%s%d'%(name,k),[r,r+2]+([r+4] if al else []),-1,ctl if mo else -1)+struct.pack('<ii',r+3,-1),
         T_('NiTexturingProperty')+T_('')+NONE+NONE+struct.pack('<HIII',0,2,7,1)+struct.pack('<iIIIhhH',r+1,3,2,0,0,-75,0)+struct.pack('<6I',*[0]*6),T_('NiSourceTexture')+T_('')+NONE+NONE+struct.pack('<B',1)+T_(pic)+struct.pack('<IIIB',5,2,3,1),
         T_('NiMaterialProperty')+T_('')+NONE+NONE+struct.pack('<H12fff',1,1,1,1,1,1,1,0,0,0,0,0,0,10,1),
         T_('NiTriShapeData')+struct.pack('<HI',len(V),1)+fl(V)+struct.pack('<I',1)+fl(N)+fl([[*c,max(math.dist(v,c) for v in V)]])+struct.pack('<IHI',0,1,1)+fl(uv)+struct.pack('<HI',len(F),3*len(F))+b''.join(struct.pack('<3H',*t) for t in F)+struct.pack('<H',0)]
        if al:B.append(T_('NiAlphaProperty')+T_('')+NONE+NONE+struct.pack('<HB',4845,60)) # see-through, and nothing at all below 60
        if mo:
            B.append(T_('NiGeomMorpherController')+struct.pack('<iH4fi',-1,12,1,0,0,2,i)+struct.pack('<iB',ctl+1,1));m=T_('NiMorphData')+struct.pack('<IIB',1+len(mo),len(V),1)+struct.pack('<II',0,1)+fl(V)
            for a,e,blink,D in mo:m+=struct.pack('<II',4,1)+struct.pack('<8f',*((0,0,a,0,(a+e)/2,1,e,0) if blink else (0,0,a,0,e,1,e+.01,0)))+fl(D) # at rest the game stays at the end of a blink
            B.append(m)
        i=1+moving+len(B)
    q=[node('NiNode',name,[],1 if moving else -1)+struct.pack('<I',n)+struct.pack('<%di'%n,*kids)+struct.pack('<I',0)]
    if moving:K=[(0,b'Talk: Start'),(.99,b'Talk: Stop'),(1,b'Blink: Start'),(1.99,b'Blink: Stop')];t=b''.join(struct.pack('<f',a)+T_(k) for a,k in K);q.append(T_('NiTextKeyExtraData')+struct.pack('<iI',-1,len(t)+4)+struct.pack('<I',len(K))+t)
    return HEAD+struct.pack('<II',0x04000002,len(q+B))+b''.join(q+B)+struct.pack('<Ii',1,0)
def head(who,out,R,B):
    "Writes the head, the hair and their pictures of an Oblivion person to out (name -> contents)"
    P=next(r for r in R if r.type=='NPC_' and z(r.d()[b'EDID'])==OWN[who]);d=P.d();race=B[struct.unpack('<I',d[b'RNAM'])[0]];f80=lambda d:[struct.unpack('<50f',d[b'FGGS'])[i] if i<50 else struct.unpack('<30f',d[b'FGGA'])[i-50] for i in range(80)]
    face=[a+b for a,b in zip(f80(d),f80(race.d()))];part={};k=None
    for a,b in tes4.subs(race.data()): # the parts of the race's faces: 0 head, 1 ears, 7 and 8 eyes
        if a==b'NAM1':break
        if a==b'INDX':k=struct.unpack('<I',b)[0]
        elif a in(b'MODL',b'ICON'):part[k,a]=z(b).lower()
    me=who[4:].lower();pic=lambda n:'cyrodiil\\cyp_%s_%s.tga'%(me,n);D={k:reshape(part[k,b'MODL'],face) for k in(0,1,7,8)};Q=[]
    old='characters\\imperial\\headhumanm60';own='faces\\oblivion.esm\\%08x_%d.dds'%(P.id,0);base,mine,age,rough=dds(part[0,b'ICON']),dds(own),dds(old+'.dds'),dds(old+'_n.dds')
    TONE=(.86,.78,.74) if OWN[who]=='UrielSeptim' else (.95,.92,.86);S=256;px=[] # Morrowind's hands are darker than Oblivion's faces: they meet halfway
    for y in range(S):
        for x in range(S):
            u,v=(x+.5)/S,(y+.5)/S;a,b,c,e=base.at(u,v),mine.at(u,v),age.at(u,v),rough.at(u,v);light=min(1.25,max(.55,1+.44*(e[1]/127.5-1)));px.append((*(a[i]*b[i]/127.5*c[i]/64*light*TONE[i] for i in range(3)),255)) # wrinkles, as lit from above
    out['textures\\'+pic('head')]=tga(Picture(S,S,px));a,b=dds(part[1,b'ICON'],128),dds(own.replace('_0.','_1.'),128);S=128;out['textures\\'+pic('ears')]=tga(Picture(S,S,[(*(p*q/127.5*t for p,q,t in zip(a.at((x+.5)/S,(y+.5)/S),b.at((x+.5)/S,(y+.5)/S),TONE)),255) for y in range(S) for x in range(S)]))
    a=dds(z(B[struct.unpack('<I',d[b'ENAM'])[0]].d()[b'ICON']),128);out['textures\\'+pic('eyes')]=tga(Picture(a.w,a.h,[(*p[:3],255) for p in a.px]))
    hair=B[struct.unpack('<I',d[b'HNAM'])[0]].d();a=dds(z(hair[b'ICON']));hc=d[b'HCLR'];out['textures\\'+pic('hair')]=tga(Picture(a.w,a.h,[(*(p[i]*hc[i]/127.5 for i in range(3)),p[3]) for p in a.px]))
    for k,n in((0,'head'),(1,'ears'),(7,'eyes'),(8,'eyes')):
        V,F,uv=shape(part[k,b'MODL']);W_=[add(v,q) for v,q in zip(V,D[k])];mo=[]
        if k==0:
            L=looks(part[0,b'MODL'],D[0]);turn=lambda v,s:[-v[0]*FIT*s,-v[1]*FIT*s,v[2]*FIT*s];mo=[(.01,.98,False,[turn(v,.7) for v in L['BigAah'][:len(V)]]),(1.,1.98,True,[turn(add(v,q),1) for v,q in zip(L['BlinkLeft'],L['BlinkRight'])][:len(V)])]
        else:mid=[sum(v[a] for v in W_)/len(W_) for a in range(3)];F=outward(W_,F,(0,3,5) if k==1 else (mid[0],mid[1]-3,mid[2]))
        W_=[fit(v) for v in W_];Q.append((W_,normals(W_,F),F,uv,pic(n),False,mo))
    out['meshes\\cyrodiil\\cyp_%s_head.nif'%me]=nif(Q,'CYP_'+me);m=z(hair[b'MODL']).lower();V,F,uv=shape(m);W_=[add(v,q) for v,q in zip(V,reshape(m,face))];F=outward(W_,F,(0,2.5,4));W_=[fit(v) for v in W_]
    N=[unit([.45*a+.55*b for a,b in zip(n,unit([v[0],v[1]-1,v[2]]))]) for n,v in zip(normals(W_,F),W_)];n=len(W_) # lit softly, by the shape of the head; both sides are seen
    out['meshes\\cyrodiil\\cyp_%s_hair.nif'%me]=nif([(W_*2,N*2,F+[tuple(i+n for i in t[::-1]) for t in F],list(uv)*2,pic('hair'),True,[])],'CYP_'+me+'_hair')
# --- sitting
def skeleton(p='characters\\_male\\skeleton.nif'):
    b=mesh(p);_,T,p0=obnif.types(b);av=[(i,t) for i,t in enumerate(T) if t in obnif.NODES];A=obnif.found(b,T,p0,av);N={}
    if len(A)!=len(av):raise SystemExit(p+' cannot be read')
    for (i,_),(o,(t,r,_),q) in zip(av,A):
        nm=None
        for k in range(9):
            e=o-10-4*k
            if struct.unpack_from('<I',b,e)[0]!=k:continue
            for l in range(1,60):
                if struct.unpack_from('<I',b,e-4-l)[0]==l and all(31<c<127 for c in b[e-l:e]):nm=b[e-l:e].decode();break
            if nm:break
        N[i]=(nm,t,[list(r[3*k:3*k+3]) for k in range(3)],struct.unpack_from('<%di'%struct.unpack_from('<I',b,q)[0],b,q+4))
    up={c:i for i,x in N.items() for c in x[3]};return {x[0]:(N[up[i]][0] if i in up else None,x[1],x[2]) for i,x in N.items()}
def morrowind(name):
    "A file out of Morrowind.bsa"
    with open(config.need(config.MORROWIND,'Morrowind.bsa'),'rb') as f:
        _,ho,n=struct.unpack('<3I',f.read(12));e=[struct.unpack('<II',f.read(8)) for _ in range(n)];at=[struct.unpack('<I',f.read(4))[0] for _ in range(n)];nm=f.read(ho-12*n)
        k=next(k for k,o in enumerate(at) if nm[o:nm.index(b'\0',o)].decode('latin1').lower()==name);f.seek(12+ho+8*n+e[k][1]);return f.read(e[k][0])
def bones(b):
    P=[(m.start(),m[2][:struct.unpack('<I',m[1])[0]].decode(),m.start()+4+struct.unpack('<I',m[1])[0]) for m in re.finditer(rb'(?s)(....)((?:Ni|Av|Root|Rot)[A-Z][A-Za-z]+)',b) if struct.unpack('<I',m[1])[0]<=len(m[2])];N={}
    if len(P)!=struct.unpack_from('<I',b,b.index(b'\n')+5)[0]:raise SystemExit("Morrowind's skeleton looks different from the one that is known")
    for k,(_,t,o) in enumerate(P):
        if t!='NiNode':continue
        l=struct.unpack_from('<I',b,o)[0];nm=b[o+4:o+4+l].decode('latin1');o+=4+l+10;t=struct.unpack_from('<12f',b,o);o+=64;o+=4+4*struct.unpack_from('<I',b,o)[0];o+=4+(64 if struct.unpack_from('<I',b,o)[0] else 0);N[k]=(nm,t[:3],[list(t[3+3*i:6+3*i]) for i in range(3)],struct.unpack_from('<%di'%struct.unpack_from('<I',b,o)[0],b,o+4))
    up={c:i for i,x in N.items() for c in x[3] if c in N};return {x[0]:(N[up[i]][0] if i in up else None,x[1],x[2]) for i,x in N.items()}
def pose(name='dynamicidle_sit'):
    "bone -> how it is turned in the room at the beginning of an animation of Oblivion"
    b=mesh('characters\\_male\\idleanims\\%s.kf'%name);_,T,o=obnif.types(b);Z={}
    if struct.unpack_from('<I',b,o)[0]==0:o+=4
    def g(f):
        nonlocal o;r=struct.unpack_from('<'+f,b,o);o+=struct.calcsize('<'+f);return r
    def st():n=g('I')[0];return g('%ds'%n)[0]
    def keys(k):
        n=g('I')[0];t=g('I')[0] if n else 0;return [g('%df'%(1+k*(3 if t==2 else 1)+(3 if t==3 else 0)))[1:1+k] for _ in range(n)]
    for i,t in enumerate(T):
        if t=='NiControllerSequence':st();n,_=g('2I');L=[(g('ii')[0],g('B'),g('i5i')) for _ in range(n)];g('fiIfffi');st();g('i');seq=L
        elif t=='NiTextKeyExtraData':
            st()
            for _ in range(g('I')[0]):g('f');st()
        elif t=='NiStringPalette':Z[i]=st();g('I')
        elif t=='NiTransformInterpolator':Z[i]=g('3f4ffi')
        elif t=='NiTransformData':
            n=g('I')[0];rot=None
            if n:
                k=g('I')[0]
                if k==4:rot=[(keys(1) or [(0,)])[0][0] for _ in range(3)]
                else:rot=[g('%df'%(5+(3 if k==3 else 0)))[1:5] for _ in range(n)][0]
            keys(3);keys(1);Z[i]=rot
        elif t=='NiBSplineCompTransformInterpolator':x=g('2f2i3f4ff3I6f');Z[i]=(*x[4:7],*x[7:11],1,-1)
        elif t=='NiBSplineData':n=g('I')[0];g('%df'%n);n=g('I')[0];g('%dh'%n)
        elif t=='NiBSplineBasisData':g('I')
        else:raise SystemExit(name+': unknown part '+t)
    S=skeleton();R={}
    for ip,_,(pal,off,*_) in seq:
        if ip>=0:
            x=Z[ip];q=Z[x[8]] if x[8]>=0 else None;n=Z[pal][off:Z[pal].index(b'\0',off)].decode()
            if q and len(q)==3:c=[math.cos(a) for a in q];s=[math.sin(a) for a in q];R[n]=mul([[c[2],-s[2],0],[s[2],c[2],0],[0,0,1]],mul([[c[1],0,s[1]],[0,1,0],[-s[1],0,c[1]]],[[1,0,0],[0,c[0],-s[0]],[0,s[0],c[0]]]))
            elif q:R[n]=qmat(q)
            elif abs(x[3])<1e30:R[n]=qmat(x[3:7])
    def turned(n):p,_,r=S[n];r=R.get(n,r);return mul(turned(p),r) if p else r
    return {n:turned(n) for n in S}
# name of the group, height of the hips, how far the body is moved back from where the person stands, lean, head turned, how far forward the feet are (None: as Oblivion has them)
GROUPS=(('cypthrone',47.5,43,0,0,None),('cypseat0',38.5,46,0,0,41),('cypseat1',38.5,47,-4,14,44),('cypseat2',38.5,44,7,-16,38),('cypseat3',38.5,46,2,-9,43))
def seat(skel):
    "Morrowind's skeleton -> the animation file"
    M=bones(skel);O=pose();names=[n for n in M if n.startswith('Bip01')];K={n:([],[]) for n in names};text=[];TM=(0,1,2,3,4)
    for g,(group,high,back,lean,look,feet) in enumerate(GROUPS):
        t0=5*g;text+=[(t0,group+': Start'),(t0+.001,group+': Loop Start'),(t0+3.999,group+': Loop Stop'),(t0+4,group+': Stop')]
        bend={}
        if feet is not None: # these seats are low for Morrowind's legs: the knees come up
            for s in'LR':
                th,ca,fo=('Bip01 %s %s'%(s,x) for x in('Thigh','Calf','Foot'));a=app(O[th],M[ca][1]);b=app(O[ca],M[fo][1]);l,m=math.hypot(a[1],a[2]),math.hypot(b[1],b[2]);y,z_=feet-(3 if s=='R' else 0),7-high;d=min(math.hypot(y,z_),l+m-.5)
                k=math.atan2(z_,y)+math.acos(max(-1,min(1,(l*l+d*d-m*m)/(2*l*d))));ky,kz=l*math.cos(k),l*math.sin(k);bend[th]=k-math.atan2(a[2],a[1]);bend[ca]=math.atan2(z_-kz,y-ky)-math.atan2(b[2],b[1])
        for t in TM:
            br=math.sin(math.pi*t/2);Wd={}
            def w(n):
                if n in Wd:return Wd[n]
                p,_,r=M[n];up=w(p) if p and p.startswith('Bip01') else ONE
                if n in O and 'Finger' not in n:
                    r=O[n]
                    if n in bend:r=mul(rx(bend[n]),r)
                    elif re.search('Spine[12]|Neck|Head|Clavicle|Arm|Hand|Forearm',n):r=mul(rx(math.radians(-lean-.8*br*('Head' not in n))),r)
                    if n in('Bip01 Neck','Bip01 Head'):r=mul(rz(math.radians(look*(.4 if 'Neck' in n else 1))),r)
                else:r=mul(up,r)
                Wd[n]=r;return r
            for n in names:
                p=M[n][0];q=matq(mul(tr(w(p)) if p and p.startswith('Bip01') else ONE,w(n)));L=K[n][0]
                if L and dot(L[-1][1:],q)<0:q=[-x for x in q]
                L.append((t0+t,*q))
        hip=add(M['Bip01 Pelvis'][1],app(tr(Wd['Bip01']),(0,-back,0)))
        for n in names:p=(0,0,high) if n=='Bip01' else hip if n=='Bip01 Pelvis' else M[n][1];K[n][1].extend([(t0,*p),(t0+4,*p)])
    N=len(names);q=b''.join(struct.pack('<f',a)+T_(k) for a,k in text);B=[T_('NiSequenceStreamHelper')+T_('')+struct.pack('<ii',1,2+N),T_('NiTextKeyExtraData')+struct.pack('<iI',2,len(q)+4)+struct.pack('<I',len(text))+q]
    B+=[T_('NiStringExtraData')+struct.pack('<iI',3+i if i<N-1 else -1,len(n)+4)+T_(n) for i,n in enumerate(names)]
    for i,n in enumerate(names):
        r,p=K[n];B.append(T_('NiKeyframeController')+struct.pack('<iH4fi',2+N+2*(i+1) if i<N-1 else -1,8,1,0,0,5*len(GROUPS),-1)+struct.pack('<i',3+N+2*i));B.append(T_('NiKeyframeData')+struct.pack('<II',len(r),1)+fl(r)+struct.pack('<II',len(p),1)+fl(p)+struct.pack('<I',0))
    return HEAD+struct.pack('<II',0x04000002,len(B))+b''.join(B)+struct.pack('<Ii',1,0)
# --- the amulet
ROBE='T_Imp_Ex_RobeNib_02';ROBE_MESH='pc/c/pc_c_nib_robe_16.nif'
SIZE,UP=(1.45,1.1,1.05),10.4 # wider than in Oblivion, because the robe has a high, stiff collar; how much higher Morrowind's people wear it
def amulet(skel):
    "Laid over the robe: wherever cloth is in front of it, it comes forward. In the space of the bone that carries it"
    M=bones(skel);W={}
    def at(n): # where a bone is while the skeleton stands
        if n not in W:
            p,t,r=M[n]
            if p in M:R,P=at(p);W[n]=(mul(R,r),add(P,app(R,t)))
            else:W[n]=(r,list(t))
        return W[n]
    b=config.mesh(ROBE_MESH);T=[]
    for m in re.finditer(rb'NiTriShapeData',b): # corners and triangles of the robe
        o=m.end();n=struct.unpack_from('<H',b,o)[0];v=struct.unpack_from('<%df'%(3*n),b,o+6);e=o+6+12*n;e+=4+(12*n if struct.unpack_from('<I',b,e)[0] else 0)+16;e+=4+(16*n if struct.unpack_from('<I',b,e)[0] else 0);k,uv=struct.unpack_from('<HI',b,e);e+=6+8*n*k*(uv!=0);k=struct.unpack_from('<H',b,e)[0]
        s=struct.unpack_from('<%dH'%(3*k),b,e+6);V=[v[3*i:3*i+3] for i in range(n)];T+=[(V[s[i]],V[s[i+1]],V[s[i+2]]) for i in range(0,3*k,3)]
    if len(T)<500:raise SystemExit(ROBE_MESH+' looks different from the model that is known')
    def front(x,z_): # how far forward the cloth is
        best=-99
        for a,b_,c in T:
            d=(b_[0]-a[0])*(c[2]-a[2])-(c[0]-a[0])*(b_[2]-a[2])
            if abs(d)<1e-9:continue
            u=((x-a[0])*(c[2]-a[2])-(c[0]-a[0])*(z_-a[2]))/d;w=((b_[0]-a[0])*(z_-a[2])-(x-a[0])*(b_[2]-a[2]))/d
            if u>=0 and w>=0 and u+w<=1:best=max(best,a[1]+u*(b_[1]-a[1])+w*(c[1]-a[1]))
        return best
    R,P=at('Neck');Q=[];S=shapes('clothes\\amulet\\amuletofkings.nif');put=lambda v:[v[0]*SIZE[0],v[1]*SIZE[1],(v[2]-99)*SIZE[2]+99+UP]
    L=[put(v) for V,_,_ in S for v in V];push=[max(0,front(v[0],v[2])+.5-v[1]) if v[1]>0 else 0 for v in L];soft=[] # links and stone move as a whole, or they would be pressed flat
    for v in L:
        near=[max(0,1-math.dist((v[0],v[2]),(w[0],w[2]))/3) for w in L];big=max(p for p,n,w in zip(push,near,L) if n>0 and w[1]>0) if v[1]>0 else 0;soft.append(big)
    even=[sum(s*n for s,n in zip(soft,ns))/sum(ns) for ns in ([max(0,1-math.dist(v,w)/3) for w in L] for v in L)];k=0
    for (V,F,uv),pic in zip(S,('amuletdiamond','amulet')):
        W_=[]
        for v in V:x=put(v);x[1]+=even[k];k+=1;W_.append([round(a,4) for a in app(tr(R),sub(x,P))])
        Q.append((W_,normals(W_,F),F,uv,'clothes\\amulet\\%s.dds'%pic,False,[]))
    return nif(Q,'CYP_amulet')
def files():
    "path -> contents, for build_assets.py"
    R=tes4.load();B={r.id:r for r in R};out={}
    for who in OWN:head(who,out,R,B)
    for s,f in(('m','xbase_anim'),('f','xbase_anim_female')):
        b=morrowind('meshes\\%s.nif'%f);out['meshes\\cyrodiil\\cyp_seat_%s.nif'%s]=out['meshes\\cyrodiil\\xcyp_seat_%s.nif'%s]=b;out['meshes\\cyrodiil\\xcyp_seat_%s.kf'%s]=seat(b)
        if s=='m':out['meshes\\cyrodiil\\cyp_emperor_amulet.nif']=amulet(b)
    return out
# --- people
HOURS=(8,20,10,14) # the Emperor from, to; the council from, to
KIND={'CYP_emperor':('Emperor','Noble'),'CYP_councilor':('Councilor','Noble')} # classes of their own, so that nobody else says their lines
def people():return [l.split('|') for l in open(config.DATA+'/council.txt',encoding='utf8').read().splitlines() if l]
def bodies():return [tes3.rec('BODY',[('NAME',(i+'_'+p).encode()+b'\0'),('MODL',('cyrodiil\\%s_%s.nif'%(i.lower(),p)).encode()+b'\0'),('FNAM',r+b'\0'),('BYDT',bytes([k,0,2,0]))]) for i,r in(('CYP_EmperorUriel',b'Imperial'),('CYP_Ocato',b'High Elf')) for k,p in enumerate(('head','hair'))]+[tes3.rec('BODY',[('NAME',b'CYP_EmperorAmulet\0'),('MODL',b'cyrodiil\\cyp_emperor_amulet.nif\0'),('FNAM',b'Imperial\0'),('BYDT',bytes([2,0,0,1]))])]
def robe():
    "The Emperor's robe: Tamriel Data's, with the amulet where the neck is"
    s=next((s for f in tes3.FILES for _,s in tes3.load(f,('CLOT',)) if tes3.z(s[0][1])==ROBE),None)
    if not s:raise SystemExit(ROBE+' is gone')
    return tes3.rec('CLOT',[(t,b'CYP_robe_emperor\0' if t=='NAME' else c) for t,c in s]+[('INDX',b'\2'),('BNAM',b'CYP_EmperorAmulet\0')])
def npc(i,name,race,sex,cls,home,face,hair,level,gold,wear,rank=0):
    zz=lambda s:s.encode('cp1252')+b'\0'
    return tes3.rec('NPC_',[('NAME',zz(i)),('MODL',zz('cyrodiil\\cyp_seat_%s.nif'%sex)),('FNAM',zz(name)),('RNAM',zz(race)),('CNAM',zz(cls)),('ANAM',zz(home)),('BNAM',zz(face)),('KNAM',zz(hair)),('NPDT',struct.pack('<hBBB3xi',level,50,0,rank,gold)),
     ('FLAG',struct.pack('<I',0x18|(sex=='f')))]+[('NPCO',struct.pack('<i32s',1,w.encode())) for w in wear]+[('AIDT',struct.pack('<HBBBB2xI',0,0,60,100,0,0)),('AI_W',struct.pack('<hhB8sB',0,5,0,bytes([60,20,10,0,0,0,0,0]),1))])
def records(donor):
    have={}
    for t,s in tes3.load(tes3.FILES[0],('CLAS',)):g=dict(reversed(s));have[tes3.z(g['NAME'])]=g
    R=[tes3.rec('CLAS',[('NAME',k.encode()+b'\0'),('FNAM',n.encode()+b'\0'),('CLDT',have[c]['CLDT'][:52]+bytes(4)+have[c]['CLDT'][56:]),('DESC',b'One of those who rule the Empire.\0')]) for k,(n,c) in KIND.items()]+bodies()+[robe()]
    R.append(npc('CYP_EmperorUriel','Emperor Uriel Septim VII','Imperial','m','CYP_emperor','','CYP_EmperorUriel_head','CYP_EmperorUriel_hair',40,0,('CYP_robe_emperor','exquisite_shoes_01','exquisite_ring_01','CYO_AmuletofKings')))
    for i,n,s,race,face,wear in people():
        if face not in donor:raise SystemExit('%s has the face of %s, whom Project Cyrodiil no longer has'%(i,face))
        g=donor[face]['g'];R.append(npc(i,n,race,s,'CYP_councilor',talk.faction('ImperialCity'),tes3.z(g['BNAM']),tes3.z(g['KNAM']),12,0,wear.split(',')))
    return R
def ocato(s):
    "High Chancellor Ocato is in cast.txt like everybody else; he gets his own face, a robe that befits him and a body that can sit. s: the fields of his record"
    new={'BNAM':b'CYP_Ocato_head\0','KNAM':b'CYP_Ocato_hair\0','CNAM':b'CYP_councilor\0','RNAM':b'High Elf\0'};s=[(t,new.get(t,c)) for t,c in s if t not in('MODL','NPCO')];k=next(k for k,(t,_) in enumerate(s) if t=='FNAM');s.insert(k,('MODL',b'cyrodiil\\cyp_seat_m.nif\0'))
    return s+[('NPCO',struct.pack('<i32s',1,w)) for w in(b'T_Imp_Ex_RobeNib_01',b'exquisite_shoes_01',b'exquisite_ring_02')]
def lua(refs,B,out):
    "Who sits where. refs: Oblivion's placed objects"
    S=[]
    for r in refs:
        if r.type=='REFR' and r.cell==CELL:
            d=r.d();b=B.get(struct.unpack('<I',d[b'NAME'])[0])
            if b and z(b.d().get(b'EDID',b''))=='ICThrone01':p=struct.unpack('<6f',d[b'DATA']);S.append((math.atan2(p[1],p[0]),p,z(d.get(b'EDID',b''))))
    S.sort(key=lambda s:s[0]);mine=[s for s in S if s[2]=='ICPalaceOcatoChair'];rest=[s for s in S if s[2]!='ICPalaceOcatoChair'];who=people()
    if len(S)!=30 or len(mine)!=1:raise SystemExit('the seats of the Elder Council are not where they should be')
    chosen=[rest[(k*len(rest)+len(rest)//2)//len(who)] for k in range(len(who))];order=list(range(len(who)));random.Random('seats').shuffle(order);L=[]
    def place(i,s,g):
        _,p,_n=s;back=next(x[2] for x in GROUPS if x[0]==g)+6;return "{'%s',%.1f,%.1f,-95,%.3f,'%s',%.1f,%.1f},\n"%(i.lower(),p[0]+back*math.sin(p[5]),p[1]+back*math.cos(p[5]),p[5],g,p[0]*1.115,p[1]*1.115)
    L=[place('CYP_Ocato',mine[0],'cypseat0')]+[place(who[k][0],s,'cypseat%d'%(n%4)) for n,(k,s) in enumerate(zip(order,chosen))]
    with open(out+'/council_data.lua','w',encoding='utf8',newline='\n') as f:
        f.write("-- generated by tools/build_npcs.py. hours: the Emperor from, to, the council from, to. seats: who, where they are when they sit (x, y, z, turned), how, and a spot behind the seat. The Emperor in the same way\n"
         "return{cell=0x%06x,door=0x049810,hours={%d,%d,%d,%d},\nemperor={'cyp_emperoruriel',%.1f,0,%.1f,%.3f,'cypthrone',%.1f,-190},\nguards={{'cyp_guard_imperialcity_cha_mw',850,-262,-31,%.3f},{'cyp_guard_imperialcity_cha_fw',850,262,-31,%.3f}},\nseats={\n%s}}\n"%(CELL,*HOURS,X-54,TOP+2,W,X-120,W,W,''.join(L)))
    print('council',len(who),'seats',len(S))
