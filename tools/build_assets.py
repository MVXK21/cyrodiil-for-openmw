"""Copies the Oblivion models, textures and door/activator sounds the world needs into the mod folder, as loose files at their original paths.
The finished mod then needs neither Oblivion's Data folder nor its archives, and any mod loaded after it can replace a file."""
import struct,os,re,math,collections,time,hashlib,json
from concurrent.futures import ThreadPoolExecutor
import tes4,config,obnif,gates,council,cases
from tes4 import z
t0=time.time();arc=[obnif.Bsa(config.need(config.OBLIVION,'Oblivion - %s.bsa'%n)) for n in('Meshes','Textures - Compressed','Sounds')]
where={k:b for b in arc for k in b.ix}
def get(p):return where[p].read(p)
R=tes4.load(config.BUILD+'/CyrodiilWorld.esm');B={r.id:r for r in R}
# everything placed in the world, and every piece another modder could build with; no creatures, clothing or effects unless placed
KIT=('STAT','DOOR','ACTI','CONT','FURN','LIGH','FLOR','MISC','BOOK','KEYM')
placed={struct.unpack('<I',r.d()[b'NAME'])[0] for r in R if r.type=='REFR'}
models=set();snd=set()
for r in R:
    if r.type in KIT or r.id in placed:
        d=r.d()
        if b'MODL' in d:models.add('meshes\\'+z(d[b'MODL']).lower().replace('/','\\'))
        if r.type in('DOOR','ACTI','CONT'):
            for k in(b'SNAM',b'ANAM',b'BNAM',b'QNAM'):
                s=B.get(struct.unpack('<I',d[k])[0]) if len(d.get(k,b''))==4 else None
                if s and s.type=='SOUN' and b'FNAM' in s.d():snd.add('sound\\'+z(s.d()[b'FNAM']).lower().replace('/','\\'))
ITEMS=json.load(open(config.WORK+'/items.json'));models|=set(ITEMS['models']) # what the player can carry
own={m for m in models if m in where};other=models-own
def textures(m): # length-prefixed paths inside the model
    b=get(m);o=set()
    for q in re.finditer(rb'(?i)\.(?:dds|tga|bmp)',b):
        for l in range(5,200):
            i=q.end()-l
            if i<4:break
            if b[i-4:i]==struct.pack('<I',l):o.add(b[i:q.end()].decode('cp1252').lower().replace('/','\\'));break
    return o
pool=ThreadPoolExecutor(8);tex=set()
for s in pool.map(textures,sorted(own)):
    for t in s:
        t=t.lstrip('\\');i=t.find('textures\\');t=t[i:] if i>=0 else 'textures\\'+t;tex.add(re.sub(r'\.\w+$','.dds',t))
for r in R:
    if r.type=='LTEX' and b'ICON' in r.d():tex.add('textures\\landscape\\'+re.sub(r'\.\w+$','.dds',z(r.d()[b'ICON']).lower().replace('/','\\')))
stem=collections.defaultdict(list) # normal, glow and similar maps: name_n.dds, name_g.dds ...
for k in where:
    q=re.fullmatch(r'(textures\\.*)_\w\.dds',k)
    if q:stem[q[1]].append(k)
files=set(own)
for t in tex:
    if t in where:files.add(t)
    files.update(stem.get(t[:-4],()))
sounds=set()
for s in snd: # a sound record names a file, or a folder of variants
    hit=[s] if s in where else [k for k in where if k.startswith(s.rstrip('\\')+'\\')];sounds.update(hit)
files|=sounds|set(ITEMS['icons'])
# Repairs to models, because OpenMW ignores Oblivion's separate collision shapes: it makes the visible parts of a model solid, if the model carries a flag for it.
#  SOLID   the sterns of three ships have no flag, since in Oblivion an invisible shape of the hull carries whoever stands there. Everybody fell through.
#          "python tests/solid.py" lists the candidates
#  MOVERS  flames, insects and running water, see moving() and flowing(); chosen by what is in them
#  PASS    parts of a model one can walk through from now on: the canopies above the doors of the Bloated Float hang so low that nobody got up the stairs behind them
SHIPS='meshes\\architecture\\ships\\'
FLOOR='meshes\\architecture\\arena\\chorrolarenainteriorground02.nif' # a quarter of the Arena's floor: the same fault
SOLID=(FLOOR,SHIPS+'bloatedfloatcabin01.nif',SHIPS+'shipcabin01.nif');PASS={SHIPS+'bloatedfloathouse01.nif':((4,345),(18,204))} # number of the part, and its triangles to make sure
def extend(p,b,kind,make):
    "Adds blocks of a new kind at the end of a model. make(number of the first new block, parts of the root node) returns the blocks and may change the parts."
    bad=SystemExit(p+' looks different from the model that is known');ver,T,q=obnif.types(b);h=b.index(b'\n')+5+(ver>=0x14000004);n,v=struct.unpack_from('<II',b,h+4);t=h+8
    if ver not in(0x14000004,0x0A020000) or n!=len(T) or T[0] not in('NiNode','NiBillboardNode') or b[-8:]!=struct.pack('<Ii',1,0):raise bad
    if 0<v<=11: # who exported the file, in three short texts
        t+=4
        for _ in range(3):t+=1+b[t]
    k=struct.unpack_from('<H',b,t)[0];L=struct.unpack_from('<I',b,q+4)[0];x=q+8+L
    def refs(o):
        c=struct.unpack_from('<I',b,o)[0]
        if c>999:raise bad
        return list(struct.unpack_from('<%di'%c,b,o+4)),o+4+4*c
    extra,x1=refs(x);props,x2=refs(x1+58);kids,x3=refs(x2+4) # between them: controller, flags and transform; the collision object
    root={'extra':extra,'kids':kids};new=make(n,root);pack=lambda l:struct.pack('<I%di'%len(l),len(l),*l);i=q-2*n # i: the list that gives every block its type
    if kind in T:t2,names=struct.unpack_from('<H',b,i+2*T.index(kind))[0],b[t:i] # the model has blocks of this kind already
    else:t2,names=k,struct.pack('<H',k+1)+b[t+2:i]+struct.pack('<I',len(kind))+kind.encode()
    o=b[:h+4]+struct.pack('<I',n+len(new))+b[h+8:t]+names+b[i:q]+struct.pack('<H',t2)*len(new)
    o+=b[q:x]+pack(root['extra'])+b[x1:x2+4]+pack(root['kids'])+b[x3:-8]+b''.join(new)+b[-8:]
    if obnif.types(o)[1]!=T+[kind]*len(new):raise bad
    return o
def solid(p,b):
    def make(n,root):root['extra'].append(n);return[struct.pack('<I3sI',3,b'BSX',2)] # 2: has collision
    return extend(p,b,'BSXFlags',make)
def passable(p,b):
    T=obnif.types(b)[1];parts=obnif.tris(b)[0]
    def make(n,root): # NiCollisionSwitch: a node whose flags, 0 here, say whether what hangs below it is solid
        shapes=[c for c in root['kids'] if c>=0 and T[c] in obnif.SHAPE];new=[]
        for part,size in PASS[p]:
            if len(shapes)!=len(parts) or len(parts[part][1])!=size:raise SystemExit(p+' has other parts than the model that is known')
            root['kids'][root['kids'].index(shapes[part])]=n+len(new)
            new.append(struct.pack('<IIiH13fIiIiI',0,0,-1,0,0,0,0,1,0,0,0,1,0,0,0,1,1,0,-1,1,shapes[part],0))
        return new
    return extend(p,b,'NiCollisionSwitch',make)
def moving(p,b):
    """Flames are pictures that change several times a second, moths and butterflies fly along a line. OpenMW only starts that by itself below a node of this kind, as Morrowind's
    models have it; without it they stand still."""
    def make(n,root):
        kids=root['kids'];root['kids']=[n] # everything below the root moves below the new node, whose flags, 32, mean: starts by itself
        return[struct.pack('<IIiH13fIiI%diI'%len(kids),0,0,-1,32,0,0,0,1,0,0,0,1,0,0,0,1,1,0,-1,len(kids),*kids,0)]
    return extend(p,b,'NiBSAnimationNode',make)
def flying(p,b):
    """Oblivion's moths and butterflies follow a line of points at an even speed, head first (NiPathInterpolator). OpenMW does not know that, so their flight is written down as places and
    directions at many moments (NiTransformData), as it is for everything else that moves. The points are joined by a smooth curve."""
    bad=SystemExit(p+' looks different from the insect that is known');T,q=obnif.types(b)[1:];n=len(T);isa=lambda i,k:0<=i<n and T[i]==k;at=[]
    for o in range(q,len(b)-62):
        nxt,fl,freq,phase,a,z,node,interp=struct.unpack_from('<iHffffii',b,o)
        if isa(node,'NiNode') and isa(interp,'NiPathInterpolator') and (nxt,fl,freq,phase)==(-1,8,1,0) and struct.unpack_from('<h',b,o+44)[0]==2 and struct.unpack_from('<I',b,o+58)[0]==2:at.append(o)
    if len(at)!=1 or T.count('NiPathInterpolator')!=1:raise bad
    o=at[0];a,z=struct.unpack_from('<2f',b,o+14);c=struct.unpack_from('<I',b,o+54)[0];P=[struct.unpack_from('<3f',b,o+66+40*i) for i in range(c)]
    if not 9<c<999 or P[0]!=P[-1] or not 5<z-a<99 or any(abs(v)>999 for x in P for v in x):raise bad
    P.pop();c-=1;fine=[] # Catmull-Rom, 16 steps from point to point
    for i in range(c):
        A,B,C,D=(P[(i+k)%c] for k in(-1,0,1,2))
        for j in range(16):f=j/16;fine.append([.5*(2*w+(x-v)*f+(2*v-5*w+4*x-y)*f*f+(3*w-v-3*x+y)*f*f*f) for v,w,x,y in zip(A,B,C,D)])
    fine.append(fine[0]);dist=lambda u,v:math.sqrt(sum((x-y)*(x-y) for x,y in zip(u,v)));way=[0]
    for u,v in zip(fine,fine[1:]):way.append(way[-1]+dist(u,v))
    N=2*c;S=[];k=0 # places at even distances
    for i in range(N):
        d=way[-1]*i/N
        while way[k+1]<d:k+=1
        f=(d-way[k])/((way[k+1]-way[k]) or 1);S.append([x+f*(y-x) for x,y in zip(fine[k],fine[k+1])])
    Q=[];side=(0,1,0)
    for i in range(N):
        x,y,w=(v-u for u,v in zip(S[i-1],S[(i+1)%N]));w*=.5;l=math.sqrt(x*x+y*y+w*w);h=math.sqrt(x*x+y*y) # half as steep as the path: they flutter up rather than stand on end
        if h>.05*l:side=(-y/h,x/h,0)
        else:x,y,w,l=side[1],-side[0],0,1
        x,y,w=x/l,y/l,w/l;sx,sy,_=side;g=(sy*w,-sx*w,sx*y-sy*x) # the axes of the body: g its belly, down; side; and ahead
        m=((g[0],sx,x),(g[1],sy,y),(g[2],0,w));t=[1+m[0][0]+m[1][1]+m[2][2],1+m[0][0]-m[1][1]-m[2][2],1-m[0][0]+m[1][1]-m[2][2],1-m[0][0]-m[1][1]+m[2][2]];e=t.index(max(t));r=2*math.sqrt(t[e])
        X,Y,Z=m[2][1]-m[1][2],m[0][2]-m[2][0],m[1][0]-m[0][1];XY,XZ,YZ=m[0][1]+m[1][0],m[0][2]+m[2][0],m[1][2]+m[2][1]
        u=[v/r for v in((t[0],X,Y,Z),(X,t[1],XY,XZ),(Y,XY,t[2],YZ),(Z,XZ,YZ,t[3]))[e]]
        if Q and sum(v*w for v,w in zip(u,Q[-1]))<0:u=[-v for v in u]
        Q.append(u)
    S.append(S[0]);Q.append(Q[0] if sum(v*w for v,w in zip(Q[0],Q[-1]))>=0 else [-v for v in Q[0]]);e=z-a;line=lambda l,d:b''.join(struct.pack('<%df'%(1+len(x)),round(e*i/N,4),*(round(v,d) for v in x)) for i,x in enumerate(l))
    data=struct.pack('<II',N+1,1)+line(Q,5)+struct.pack('<II',N+1,1)+line(S,3)+struct.pack('<I',0);none=-3.4028234663852886e38
    b=b[:o+14]+struct.pack('<ff',0,round(e,4))+b[o+22:o+26]+struct.pack('<i',n+1)+b[o+30:]
    return extend(p,extend(p,b,'NiTransformData',lambda n,root:[data]),'NiTransformInterpolator',lambda n,root:[struct.pack('<8fi',*[none]*8,n-1)])
def flowing(p,b):
    """Water runs because its picture slides over the surface. Oblivion moves the picture itself (NiTextureTransformController), which OpenMW does not know. Morrowind moves it on each surface
    that shows it (NiUVController), which OpenMW plays. So the same movement is written down again in Morrowind's way, and the old one is taken off, in case OpenMW learns it one day."""
    bad=SystemExit(p+' looks different from the water that is known');T,q=obnif.types(b)[1:];n=len(T);b=bytearray(b);isa=lambda i,k:0<=i<n and T[i]==k;run={}
    for o in range(q,len(b)-39):
        nxt,fl,freq,phase,a,z,prop,interp,_,slot,op=struct.unpack_from('<iHffffiiBII',b,o)
        if not(isa(prop,'NiTexturingProperty') and isa(interp,'NiFloatInterpolator') and slot<10 and op<5):continue
        data,c,kind=struct.unpack_from('<iII',b,o+43);k=struct.unpack_from('<8f',b,o+55) # the interpolator and its two keys, each a time, a value and two slopes, come right behind
        if (nxt,fl,freq,phase,a,slot,op,c,kind)!=(-1,8,1,0,0,0,1,2,2) or not isa(data,'NiFloatData') or prop in run or k[:2]!=(0,0) or k[4]!=z or abs(k[3]-k[5])+abs(k[6]-k[5])>1e-4:raise bad # an even slide, from start to end, over and over
        me=struct.pack('<i',[i for i,t in enumerate(T) if t=='NiTextureTransformController'][len(run)]);at=[m.start() for m in re.finditer(re.escape(me)+rb'[\x00-\x04]\0\0\0[\x07-\x09]\0\0\0\x01',b)]
        if len(at)!=1:raise bad
        run[prop]=(z,k[5]);b[at[0]:at[0]+4]=struct.pack('<i',-1)
    if len(run)!=T.count('NiTextureTransformController'):raise bad
    P=sorted(run);users=0;heads=obnif.heads(bytes(b));m=len(P)
    for i,(o,props) in heads.items(): # o: where the transform of a surface starts. Before it are its controller and two bytes of flags
        w=[x for x in props if x in run]
        if T[i] not in obnif.SHAPE or not w:continue
        if len(w)>1 or struct.unpack_from('<i',b,o-6)[0]!=-1:raise bad
        struct.pack_into('<i',b,o-6,n+m+P.index(w[0]));users+=1
    if users<m:raise bad
    b=extend(p,bytes(b),'NiUVData',lambda n,root:[struct.pack('<IIIffffII',0,2,1,0,0,run[x][0],run[x][1],0,0) for x in P]) # nothing sideways; downwards two keys in a straight line; no change of size
    b=extend(p,b,'NiUVController',lambda n,root:[struct.pack('<iHffffiHi',-1,8,1,0,0,run[x][0],next(i for i,(_,l) in heads.items() if x in l and T[i] in obnif.SHAPE),0,n-m+j) for j,x in enumerate(P)])
    return moving(p,b)
def flame(p,b):return re.match(r'meshes\\(fire|dungeons\\misc\\fx)\\',p) and b'NiFlipController' in b
def insect(p,b):return re.match(r'meshes\\landscape\\misc(butterfly|moth)\d',p) and b'NiPathInterpolator' in b
def water(p,b):return re.match(r'meshes\\landscape\\landscapewater',p) and b'NiTextureTransformController' in b
DEER='sky/r/xsky_deer01.kf'
def even(b):
    """The deer of Tamriel Data runs by jerks: its running animation carries it 208 units forward in 1.06 seconds and then holds it still for a third of a second, in every bound. Here the same way is
    spread over the whole bound. Everything else in the file stays."""
    line=[(7.2667,0),(8.3333,208.15),(8.6,208.15),(9.6667,208.15)];at=[] # time and place of the keys from the start of the bound to the end of the run
    for o in range(0,len(b)-64):
        if b[o+4:o+8]==b'\0'*4 and all(abs(x-y)<.01 for i,w in enumerate(line) for x,y in zip(struct.unpack_from('<4f',b,o+16*i),(w[0],0,w[1],0))):at.append(o)
    if len(at)!=1:raise SystemExit(DEER+' looks different from the animation that is known')
    o=at[0];a,z=struct.unpack_from('<f',b,o)[0],8.6667;way=struct.unpack_from('<f',b,o+24)[0];b=bytearray(b) # z: where the bound starts anew, see its text keys
    for i,t in((1,8.0),(2,z)):struct.pack_into('<4f',b,o+16*i,round(t,4),0,round(way*(t-a)/(z-a),4),0)
    return bytes(b)
def cut(p,b):
    "Anvil's gatehouses are open on one side only; on the other there is wall. open_cities.py puts two of them back to back, so the wall behind the opening can go."
    at=[];obnif.tris(b,at);bad=SystemExit(p+' looks different from the model that is known');gone=0
    behind=lambda q:max(v[1] for v in q)-min(v[1] for v in q)<1 and max(v[2] for v in q)-min(v[2] for v in q)>1200 and max(abs(v[0]) for v in q)<330 # four tall triangles between the towers
    for a,e,raw in reversed(at):
        n,k=struct.unpack_from('<2H',b,a);ln=struct.unpack_from('<%dH'%k,b,a+4);o=a+5+2*k;S=[] # the strips
        for l in ln:S.append(struct.unpack_from('<%dH'%l,b,o));o+=2*l
        if o!=e or not b[a+4+2*k]:raise bad
        flat=[(s[i],s[i+1],s[i+2]) if i%2==0 else (s[i+1],s[i],s[i+2]) for s in S for i in range(len(s)-2) if len({s[i],s[i+1],s[i+2]})==3];v=[raw[i:i+3] for i in range(0,len(raw),3)]
        if not any(behind([v[i] for i in t]) for t in flat):continue
        keep=[t for t in flat if not behind([v[i] for i in t])];gone+=len(flat)-len(keep)
        b=b[:a]+struct.pack('<2H',len(keep),len(keep))+struct.pack('<%dH'%len(keep),*[3]*len(keep))+b'\x01'+struct.pack('<%dH'%(3*len(keep)),*[i for t in keep for i in t])+b[e:]
    if gone!=4:raise bad
    print('gatehouse of Anvil, triangles behind the opening',gone);return b
GATE={'meshes\\architecture\\'+k:n for k,n in(('castle\\castlegatechorrol01.nif',2),('castle\\anvil\\ancastlegate01.nif',4),('castle\\bravil\\bravilentancegate01.nif',4),('castle\\leyawiin\\castlegateleyawiin.nif',12),('cheydinhal\\castlegatecheydinhal01.nif',14))}
def opened(p,b):
    "The passage of these gatehouses is shut by a part of the model, because behind it another land began in Oblivion (see open_cities.py). It goes below the ground. GATE: how many triangles it has."
    size=lambda v,k:max(q[k] for q in v)-min(q[k] for q in v);was=obnif.tris(b)[0];l=[i for i,(v,t) in enumerate(was) if len(t)==GATE[p] and size(v,1)<30 and size(v,0)>200 and size(v,2)>300];hit=[]
    for i,(o,_) in sorted(obnif.heads(b).items()):
        c=bytearray(b);struct.pack_into('<f',c,o+8,struct.unpack_from('<f',b,o+8)[0]-900);now=obnif.tris(bytes(c))[0];moved=[j for j,(x,y) in enumerate(zip(was,now)) if x[0]!=y[0]]
        if moved==l:hit.append(bytes(c))
    if len(l)!=1 or not hit:raise SystemExit(p+' looks different from the model that is known')
    return cut(p,hit[-1]) if 'anvil' in p else hit[-1]
UPPER='meshes\\architecture\\cheydinhal\\cheydinhalhouseupper02interior.nif'
def shift(p,b,way):
    "Moves corners of the visible shapes: way(x,y,z) says where to"
    at=[];was=obnif.tris(b,at)[0];left=set(range(len(was)));out=bytearray(b);want={};moved=0
    for _,_,raw in at:
        n=len(raw)//3;hit=next((i for i in sorted(left) if len(was[i][0])==n and all(abs(was[i][0][j][k]-raw[3*j+k]-was[i][0][0][k]+raw[k])<.05 for j in range(n) for k in range(3))),None)
        if hit is None:continue
        left.discard(hit);V=was[hit][0];new=[way(*v) for v in V];want[hit]=new
        if all(math.dist(a,c)<.01 for a,c in zip(V,new)):continue
        moved+=sum(math.dist(a,c)>.01 for a,c in zip(V,new));old=struct.pack('<%df'%len(raw),*raw);q=b.find(old)
        if q<0 or b.find(old,q+1)>=0:raise SystemExit(p+' looks different from the model that is known')
        R=[[x-V[0][k]+raw[k] for k,x in enumerate(v)] for v in new];out[q:q+12*n]=b''.join(struct.pack('<3f',*v) for v in R);c=[(min(v[k] for v in R)+max(v[k] for v in R))/2 for k in range(3)]
        e=q+12*n;nuv,hn=struct.unpack_from('<HB',b,e);e+=3+(12*n if hn else 0)+(24*n if hn and nuv&0xf000 else 0);struct.pack_into('<4f',out,e,*c,max(math.dist(c,v) for v in R)) # middle and size
    now=obnif.tris(bytes(out))[0]
    if left or not moved or not now or any(math.dist(x,y)>.05 for i,w in want.items() for x,y in zip(now[i][0],w)):raise SystemExit(p+' looks different from the model that is known')
    print('corners moved',p.split('\\')[-1],moved);return bytes(out)
def headroom(x,y,z):
    "The upper floor of this house reaches so far over the stairs that nobody gets down without crouching. Its edge, with the banister, moves back by 50."
    if not(-270<x<-30 and 31<y<47 and -65<z<65 or -270<x<-30 and -64<y<=31 and -65<z<-10):return x,y,z
    return x,31-50+(y-31) if y>31 else -64+(y+64)*45/95,z
WALLS={'meshes\\'+m for m in gates.HOLE};MADE={'meshes\\cyrodiil\\'+f:config.WORK+'/gates/'+f for f in os.listdir(config.WORK+'/gates')} # passages and walkways, from open_cities.py
SEATED=council.files() # the Emperor's face, and people who can sit
def lit(p,b):
    """Some surfaces reflect no light from around, only the sun's (an ambient colour of black, or nearly). Oblivion does not mind, OpenMW shows their shaded side pitch black: a cart by the road to
    Bruma, beams and walls in Bruma and Skingrad. They get the colour that they reflect from the sun, as nearly all other models have it."""
    if b.find(b'NiMaterialProperty')<0:return b
    try:_,T,s=obnif.types(b)
    except Exception:return b # an older layout, see tests/solid.py
    n=len(T);o=None
    for m in re.finditer(rb'(?=\0\0\0\0(....))',b[s:],re.S): # the name of the material, no extras, a controller or none; then the colours: ambient, sunlight, shine, glow; how glossy, how solid
        i=s+m.start()+8;l=0
        if i+56>len(b) or not -1<=struct.unpack('<i',m[1])[0]<n:continue
        f=struct.unpack_from('<14f',b,i)
        if not(all(0<=x<=1.0001 and(x==0 or x>1e-4) for x in f[:9]) and max(f[:3])<.3*max(f[3:6]) and all(0<=x<=50 and(x==0 or x>1e-4) for x in f[9:12]) and .01<=f[12]<=1000 and 0<=f[13]<=1.0001):continue
        if any(i-12-l>=s and struct.unpack_from('<I',b,i-12-l)[0]==l and all(31<x<127 for x in b[i-8-l:i-8]) for l in range(1,100)):
            o=o or bytearray(b);o[i:i+12]=b[i+12:i+24]
    if o:dark.append(p)
    return bytes(o or b)
dark=[]
def repaired(p,b):return lit(p,mended(p,b)) if p.endswith('.nif') else b
def mended(p,b):
    if p in GATE:return opened(p,b)
    if p in WALLS:return gates.cut(p,b)
    if p==UPPER:return shift(p,b,headroom)
    if p in SOLID:return solid(p,b)
    if p in PASS:return passable(p,b)
    if flame(p,b):return moving(p,b)
    if insect(p,b):return moving(p,flying(p,b))
    return flowing(p,b) if water(p,b) else b
if not own.issuperset(SOLID+tuple(PASS)+tuple(GATE)+tuple(WALLS)):raise SystemExit('ships, gates or walls whose models are repaired are gone')
def one(p):
    b=SEATED[p] if p in SEATED else open(MADE[p],'rb').read() if p in MADE else cases.opened(get(ITEMS['cases'][p])) if p in ITEMS['cases'] else even(config.mesh(DEER)) if p==OURS else repaired(p,get(ITEMS['icons'].get(p,p)));fn=config.BUILD+'/'+p.replace('\\','/');h=hashlib.sha1(b).hexdigest()
    if not(os.path.exists(fn) and os.path.getsize(fn)==len(b) and open(fn,'rb').read()==b):
        os.makedirs(os.path.dirname(fn),exist_ok=True)
        with open(fn,'wb') as f:f.write(b)
    return p,len(b),h
OURS='meshes\\'+DEER.replace('/','\\');done=sorted(pool.map(one,sorted(files|{OURS}|set(MADE)|set(SEATED)|set(ITEMS['cases']))));print('models no longer black in the shade',len(dark));print('models that move: flames, insects, water',*(sum(1 for f in files if f.endswith('.nif') and f in own and k(f,get(f))) for k in(flame,insect,water)));keep={p for p,_,_ in done}
for top in('meshes','textures','sound','icons'): # leftovers of an earlier build
    for d,_,fs in os.walk(config.BUILD+'/'+top):
        for f in fs:
            p=os.path.relpath(os.path.join(d,f),config.BUILD).lower()
            if p not in keep:os.remove(os.path.join(d,f))
    for d,_,_ in os.walk(config.BUILD+'/'+top,topdown=False):
        if not os.listdir(d):os.rmdir(d) # and the folders they leave empty
read=json.load(open(config.WORK+'/meshes.json'));read.update({k.lower():config.READ[k.lower()] for k in(DEER,council.ROBE_MESH)});json.dump(read,open(config.WORK+'/meshes.json','w'),indent=0,sort_keys=True) # build.py checks these models too from now on
json.dump(hashlib.sha1('\n'.join('%s %s'%(p,h) for p,_,h in done).encode()).hexdigest(),open(config.WORK+'/assets.json','w'))
size=collections.Counter()
for p,n,_ in done:size[p.split('\\')[0]]+=n
print('files',len(done),{k:'%.0f MB'%(v/1e6) for k,v in size.items()},'%.0f s'%(time.time()-t0))
print('models from Tamriel Data or not in the archive',len(other));print('sounds',len(snd),'files',len(sounds))
