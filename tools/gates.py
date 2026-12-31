"""The Imperial City without doors between its districts, and walls that are whole when seen from above.
In Oblivion each district was a land of its own. Its walls were made to be looked at from one side, and a passage ended at a door at the back of a niche. In the open city two such walls stand
back to back. So the backs of the niches go (cut, for build_assets.py), and a vaulted passage joins each two of them, with stairs where one district lies higher (passages). On top, a walkway
closes the gap between the two walls, and where one wall is higher than the other it gets a back of stone (walkways). The new pieces are models of our own, written here; open_cities.py places them."""
import math,struct,collections,os
import niches
P='architecture\\imperialcity\\';S=math.sqrt(3)/2
TILE='textures\\architecture\\imperialcity\\';BLOCK,COBBLE,PLAIN=(TILE+'ichcol02.dds',256),(TILE+'iccobblestones01.dds',392),(TILE+'icwallblock02.dds',200)
# where the door stood in the model, which way it looked, how far before it the hole begins, half its width, height of the floor and of where the arch begins
HOLE={P+k+'.nif':v for k,v in{'icwall01':((715.4,-168.1),(-.5,-S),36,149,-185.3,103),'icwall02':((715.4,168.1),(-.5,S),36,149,-185.3,103),'icpalacewall01':((-4327,0),(1,0),-5,120,100,384),
 'icinnerwall01':((-23,0),(-1,0),-3,120,-413,-128),'icexteriorwall01':((-978,0),(-1,0),-6,123,-768,-480),'icouterwall01':((-1084,0),(1,0),0,124,-768,-480),'icouterwall03':((-784,-1281),(.5,S),-21,124,-618,-330),
 'icauinnerwall01':((-1519.5,2629.6),(.5,-S),-15,120,100,384),'icauouterwall01':((-1681.8,2912.6),(-.5,S),-15,120,100,384),'icprisoninnerwall01':((-1135.2,-1966),(.5,S),-14,120,100,384),'icprisonouterwall01':((-1292.2,-2240.2),(-.5,-S),-6,120,100,384)}.items()}
WIDE=(P+'icwall01.nif',P+'icwall02.nif') # thin walls: here the whole niche goes, not only its back
SLAB={P+'icouterwall03.nif':(102,33)} # so far beyond the hole the paving of the Arboretum reaches, and so much higher than the floor of the wall it lies; the stairs begin there
LANDING=111 # how far before the hole the landing of the palace wall reaches; the stairs may cover it
def hole(m):
    "The same, after niches.py has made the niche less deep"
    at,way,s,r,floor,spring=HOLE[m]
    if m in niches.NICHE and m not in WIDE:s+=niches.way(m,s)
    return at,way,s,r,floor,spring
def cut(p,b):
    "Takes the back out of the niche of a wall."
    import obnif
    m=p.replace('meshes\\','',1);bad=SystemExit(p+' looks different from the model that is known')
    if m in niches.NICHE and m not in WIDE:b=niches.press(p,b)
    (a0,b0),(f,g),s0,r,floor,spring=hole(m);at=[];was=obnif.tris(b,at)[0];left=set(range(len(was)));gone=0;moved=0;out=bytearray(b);edits=[]
    def local(v):x,y=v[0]-a0,v[1]-b0;return x*f+y*g,-x*g+y*f,v[2]-floor
    for start,end,raw in at:
        n=len(raw)//3;hit=None
        for i in sorted(left):
            V=was[i][0]
            if len(V)==n and all(abs(V[j][k]-raw[3*j+k]-V[0][k]+raw[k])<.05 for j in range(n) for k in range(3)):hit=i;break
        if hit is None:continue # the simple shape that Oblivion itself walks against
        left.discard(hit);V=was[hit][0];L=[local(v) for v in V];o=[V[0][k]-raw[k] for k in range(3)]
        if m in WIDE:
            low=lambda t,L=L:all(L[i][2]<3 for i in t)
            drop=lambda t,L=L:min(L[i][0] for i in t)<s0-1.5 and max(L[i][0] for i in t)<s0+8 and max(abs(L[i][1]) for i in t)<205 and max(L[i][2] for i in t)<500 and not low(t,L)
            new=[]
            for (s,t,h),v in zip(L,V): # the floor ends below the opening; the plinths beside it end where the opening does
                w=0;u=0
                if h<3 and s<s0-6 and abs(t)<205:w=s0-6-s
                elif s0-1<s<s0+8 and 130<abs(t)<138 and h<140:u=(r-abs(t))*(1 if t>0 else -1)
                moved+=bool(w or u);new.append((v[0]+w*f-u*g,v[1]+w*g+u*f,v[2]))
            if new!=[tuple(v) for v in V]:
                q=b.find(struct.pack('<%df'%len(raw),*raw))
                if q<0 or b.find(struct.pack('<%df'%len(raw),*raw),q+1)>=0:raise bad
                R=[[v[k]-o[k] for k in range(3)] for v in new];out[q:q+12*n]=b''.join(struct.pack('<3f',*v) for v in R)
                c=[(min(v[k] for v in R)+max(v[k] for v in R))/2 for k in range(3)];e=q+12*n;nuv,hn=struct.unpack_from('<HB',b,e);e+=3+(12*n if hn else 0)+(24*n if hn and nuv&0xf000 else 0);struct.pack_into('<4f',out,e,*c,max(math.dist(c,v) for v in R)) # middle and size
        else:drop=lambda t,L=L:all(abs(L[i][0]-s0)<4 and abs(L[i][1])<r+4 and L[i][2]<spring-floor+r+8 for i in t) and max(L[i][2] for i in t)>2 # also the sill
        edits.append((start,end,drop,n))
    if left:raise bad
    b=bytes(out)
    for a,e,drop,n in sorted(edits,key=lambda x:-x[0]):
        N,k=struct.unpack_from('<2H',b,a);ln=struct.unpack_from('<%dH'%k,b,a+4);o=a+5+2*k;Z=[]
        for l in ln:Z.append(struct.unpack_from('<%dH'%l,b,o));o+=2*l
        if o!=e or not b[a+4+2*k]:raise bad
        flat=[(s[i],s[i+1],s[i+2]) if i%2==0 else (s[i+1],s[i],s[i+2]) for s in Z for i in range(len(s)-2) if len({s[i],s[i+1],s[i+2]})==3];keep=[t for t in flat if not drop(t)]
        if len(keep)==len(flat):continue
        gone+=len(flat)-len(keep);keep=keep or [(0,0,0)] # no shape without triangles
        b=b[:a]+struct.pack('<2H',len(keep),len(keep))+struct.pack('<%dH'%len(keep),*[3]*len(keep))+b'\x01'+struct.pack('<%dH'%(3*len(keep)),*[i for t in keep for i in t])+b[e:]
    if gone<14 or m in WIDE and moved<8 or obnif.tris(b)[0] is None:raise bad
    print('back of the niche taken out',m.split('\\')[-1],'triangles',gone,'corners moved',moved);return b
# --- models of our own, in Morrowind's format
class Model:
    def __init__(s,at):s.at=at;s.parts=collections.OrderedDict()
    def quad(s,tile,*c,towards=None,uv=None):
        "Four corners, or three; towards: a point on the side it is seen from. The picture follows the surface."
        c=[tuple(p) for p in c];sub=lambda a,b:[a[k]-b[k] for k in range(3)];cross=lambda a,b:[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];dot=lambda a,b:sum(x*y for x,y in zip(a,b))
        n=cross(sub(c[2],c[0]),sub(c[-1],c[1]));l=math.hypot(*n)
        if l<1e-6:return
        if towards is not None and dot(n,sub(towards,c[0]))<0:
            c=c[::-1];n=[-x for x in n]
            if uv:uv=uv[::-1]
        n=[x/l for x in n];V=s.parts.setdefault(tile,([],[],[],[]));k=len(V[0]);w=tile[1]
        if uv is None:
            if abs(n[2])>.75:uv=[(p[0]/w,p[1]/w) for p in c]
            else:q=math.hypot(n[0],n[1]);uv=[((-p[0]*n[1]+p[1]*n[0])/q/w,-p[2]/w) for p in c]
        else:uv=[(a/w,b/w) for a,b in uv]
        base=[math.floor(min(u[i] for u in uv)) for i in(0,1)]
        for p,u in zip(c,uv):V[0].append(tuple(p[i]-s.at[i] for i in range(3)));V[1].append(n);V[2].append((u[0]-base[0],u[1]-base[1]))
        V[3].extend((k,k+i,k+i+1) for i in range(1,len(c)-1))
    def nif(s):
        T=lambda t:struct.pack('<I',len(t))+t.encode();none=struct.pack('<i',-1);ident=struct.pack('<3f9f4f',0,0,0,1,0,0,0,1,0,0,0,1,1,0,0,0);B=[];n=len(s.parts)
        head=lambda k,name,props:T(k)+T(name)+none+none+struct.pack('<H',4 if k=='NiTriShape' else 0)+ident+struct.pack('<I',len(props))+struct.pack('<%di'%len(props),*props)+struct.pack('<I',0)
        B.append(head('NiNode','CyrodiilWall',[])+struct.pack('<I',n)+struct.pack('<%di'%n,*[1+5*i for i in range(n)])+struct.pack('<I',0))
        for i,((pic,_),(V,N,U,F)) in enumerate(s.parts.items()):
            k=1+5*i;assert len(V)<65000;lo=[min(v[a] for v in V) for a in range(3)];hi=[max(v[a] for v in V) for a in range(3)];c=[(x+y)/2 for x,y in zip(lo,hi)];f=lambda l:b''.join(struct.pack('<%df'%len(x),*(round(y,4) for y in x)) for x in l)
            B.append(head('NiTriShape','wall%d'%i,[k+1,k+3])+struct.pack('<ii',k+4,-1))
            B.append(T('NiTexturingProperty')+T('')+none+none+struct.pack('<HIII',0,2,7,1)+struct.pack('<iIIIhhH',k+2,3,2,0,0,-75,0)+struct.pack('<6I',*[0]*6))
            B.append(T('NiSourceTexture')+T('')+none+none+struct.pack('<B',1)+T(pic.split('textures\\')[1])+struct.pack('<IIIB',5,2,3,1))
            B.append(T('NiMaterialProperty')+T('')+none+none+struct.pack('<H12fff',1,1,1,1,1,1,1,0,0,0,0,0,0,10,1))
            B.append(T('NiTriShapeData')+struct.pack('<HI',len(V),1)+f(V)+struct.pack('<I',1)+f(N)+struct.pack('<4f',*c,max(math.dist(v,c) for v in V))+struct.pack('<IHI',0,1,1)+f(U)+struct.pack('<HI',len(F),3*len(F))+b''.join(struct.pack('<3H',*t) for t in F)+struct.pack('<H',0))
        return b'NetImmerse File Format, Version 4.0.0.2\n'+struct.pack('<II',0x04000002,len(B))+b''.join(B)+struct.pack('<Ii',1,0)
def openings(refs):
    "refs: [(number, model, (x,y,z,turns))] -> the holes in the walls as they stand in the city"
    out=[]
    for i,m,p in refs:
        if m not in HOLE:continue
        (x,y),(f,g),s,r,floor,spring=hole(m);c,k=math.cos(p[5]),math.sin(p[5]);turn=lambda a,b:(a*c+b*k,-a*k+b*c);wx,wy=turn(x+s*f,y+s*g);d=turn(f,g)
        out.append(dict(i=i,m=m,at=(p[0]+wx,p[1]+wy),way=d,r=r,floor=p[2]+floor,spring=p[2]+spring))
    pairs=[];shut=[];todo=sorted(out,key=lambda o:o['i'])
    while todo:
        a=todo.pop(0);b=min(todo,key=lambda b:math.dist(a['at'],b['at'])) if todo else None
        if not b or math.dist(a['at'],b['at'])>480 or a['way'][0]*b['way'][0]+a['way'][1]*b['way'][1]>-.99:shut.append(a);continue
        todo.remove(b);pairs.append((a,b) if a['floor']>=b['floor'] else (b,a)) # the higher side first
    if len(pairs)!=17 or [a['i'] for a in shut]!=[TUNNEL]:raise SystemExit('the gates of the Imperial City are not where they should be: %d, %s'%(len(pairs),['%06x'%a['i'] for a in shut]))
    return sorted(pairs,key=lambda p:min(p[0]['i'],p[1]['i'])),shut[0]
TUNNEL=0x165f5a # the wall of the Temple District with the door to the Waterfront: that leads through a long tunnel nobody sees, so the door stays, and the hole behind it is closed
def back(a):
    M=Model((*a['at'],a['floor']));f,g=a['way'];r=a['r']+3;p=lambda t,h,s=-1:(a['at'][0]+f*s-g*t,a['at'][1]+g*s+f*t,a['floor']+h);h=a['spring']-a['floor']+r;M.quad(BLOCK,p(-r,-6),p(r,-6),p(r,h),p(-r,h),towards=p(0,h/2,99));return M
ARC=12
def passage(a,b):
    "The way through the wall between two holes"
    at=((a['at'][0]+b['at'][0])/2,(a['at'][1]+b['at'][1])/2,b['floor']);M=Model(at);wide=a['m'] in WIDE
    def ring(o,mirror):
        s=-1 if wide else 17 if o['m'] in niches.NICHE else 9;r=o['r']+3;f,g=o['way'];l=[(-r,-6),(-r,o['spring']-o['floor'])]+[(-r*math.cos(math.pi*k/ARC),o['spring']-o['floor']+r*math.sin(math.pi*k/ARC)) for k in range(1,ARC)]+[(r,o['spring']-o['floor']),(r,-6)]
        return[(o['at'][0]+f*s-g*t*mirror,o['at'][1]+g*s+f*t*mirror,o['floor']+h) for t,h in l],s
    A,s=ring(a,1);B,_=ring(b,-1);mid=lambda R,k:((R[0][0]+R[-1][0])/2,(R[0][1]+R[-1][1])/2,R[1][2])
    run=0
    for i in range(len(A)-1): # sides and vault
        c=[(A[i][k]+A[i+1][k]+B[i][k]+B[i+1][k])/4 for k in range(3)];e=[(mid(A,0)[k]+mid(B,0)[k])/2 for k in range(3)];w=math.dist(A[i],A[i+1]);l=math.dist(A[i],B[i]);M.quad(BLOCK,A[i],B[i],B[i+1],A[i+1],towards=e,uv=[(0,-run),(l,-run),(l,-run-w),(0,-run-w)]);run+=w
    drop=a['floor']-b['floor'];up=lambda p:(p[0],p[1],p[2]+1e4)
    side=lambda o,s,t:(o['at'][0]+o['way'][0]*s-o['way'][1]*t,o['at'][1]+o['way'][1]*s+o['way'][0]*t)
    if drop<60: # a floor, level or as a gentle ramp
        s=8 if wide else 4;r=a['r']+2;c=[(*side(a,s,-r),a['floor']-.5),(*side(a,s,r),a['floor']-.5),(*side(b,s,-r),b['floor']-.5),(*side(b,s,r),b['floor']-.5)];l=math.dist(c[0],c[3]);M.quad(COBBLE,*c,towards=up(c[0]),uv=[(0,0),(2*r,0),(2*r,l),(0,l)])
        return M,0
    first,above=SLAB.get(a['m'],(0,0));top=a['floor']+above;drop+=above+36 if first else 0;gap=math.dist(a['at'],b['at'])-first;far=LANDING if b['m']==P+'icpalacewall01.nif' else drop*28/24-gap;n=math.ceil(drop/24.2);h=drop/n # stairs, as steep as those of the city. The bridge to the University lies up to 36 lower than the floor of the wall
    ends=[(side(b,-gap,0) if first else side(a,0,0),0),(side(b,far,0),1)];length=math.dist(ends[0][0],ends[1][0]);d=[(ends[1][0][k]-ends[0][0][k])/length for k in(0,1)];q=(-d[1],d[0]);tread=length/n
    def half(k): # the niche of the palace wall widens in steps
        s=far-length+k*tread
        return b['r']+1 if s<53 or b['m']!=P+'icpalacewall01.nif' else 155 if s<101 else 191
    pt=lambda k,t,z:(ends[0][0][0]+d[0]*tread*k+q[0]*t,ends[0][0][1]+d[1]*tread*k+q[1]*t,z)
    for k in range(n): # step k: a riser at its beginning, then the tread
        z=top-h*(k+1);w=half(k+.1);e=k+1 if k<n-1 else n
        M.quad(PLAIN,pt(k,-w,z),pt(k,w,z),pt(k,w,z+h),pt(k,-w,z+h),towards=pt(k+50,0,z+h/2),uv=[(0,h),(2*w,h),(2*w,0),(0,0)])
        if k<n-1:
            M.quad(PLAIN,pt(k,-w,z),pt(k,w,z),pt(e,w,z),pt(e,-w,z),towards=pt(k,0,z+1e4),uv=[(0,0),(2*w,0),(2*w,tread),(0,tread)])
            for t in(-w,w):M.quad(PLAIN,pt(k,t,z),pt(e,t,z),pt(e,t,b['floor']-40),pt(k,t,b['floor']-40),towards=pt(k,9*t,z))
    return M,round(math.degrees(math.atan2(drop,length)))
# rings of walls: middle, models that look outward and inward
RINGS=[('City',(28672,63424),'icexteriorwall','icouterwall'),('Palace',(28672,63424),'icinnerwall','icpalacewall'),('University',(37952,47328),'icauouterwall','icauinnerwall'),('Prison',(37440,78592),'icprisonouterwall','icprisoninnerwall')]
def rim(refs,tris,name,mid,outward,count):
    "Where the back of the battlements ends: for each of count directions the distance from the middle and the height"
    hit=[[] for _ in range(count)]
    for i,m,p in refs:
        if not m.startswith(P+name) or 'house' in m:continue
        E=collections.Counter();top=-1e9;c,k=math.cos(p[5]),math.sin(p[5])
        for V,t in tris(m):
            R=[tuple(round(x) for x in v) for v in V];top=max([top]+[v[2] for v in R])
            for F in t:
                q=[R[j] for j in F]
                if len(set(q))==3:
                    for j in range(3):E[tuple(sorted((q[j],q[(j+1)%3])))]+=1
        for (u,v),n in sorted(E.items()):
            if n%2==0 or abs(u[2]-v[2])>2 or not top-340<(u[2]+v[2])/2<top-310:continue
            W=[(p[0]+x*c+y*k-mid[0],p[1]-x*k+y*c-mid[1],p[2]+z) for x,y,z in(u,v)];a=[math.atan2(w[1],w[0])/2/math.pi*count for w in W];d=(a[1]-a[0]+count/2)%count-count/2
            if abs(d)<1e-6:continue
            for j in range(math.ceil(min(a[0],a[0]+d)),math.floor(max(a[0],a[0]+d))+1): # where the ray of direction j crosses the edge
                f=(math.cos(2*math.pi*j/count),math.sin(2*math.pi*j/count));e=(W[1][0]-W[0][0],W[1][1]-W[0][1]);den=f[0]*e[1]-f[1]*e[0]
                if abs(den)>1e-9:hit[j%count].append(((W[0][0]*e[1]-W[0][1]*e[0])/den,W[0][2]))
    got=[(min(l) if outward else max(l)) if l else None for l in hit];known=[j for j in range(count) if got[j]]
    if len(known)<count*.8:raise SystemExit('the walls %s look different from those that are known'%name)
    for j in range(count): # behind towers
        if not got[j]:
            a=next(k for k in range(1,count) if hit[(j-k)%count]);b=next(k for k in range(1,count) if hit[(j+k)%count]);A,B=got[(j-a)%count],got[(j+b)%count]
            if not hit[j]:got[j]=tuple(x+(y-x)*a/(a+b) for x,y in zip(A,B))
    return got,count-len(known)
def doors(w):
    "The doors between districts, and between the city and its bridges"
    D={q[0]:(q,struct.unpack_from('<I',q[3][b'XTEL'])[0]) for l in w.refs.values() for q in l if b'XTEL' in q[3] and 'icwalldoor01' in q[2][1]}
    out={i for i,(q,o) in D.items() if o in D and math.dist(q[1][:2],D[o][0][1][:2])<1000}
    if len(out)!=34:raise SystemExit('%d doors between the districts of the Imperial City instead of 34'%len(out))
    return out
def walkways(refs,tris):
    out=[]
    for name,mid,o,i in RINGS:
        count=720 if name=='City' else 360;A,ga=rim(refs,tris,o,mid,True,count);B,gb=rim(refs,tris,i,mid,False,count);piece=count//12 if count==720 or name=='Palace' else count//6
        if any(a[0]-b[0]<40 for a,b in zip(A,B)):raise SystemExit('the two walls of the ring %s run through each other'%name)
        at=lambda j,r,z:(mid[0]+r*math.cos(2*math.pi*j/count),mid[1]+r*math.sin(2*math.pi*j/count),z)
        for k in range(0,count,piece):
            j=k+piece//2;M=Model(tuple(round(x) for x in at(j,(A[j][0]+B[j][0])/2,min(A[j][1],B[j][1]))))
            for j in range(k,k+piece):
                (a,za),(a2,_),(b,zb),(b2,_)=A[j],A[(j+1)%count],B[j],B[(j+1)%count];z=min(za,zb)+2;l=lambda j,r:r*2*math.pi*j/count;m=(a+b)/2
                M.quad(PLAIN,at(j,b-3,z),at(j,a+3,z),at(j+1,a2+3,z),at(j+1,b2-3,z),towards=at(j,b,z+1e4),uv=[(l(j,m),b),(l(j,m),a),(l(j+1,m),a2),(l(j+1,m),b2)])
                if za-zb>60:M.quad(BLOCK,at(j,a,z-4),at(j+1,a2,z-4),at(j+1,a2,za+6),at(j,a,za+6),towards=at(j,b,z),uv=[(l(j,a),-z),(l(j+1,a),-z),(l(j+1,a),-za),(l(j,a),-za)])
            out.append(('%s%02d'%(name,k//piece+1),M))
        print('walkway',name,'width',round(min(a[0]-b[0] for a,b in zip(A,B))),'to',round(max(a[0]-b[0] for a,b in zip(A,B))),'behind towers',ga,gb,'height',sorted({round(a[1]) for a in A}|{round(b[1]) for b in B}))
    return out
def pieces(refs,tris):
    "[(name, model)] of everything, and the passages: where they are"
    pairs,shut=openings(refs);out=[('GateBack',back(shut))];gates=[]
    for k,(a,b) in enumerate(pairs,1):
        M,steep=passage(a,b);out.append(('Gate%02d'%k,M));gates.append((*a['at'],*b['at'],a['floor'],b['floor']));print('passage',k,a['m'].split('\\')[-1],b['m'].split('\\')[-1],'long',round(math.dist(a['at'],b['at'])),'higher',round(a['floor']-b['floor']),'stairs' if steep else '',steep or '')
    return out+walkways(refs,tris),gates
