"""CyrodiilWorld.esm: a rebuilt copy of the user's Oblivion.esm without quests, dialogue and actors, with its trees swapped for Tamriel Data plants
and more plants, grass and city surroundings added. Usually run by build.py."""
import struct,random,re,math,collections,sys
import tes4,tes3,config,numbering,reach,release
from tes4 import z
EXTRA=int(sys.argv[1]) if len(sys.argv)>1 else 5000
WIDE=int(sys.argv[2]) if len(sys.argv)>2 else 48000 # second pass: jungle in the rest of Blackwood and the Nibenay
JUNGLE=('black','niben')
GRASS=int(sys.argv[3]) if len(sys.argv)>3 else 400 # grass pieces per fully grassy cell in the jungle regions; drier regions get half
WARM=45000 # third planting pass: heartlands, West Weald, Gold Coast, southern Colovia
OUT=sys.argv[4] if len(sys.argv)>4 else config.BUILD+'/CyrodiilWorld.esm'
BOX=(57000,131000,-180000,-98000); TAM=0x3c; LEY=0x1c31b
config.ready();rnd=random.Random(4);rnd2=random.Random(5) # rnd2 is for later additions, so the Leyawiin planting never changes
import json,os;LIFT=json.load(open(config.DATA+'/treelift.json')) # ground-to-origin height per model, see treebase.py
from palette import *
SIZE=json.load(open(config.DATA+'/treesize.json'))
if _new:=[m for m in trees() if m not in LIFT or m not in SIZE]:raise SystemExit('not measured yet, run treebase.py: '+', '.join(_new))
def tropic(k,gy): # share of trees that become tropical: 1 in the south and centre, fading out toward the Jeralls
    if k in('niben','black','gold','weald'):return 1.
    if k=='heart':return 1. if gy<=26 else .5
    if k in('colov','valus'):return 1. if gy<14 else .75 if gy<26 else .3 if gy<32 else 0.
    return 0.
rnd4=random.Random(7)
FINE=lambda v:round(v*16384)/16384 # positions: Windows and processors may differ in the last digit of a logarithm or cosine, and that must not decide anything
def gauss(R,s):return FINE(R.gauss(0,s))
def draw(R,o):return R.choice(R.choices([a for _,a in o],[w for w,_ in o])[0])
def retro(k,sh,w,gy,m):
    if k in('black','gold') or rnd4.random()>=tropic(k,gy):return m
    if k=='niben' and (sh or m not in hl):return m
    if sh:return draw(rnd4,TROPS)
    if w!=TAM and rnd4.random()<.8:return rnd4.choice(palm)
    return draw(rnd4,T[k])
def pick(k,shrub):
    o=P[k][shrub];return rnd.choice(rnd.choices([x for _,x in o],[w for w,_ in o])[0])
R=tes4.load();B={r.id:r for r in R};assert not any(numbering.STATIC<=i<numbering.END for i in B),'id range in use'
tree={r.id:z(r.d()[b'EDID']) for r in R if r.type=='TREE'}
reg={r.id:z(r.d().get(b'RDMP',b'\0')) for r in R if r.type=='REGN'}
cells={r.id:r for r in R if r.type=='CELL'}
grid={};creg={}
for i,r in cells.items():
    if r.world!=TAM:continue
    d=r.d()
    if b'XCLC' not in d:continue
    g=struct.unpack_from('<ii',d[b'XCLC']);grid[g]=i;x=d.get(b'XCLR',b'')
    for q in struct.unpack('<%dI'%(len(x)//4),x):
        if reg.get(q) in RG:creg[g]=RG[reg[q]]
todo=collections.deque(creg)   # flood named regions outward into unnamed cells
while todo:
    a,b=todo.popleft()
    for n in((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
        if n in grid and n not in creg:creg[n]=creg[a,b];todo.append(n)
import hidden;HID=hidden.hidden(R)
obl={r.id for r in R if r.type in('STAT','ACTI','FLOR','GRAS','DOOR','LIGH','CONT') and z(r.d().get(b'MODL',b'\0')).lower().startswith('oblivion')}
TAMKIDS={r.id for r in R if r.type=='WRLD' and r.d().get(b'WNAM')==struct.pack('<I',TAM)}|{TAM}
GONE=HID|{r.id for r in R if r.type=='REFR' and r.world in TAMKIDS and struct.unpack('<I',r.d()[b'NAME'])[0] in obl}
import collide,pave
trefs=[]
for r in R:
    if r.type=='REFR' and r.world in TAMKIDS and r.id not in GONE:
        d=r.d();t=B.get(struct.unpack('<I',d[b'NAME'])[0])
        if t and t.type in('STAT','DOOR','ACTI'):
            q=z(t.d().get(b'MODL',b'\0')).lower()
            if re.match(r'architecture|dungeons',q):trefs.append((r.world,q,struct.unpack('<6f',d[b'DATA']),struct.unpack('<f',d[b'XSCL'])[0] if b'XSCL' in d else 1.))
BLD=collide.Buildings(trefs);PAVE=pave.Paving(trefs);PTS={};fixed=collections.Counter();rnd5=random.Random(8)
WN={r.id:z(r.d()[b'EDID']) for r in R if r.type=='WRLD'}
def clip(w,m,x,y,g,s,a,E):
    "(trunk points inside walls, share of leaves inside walls); the lowest 100 units are ignored, trees may stand in planters and paving. That is meant for Oblivion's own; ours must also pass paved()"
    p=PTS[m];M=collide.rot(0,0,a);z0=g+LIFT[m]*s
    f=lambda v:(M[0][0]*v[0]*s+M[0][1]*v[1]*s+x,M[1][0]*v[0]*s+M[1][1]*v[1]*s+y,v[2]*s+z0)
    lo=min(v[2] for v in p[0])
    if any(BLD.hit(E,f(v)) for v in p[0] if (v[2]-lo)*s>100):return 1,1.
    return 0,sum(BLD.hit(E,f(v)) for v in p[1])/len(p[1])
def foothill(i,shrub,gy,h,m):
    "The Heartlands reach up to Bruma: from 15,000 units height the mix turns into that of the Jeralls, and most red maples go. Returns (plant, region)."
    q=random.Random(i*7+1);up=(h-15000)/5000
    if q.random()<up:return draw(q,P['jerall'][shrub]),'jerall'
    if m in hl and q.random()<.85:return draw(q,[(3,broad),(2,vm),(2,kp),(1,palm)]),'heart'
    return m,'heart'
def settle(w,m,x,y,g,s,a,k,rnd5=rnd5):
    "Keep the tree if it is clear of buildings; else turn it, then try a compact palm, then give up (None)."
    if m not in PTS:PTS[m]=collide.treepoints(model[m].replace('\\','/'))
    if not PTS[m]:return m,s,a
    E=BLD.near(w,x,y,max(PTS[m][2]*s,1300),g-300,g+4000)
    if not E:return m,s,a
    t,l=clip(w,m,x,y,g,s,a,E)
    if not t and l<=.04:return m,s,a
    if WN[w]=='BrumaWorld': # the user likes Bruma as it is: same plant, same place, only turned
        t,l,b=min(clip(w,m,x,y,g,s,a+i*.2618,E)+(a+i*.2618,) for i in range(24));fixed['turned in Bruma']+=1;return m,s,b
    best=None;small=PTS[m][3]<350
    alt=[(m,s,a+i*.5236) for i in range(1,12)]
    if small:alt+=[(m,s*q,a+i*.5236) for q in(.8,.65) for i in range(12)]
    else:
        l2=SMALL[k] if tropic(k,y//4096)<.5 else palmup
        alt+=[(n,q,a+i*.7854) for q in(.95,.75,.6,.5) for n in rnd5.sample(l2,min(4,len(l2))) for i in range(8)]
    for n,q,b in alt:
        if n not in PTS:PTS[n]=collide.treepoints(model[n].replace('\\','/'))
        if not PTS[n]:continue
        t,l=clip(w,n,x,y,g,q,b,E)
        if not t and (best is None or l<best[0]):best=(l,n,q,b)
        if best and best[0]<=.04:break
    if best and best[0]<=.06:fixed['turned' if best[1]==m else 'replaced']+=1;return best[1:]
    fixed['removed']+=1;return None
def paved(w,x,y,g):
    "A plant of ours would grow through paving, a platform or steps here. It is left out like those on roads, so that nothing else moves."
    if PAVE.over(w,x,y,g,40) is None:return False
    OFFROAD.add((x,y));cleared['added plants under paving']+=1;return True
landrec={}
own=collections.defaultdict(list) # trees standing inside city worlds
placed=[] # every Tamriel tree, for the views out of the cities; the last entry is its number, or its key in numbering.plants
# grass. PC's own grasses are all straw-coloured (hue 30-63); the green ones are the T_Sky meadow grasses (hue 74-84), so those are the base
LUSH=[(6,LIST['grass3']),(2,LIST['grass1']),(2,LIST['grass2']),(1.6,LIST['grassfern']),(.6,LIST['grass_kp'])]
MIX={k:LUSH for k in('black','niben','heart','valus')}
MIX['gold']=LUSH[:3]+[(5,LIST['grass_gc'])];MIX['weald']=LUSH+[(3,LIST['grass_gh'])];MIX['colov']=LUSH[:3]+[(4,LIST['grass_ch'])]
eleph=LIST['elephantgrass'];reed=LIST['reed']
STATS=numbering.statics;STATS.add('PCT_'+m for m in {*trees(),*eleph,*reed,*(m for M_ in MIX.values() for _,l in M_ for m in l)})
def stat(k):return STATS['PCT_'+k]
pending=[] # added plants wait here until all of a kind are known, because their numbers must not depend on the order
def add(w,c,key,m,x,y,q,rx,ry,rz,sc):pending.append((w,c,key,m,x,y,q,rx,ry,rz,sc))
def spotkey(w,x,y):return '%d %d %d'%(numbering.worlds[WN[w]],round(x),round(y))
def number():
    keys=[a[2] for a in pending];assert len(set(keys))==len(keys),'two plants with the same key'
    numbering.plants.add(keys)
    for w,c,k,*a in pending:over[w,c,9].append(refr(numbering.plants[k],*a))
    pending.clear()
def sr(t,b):return t+struct.pack('<H',len(b))+b
def rec(t,i,b,f=0):return t+struct.pack('<IIII',len(b),f,i,0)+b
def grp(lab,gt,b):return b'GRUP'+struct.pack('<I',len(b)+20)+lab+struct.pack('<iI',gt,0)+b
def refr(i,m,x,y,q,rx,ry,rz,sc):return rec(b'REFR',i,sr(b'NAME',struct.pack('<I',stat(m)))+sr(b'DATA',struct.pack('<6f',x,y,q,rx,ry,rz))+sr(b'XSCL',struct.pack('<f',sc)))
over=collections.defaultdict(list);cnt=collections.Counter();occ=collections.defaultdict(list);H={};WARMK=('black','niben','heart','weald','gold','colov','valus');occ2=collections.defaultdict(list);H2={}
def blocked(x,y,r):
    a,b=int(x//512),int(y//512)
    return any((px-x)**2+(py-y)**2<(r+pr)**2 for i in range(a-2,a+3) for j in range(b-2,b+3) for px,py,pr in occ[i,j])
anchors=[];anchors2=[];anchors3=[]
LIMIT=1300;swapped_small=0
small=lambda l:[m for m in l if SIZE[m]<=LIMIT]
SMALL={'gold':small(palm+olive),'niben':small(palm),'black':small(palm),'weald':small(olive+palm),'heart':small(olive+hl+pop+kp),'colov':small(kp+ch+olive),'valus':small(pine+kp),'jerall':small(pine),'snow':small(snow)}
print('small trees',{k:len(v) for k,v in SMALL.items()});assert all(SMALL.values())
bld=collections.defaultdict(list);fort=collections.defaultdict(list)
for r in R:
    if r.type=='REFR' and r.world in TAMKIDS and r.id not in GONE:
        d=r.d();t=B.get(struct.unpack('<I',d[b'NAME'])[0])
        if t and t.type=='STAT' and (mm:=re.match(r'architecture|dungeons\\(chargen|fortruins)',z(t.d().get(b'MODL',b'\0')).lower())):
            x,y=struct.unpack_from('<2f',d[b'DATA']);(bld if mm.group()=='architecture' else fort)[r.world,int(x//700),int(y//700)].append((x,y))
def near_building(w,x,y,bld=bld):
    a,b=int(x//700),int(y//700)
    return any((px-x)**2+(py-y)**2<700**2 for i in(a-1,a,a+1) for j in(b-1,b,b+1) for px,py in bld.get((w,i,j),()))
for r in R:
    if r.type=='ROAD' and r.world==TAM:
        for a,b in tes4.subs(r.data()):
            if a==b'PGRP':
                for o in range(0,len(b)-15,16):
                    x,y=struct.unpack_from('<2f',b,o);occ[int(x//512),int(y//512)].append((x,y,260))
    if r.type=='LAND' and r.world==TAM:
        r2=cells[r.cell].d();g=struct.unpack_from('<ii',r2[b'XCLC'])
        landrec[g]=r
        inbox=BOX[0]<=g[0]*4096<BOX[1] and BOX[2]<=g[1]*4096<BOX[3]
        if inbox or creg.get(g) in WARMK:
            v=r.d()[b'VHGT'];base=struct.unpack_from('<f',v)[0];dl=struct.unpack_from('<1089b',v,4);h=[]
            for row in range(33):
                base+=dl[row*33];c=base;h.append([c*8])
                for q in range(1,33):c+=dl[row*33+q];h[-1].append(c*8)
            (H if inbox else H2)[g]=h
ROADTEX={r.id for r in R if r.type=='LTEX' and re.search('road|path|cobble',z(r.d()[b'EDID']).lower())}
import functools
@functools.lru_cache(4000)
def layers(g):  # quadrant -> (base texture, [(texture,{point:opacity})])
    q={i:[0,[]] for i in range(4)}
    for a,b in tes4.subs(landrec[g].data()):
        if a==b'BTXT':q[b[4]][0]=struct.unpack_from('<I',b)[0]
        elif a==b'ATXT':cur=(struct.unpack_from('<I',b)[0],{});q[b[4]][1].append(cur)
        elif a==b'VTXT':
            for o in range(0,len(b),8):p,_,v=struct.unpack_from('<HHf',b,o);cur[1][p]=v
    return q
def roadness(x,y): # 0 to 1: how much of the ground here is painted as road
    g=(int(x//4096),int(y//4096))
    if g not in landrec:return 0.
    c=min(31.99,(x-g[0]*4096)/128);w=min(31.99,(y-g[1]*4096)/128);qx,qy=int(c//16),int(w//16)
    base,al=layers(g)[qx+2*qy];p=round(w-16*qy)*17+round(c-16*qx);v=1. if base in ROADTEX else 0.
    for t,o in al:a=o.get(p,0);v=v*(1-a)+(a if t in ROADTEX else 0)
    return v
def onroad(x,y):return any(roadness(x+a,y+b)>.35 for a,b in((0,0),(90,0),(-90,0),(0,90),(0,-90)))
OFFROAD=set();cleared=collections.Counter() # plants left off the road; they stay in 'placed' and 'occ' so that nothing else moves
def ht(x,y):
    g=(int(x//4096),int(y//4096));h=H.get(g)
    if not h:return None
    fx=(x-g[0]*4096)/128;fy=(y-g[1]*4096)/128;a=int(fx);b=int(fy);u=fx-a;w=fy-b
    return (h[b][a]*(1-u)+h[b][a+1]*u)*(1-w)+(h[b+1][a]*(1-u)+h[b+1][a+1]*u)*w
for r in R:
    if r.type!='REFR' or r.world not in TAMKIDS or r.id in GONE:continue
    d=r.d();n=struct.unpack('<I',d[b'NAME'])[0];x,y,zz,rx,ry,rz=struct.unpack('<6f',d[b'DATA'])
    if n not in tree:
        t=B.get(n)
        if t and t.type in('STAT','DOOR','ACTI','FURN','CONT') and r.world==TAM:
            m=z(t.d().get(b'MODL',b'\0')).lower();(occ if BOX[0]<x<BOX[1] and BOX[2]<y<BOX[3] else occ2)[int(x//512),int(y//512)].append((x,y,450 if 'arch' in m or 'dungeon' in m or 'castle' in m else 90))
        continue
    nm=tree[n];shrub=nm.startswith('Shrub');k=creg.get((int(x//4096),int(y//4096)),'heart')
    if 'Snow' in nm and 'SnowGum' not in nm:k='snow'
    crowded=not shrub and near_building(r.world,x,y)
    m=rnd.choice(palm) if r.world!=TAM and k in('black','gold','niben') and not shrub else pick(k,shrub)
    if crowded and SIZE[m]>LIMIT:m=rnd.choice(SMALL[k]);swapped_small+=1
    elif not shrub and SIZE[m]>LIMIT and near_building(r.world,x,y,fort):m=rnd2.choice(SMALL[k]);swapped_small+=1
    m2=retro(k,shrub,r.world,int(y//4096),m)
    if m2!=m:
        m=m2
        if crowded and SIZE[m]>LIMIT:m=rnd4.choice(palmup)
    k5=rnd5;was=m,k
    if k=='heart' and r.world==TAM and y//4096>26:
        m2,k2=foothill(r.id,shrub,y//4096,zz,m)
        if m2!=m:
            m,k,k5=m2,k2,random.Random(r.id)
            if SIZE[m]>LIMIT and (crowded or near_building(r.world,x,y,fort)):m=k5.choice(SMALL[k])
            cleared['foothill plants changed']+=1
    cnt[k]+=1;s=rnd.uniform(.85,1.2);yaw=rnd.uniform(0,6.283)
    if k5 is not rnd5:settle(r.world,was[0],x,y,zz,s,yaw,was[1]) # draws the same random numbers as before, so that no other plant changes
    fit=settle(r.world,m,x,y,zz,s,yaw,k,k5)
    if not fit:GONE.add(r.id);continue
    if r.world==TAM and roadness(x,y)>.5:GONE.add(r.id);OFFROAD.add((x,y));cleared["Oblivion's own trees on roads"]+=1
    m,s,yaw=fit
    if r.world==TAM and not shrub:placed.append((x,y,zz,m,s,yaw,r.id))
    if r.world!=TAM:own[r.world].append((x,y,k))
    b=b''
    for a,c in tes4.subs(r.data()):
        if a==b'NAME':c=struct.pack('<I',stat(m))
        elif a==b'DATA':c=struct.pack('<6f',x,y,zz+LIFT[m]*s,0,0,yaw)
        elif a==b'XSCL':continue
        b+=sr(a,c)
    b+=sr(b'XSCL',struct.pack('<f',s))
    if r.id not in GONE:over[r.world,r.cell,r.grp].append(rec(b'REFR',r.id,b,r.flags&~0x40000))
    if r.world==TAM and BOX[0]<x<BOX[1] and BOX[2]<y<BOX[3]:
        occ[int(x//512),int(y//512)].append((x,y,60));anchors.append((x,y))
    elif r.world==TAM:
        occ2[int(x//512),int(y//512)].append((x,y,60))
        if k in JUNGLE:anchors2.append((x,y))
        elif tropic(k,int(y//4096))>=.75:anchors3.append((x,y))
made=0;tries=0
while made<EXTRA and tries<EXTRA*40:
    tries+=1;ax,ay=rnd.choice(anchors);q=gauss(rnd,900),gauss(rnd,900);x,y=ax+q[0],ay+q[1]
    if not(BOX[0]<x<BOX[1] and BOX[2]<y<BOX[3]):continue
    h=ht(x,y)
    if h is None or h<25:continue
    hs=[ht(x+a,y+b) for a,b in((90,0),(-90,0),(0,90),(0,-90))]
    if None in hs or max(hs)-min(hs)>130 or blocked(x,y,70):continue
    g=(int(x//4096),int(y//4096));sh=rnd.random()<.35;m=rnd.choice(fern if sh else palm) if rnd.random()<.85 else pick('black',sh)
    q=rnd.uniform(.75,1.35);yaw=rnd.uniform(0,6.283);made+=1;g0=min(hs+[h])
    fit=settle(TAM,m,x,y,g0,q,yaw,'black');occ[int(x//512),int(y//512)].append((x,y,60))
    if not fit:continue
    m,q,yaw=fit;key=spotkey(TAM,x,y);placed.append((x,y,g0,m,q,yaw,key))
    if onroad(x,y):OFFROAD.add((x,y));cleared['added plants on roads']+=1;continue
    if paved(TAM,x,y,g0):continue
    add(TAM,grid[g],key,m,x,y,g0+LIFT[m]*q,0,0,yaw,q)
# --- second pass. Also keeps clear of actor spawns and the spots where doors put the player down
for g,l in occ2.items():occ[g].extend(l)
H.update(H2)
for r in R:
    if r.type in('ACHR','ACRE') and r.world==TAM:pos=r.d()[b'DATA']
    elif r.type=='REFR' and (q:=r.d().get(b'XTEL')) and (t:=B.get(struct.unpack_from('<I',q)[0])) and t.world==TAM:pos=q[4:]
    else:continue
    x,y=struct.unpack_from('<2f',pos);occ[int(x//512),int(y//512)].append((x,y,150))
percell=collections.Counter();CAP=40 # a cell's first visit has to build its navigation mesh: crowding makes that slow
def plant(rn,src,count,where):
    wide=collections.Counter();tries=0
    while sum(wide.values())<count and tries<count*40:
        tries+=1;ax,ay=rn.choice(src);x,y=ax+gauss(rn,900),ay+gauss(rn,900);g=(int(x//4096),int(y//4096));k=creg.get(g)
        if not where(k,g) or percell[g]>=CAP or(BOX[0]<x<BOX[1] and BOX[2]<y<BOX[3]):continue
        h=ht(x,y)
        if h is None or h<25:continue
        hs=[ht(x+a,y+b) for a,b in((90,0),(-90,0),(0,90),(0,-90))]
        if None in hs or max(hs)-min(hs)>130 or blocked(x,y,70):continue
        sh=rn.random()<.35;m=rn.choice(fern if sh else palm)
        if rn.random()>(.85 if k=='black' else .7):m=draw(rn,TROPS if sh else P['black'][0] if k=='black' else T[k])
        if SIZE[m]>LIMIT and (near_building(TAM,x,y) or near_building(TAM,x,y,fort)):m=rn.choice(palmup)
        q=rn.uniform(.75,1.35);yaw=rn.uniform(0,6.283);g0=min(hs+[h]);fit=settle(TAM,m,x,y,g0,q,yaw,k)
        occ[int(x//512),int(y//512)].append((x,y,60));wide[k]+=1;percell[g]+=1
        if not fit:continue
        m,q,yaw=fit;key=spotkey(TAM,x,y)
        if not sh:placed.append((x,y,g0,m,q,yaw,key))
        if onroad(x,y):OFFROAD.add((x,y));cleared['added plants on roads']+=1;continue
        if paved(TAM,x,y,g0):continue
        add(TAM,grid[g],key,m,x,y,g0+LIFT[m]*q,0,0,yaw,q)
    return wide
wide=plant(rnd2,anchors2,WIDE,lambda k,g:k in JUNGLE);print('jungle',dict(wide))
print('warm regions',dict(plant(random.Random(9),anchors3,WARM,lambda k,g:k and k not in JUNGLE and tropic(k,g[1])>=.75)))
# --- fourth pass: the hills around the Imperial City. Broad trees, because small ones are culled at a distance. Own random numbers,
# and kept out of 'occ', so that grass and city greenery stay where they are. The city's own island is green enough already.
HILL=24;HC=(7,17);HR=15;ISLE=5;rnd8=random.Random(12);near8=collections.defaultdict(list);tc=collections.Counter((int(x//4096),int(y//4096)) for x,y,*_ in placed)
hills=0;HMIX=[(5,broad),(4,palm),(2,bw),(1,kp)]
def spot8(x,y,r):
    a,b=int(x//512),int(y//512)
    return all((px-x)**2+(py-y)**2>=r*r for i in(a-1,a,a+1) for j in(b-1,b,b+1) for px,py in near8[i,j])
for g in sorted(g for g in creg if creg[g]=='heart' and g in landrec and ISLE*ISLE<=(g[0]-HC[0])**2+(g[1]-HC[1])**2<=HR*HR):
    X,Y=g[0]*4096,g[1]*4096;dry=sum(h_>25 for l in H.get(g,()) for h_ in l)/1089;want=round(HILL*dry)-tc[g];tries=0
    while want>0 and tries<want*25:
        tries+=1;cx,cy=X+rnd8.uniform(0,4096),Y+rnd8.uniform(0,4096)
        for _ in range(3): # small groves
            x,y=cx+gauss(rnd8,330),cy+gauss(rnd8,330);u=rnd8.random()
            if want<=0 or not(X<=x<X+4096 and Y<=y<Y+4096):continue
            hs=[ht(x+a,y+b) for a,b in((0,0),(90,0),(-90,0),(0,90),(0,-90))]
            if None in hs or hs[0]<25 or max(hs)-min(hs)>200 or u<(hs[0]-15000)/5000 or blocked(x,y,90) or not spot8(x,y,230) or onroad(x,y):continue
            m=draw(rnd8,HMIX)
            if SIZE[m]>LIMIT and (near_building(TAM,x,y) or near_building(TAM,x,y,fort)):m=rnd8.choice(palmup)
            fit=settle(TAM,m,x,y,min(hs),rnd8.uniform(.85,1.3),rnd8.uniform(0,6.283),'heart',rnd8)
            if not fit:continue
            m,q,yaw=fit;key=spotkey(TAM,x,y);want-=1;hills+=1;placed.append((x,y,min(hs),m,q,yaw,key));near8[int(x//512),int(y//512)].append((x,y))
            if paved(TAM,x,y,min(hs)):continue
            add(TAM,grid[g],key,m,x,y,min(hs)+LIFT[m]*q,0,0,yaw,q)
number();print('hills around the Imperial City',hills,'cleared',dict(cleared))
assert not BLD.skipped,('building models that cannot be read: trees would run through them',BLD.skipped)
print('settled beside buildings',dict(fixed),'unreadable meshes',sum(BLD.skipped.values()))
# --- views out of the cities: a city world shows the province's terrain but none of its trees, so the real ones around it are copied in
CITY=[w for w,n in WN.items() if n in('BrumaWorld','BravilWorld','AnvilWorld','LeyawiinWorld','CheydinhalWorld','SkingradWorld','ChorrolWorld','AnvilCastleCourtyardWorld',
 'KvatchPlaza','KvatchEast','KvatchEntrance') or n.startswith('IC') and not n.endswith('MQ16') and w in TAMKIDS]
VIEW=9 # cells
cgrid=collections.defaultdict(dict)
for i,q in cells.items():
    if q.world in CITY and b'XCLC' in q.d():cgrid[q.world][struct.unpack_from('<ii',q.d()[b'XCLC'])]=i
def core(ws): # building positions of the city proper: largest connected group of cells, so stray far-off pieces do not count
    c=collections.defaultdict(list)
    for w,q,p,_ in trefs:
        if w in ws:c[int(p[0]//4096),int(p[1]//4096)].append(p[:2])
    left={g for g in c if len(c[g])>2};best=[]
    while left:
        st=[left.pop()];comp=[]
        while st:
            g=st.pop();comp.append(g)
            for a in(-1,0,1):
                for b_ in(-1,0,1):
                    n=(g[0]+a,g[1]+b_)
                    if n in left:left.remove(n);st.append(n)
        P_=[p for g in comp for p in c[g]]
        if len(P_)>len(best):best=P_
    return best
def hull(P_):
    P_=sorted(set(P_));h=[]
    for seq in(P_,P_[::-1]):
        t=[]
        for p in seq:
            while len(t)>1 and (t[-1][0]-t[-2][0])*(p[1]-t[-2][1])-(t[-1][1]-t[-2][1])*(p[0]-t[-2][0])<=0:t.pop()
            t.append(p)
        h+=t[:-1]
    return h
def inside(h,x,y,margin): # counter-clockwise hull, grown by margin
    for a,b_ in zip(h,h[1:]+h[:1]):
        dx,dy=b_[0]-a[0],b_[1]-a[1];l=math.hypot(dx,dy) or 1
        if ((dx*(y-a[1])-dy*(x-a[0]))/l)<-margin:return False
    return True
newcells=collections.defaultdict(list);ncopy=collections.Counter()
ICW=[w for w in CITY if WN[w].startswith('IC')];ICH=hull(core(ICW));HULL={}
nextgrass=numbering.GRASS
def newgrass(w,c,*a):
    global nextgrass
    over[w,c,9].append(refr(nextgrass,*a));nextgrass+=1;assert nextgrass<numbering.END
def citycell(w,g):
    if g not in cgrid[w]:cgrid[w][g]=i=numbering.cell(WN[w],*g);newcells[w].append((i,g))
    return cgrid[w][g]
for w in CITY if VIEW else ():
    C_=core([w]);HULL[w]=hull(C_);h=ICH if w in ICW else HULL[w]
    x0,x1,y0,y1=(min(p[0] for p in C_),max(p[0] for p in C_),min(p[1] for p in C_),max(p[1] for p in C_));V_=VIEW*4096
    for x,y,g0,m,q,yaw,src_ in placed:
        d_=max(x0-x,x-x1,y0-y,y-y1)
        if d_>V_ or inside(h,x,y,300) or d_>5*4096 and random.Random(f'{WN[w]} {x:.0f} {y:.0f}').random()<.4 or (x,y) in OFFROAD:continue
        if any((x-a)**2+(y-b_)**2<40000 for a,b_,_ in own[w]):continue
        if m not in PTS:PTS[m]=collide.treepoints(model[m].replace('\\','/'))
        E=PTS[m] and BLD.near(w,x,y,PTS[m][2]*q)
        if E:
            t,l=clip(w,m,x,y,g0,q,yaw,E)
            if t or l>.05 or PAVE.over(w,x,y,g0,40) is not None:continue
        add(w,citycell(w,(int(x//4096),int(y//4096))),'%d @%06x'%(numbering.worlds[WN[w]],src_ if isinstance(src_,int) else numbering.plants[src_]),m,x,y,g0+LIFT[m]*q,0,0,yaw,q);ncopy[WN[w]]+=1
pave.save();number();print('trees seen from cities',dict(ncopy),'new cells',sum(map(len,newcells.values())))
# --- third pass, grass as ordinary objects (OpenMW only draws groundcover in Morrowind's worldspace). Follows Oblivion's own grass rules:
# a spot gets grass if its strongest ground texture (LTEX) lists grasses (GNAM), plus Blackwood's bare moss. Pieces are tilted to the slope
# and sunk about as deep as SHOTN's and PC's own grass plugins do it (ferns about 30 units, grass 7-14).
if GRASS:
    from nifbounds import nif
    rnd3=random.Random(6);Z0={}
    grassy={r.id for r in R if r.type=='LTEX' and b'GNAM' in r.d()};names={r.id:z(r.d()[b'EDID']) for r in R if r.type=='LTEX'}
    moss={i for i,n in names.items() if n in('TerrainBWMossDirt','TerrainBWSandMoss','TerrainBWSandMossRocks')}
    for m in {m for M_ in MIX.values() for _,l in M_ for m in l}|set(eleph+reed):Z0[m]=-nif(model[m].replace('\\','/'))[0]
    def ground(x,y):
        g=(int(x//4096),int(y//4096))
        if g not in landrec:return None
        c=min(31.99,(x-g[0]*4096)/128);w=min(31.99,(y-g[1]*4096)/128);qx,qy=int(c//16),int(w//16)
        base,al=layers(g)[qx+2*qy];p=round(w-16*qy)*17+round(c-16*qx);best=(base,1.0)
        for t,o in al:
            v=o.get(p,0)
            best=(best[0],best[1]*(1-v)) if v<best[1]*(1-v) else (t,v)
        return best[0]
    def put(w_,c_,m,x,y,h,q,sink,tilt=True):
        a=(ht(x-60,y),ht(x+60,y),ht(x,y-60),ht(x,y+60))
        if None in a:return False
        nx,ny=-(a[1]-a[0])/120,-(a[3]-a[2])/120;n=math.sqrt(nx*nx+ny*ny+1)
        if n>1.35:return False # steeper than about 42 degrees
        rx,ry=(round(math.atan2(ny,1),5),round(-math.asin(nx/n),5)) if tilt else (0,0);yaw=rnd3.uniform(0,6.283)
        if m not in PTS:PTS[m]=collide.treepoints(model[m].replace('\\','/'))
        E=PTS[m] and BLD.near(w_,x,y,PTS[m][2]*q+40,h-50,h+600)
        if E:
            M=collide.rot(0,0,yaw);z0=h+Z0[m]*q-sink
            if sum(BLD.hit(E,(M[0][0]*v[0]*q+M[0][1]*v[1]*q+x,M[1][0]*v[0]*q+M[1][1]*v[1]*q+y,v[2]*q+z0)) for v in PTS[m][0]+PTS[m][1] if v[2]*q+z0>h+15)>.03*len(PTS[m][0]+PTS[m][1]):return False
        newgrass(w_,c_,m,x,y,h+Z0[m]*q-sink,rx,ry,yaw,q);return True
    sinkof=lambda m:30 if 'fern' in m else 12
    gc=collections.Counter();why=collections.Counter()
    realm=set() # cells of the playable province: Oblivion's named regions, without the flooded-in border land
    for i,q in cells.items():
        if q.world==TAM and b'XCLC' in q.d():
            x=q.d().get(b'XCLR',b'')
            if any(reg.get(a) in RG for a in struct.unpack('<%dI'%(len(x)//4),x)):realm.add(struct.unpack_from('<ii',q.d()[b'XCLC']))
    for g in sorted(realm):
        k=creg.get(g)
        if g not in landrec or g not in grid or k not in MIX or tropic(k,g[1])<.7:continue
        X,Y=g[0]*4096,g[1]*4096;dens=GRASS if k in('black','niben','heart') else GRASS//2
        if max(max(l) for l in H[g])<-70:continue
        for _ in range(max(1,dens//5)):
            cx,cy=X+rnd3.uniform(0,4096),Y+rnd3.uniform(0,4096)
            for piece in range(5):
                x,y=cx+gauss(rnd3,190),cy+gauss(rnd3,190)
                if not(X<=x<X+4096 and Y<=y<Y+4096):x,y=cx,cy
                h=ht(x,y)
                if h is None:continue
                E=BLD.near(TAM,x,y,60,h-50,h+250)
                if E and any(BLD.hit(E,(x+a,y+b_,max(h,0)+c)) for a,b_ in((0,0),(45,0),(-45,0),(0,45),(0,-45)) for c in(8,50,95,150)):why['building']+=1;continue
                if -70<h<12:
                    if rnd3.random()<.5 and put(TAM,grid[g],rnd3.choice(reed),x,y,h,rnd3.uniform(.7,1.1),6,False):gc['reed']+=1
                    continue
                if h<12:continue
                t=ground(x,y)
                if t not in grassy and not(t in moss and rnd3.random()<.6):why[names.get(t,t)]+=1;continue
                if blocked(x,y,15):why['obstacle']+=1;continue
                tall=piece==0 and dens==GRASS and rnd3.random()<1.5/(GRASS/5) and not blocked(x,y,150) # about 1.5 elephant grass thickets per grassy cell
                m=rnd3.choice(eleph) if tall else draw(rnd3,MIX[k])
                if put(TAM,grid[g],m,x,y,h,rnd3.uniform(.8,1.2),4 if tall else sinkof(m),not tall):gc['elephant' if tall else k]+=1
    print('grass',dict(gc),'total',sum(gc.values()),'rejected',why.most_common(14))
    # greenery inside the walls: around the city's own trees, on grassy ground, off the walkways and clear of every building piece
    path=collections.defaultdict(list)
    for r in R:
        if r.world in CITY:
            if r.type=='PGRD':
                b=r.d().get(b'PGRP',b'')
                for o in range(0,len(b)-15,16):x,y=struct.unpack_from('<2f',b,o);path[r.world,int(x//512),int(y//512)].append((x,y,120))
            elif r.type in('ACHR','ACRE') or r.type=='REFR' and r.id not in GONE and struct.unpack('<I',r.d()[b'NAME'])[0] not in tree:
                x,y=struct.unpack_from('<2f',r.d()[b'DATA']);path[r.world,int(x//512),int(y//512)].append((x,y,60 if r.type=='REFR' else 150))
    def clear(w,x,y,h,rad):
        a,b=int(x//512),int(y//512)
        if any((px-x)**2+(py-y)**2<(rad+pr)**2 for i in(a-1,a,a+1) for j in(b-1,b,b+1) for px,py,pr in path.get((w,i,j),())):return False
        E=BLD.near(w,x,y,150);return not any(BLD.hit(E,(x+dx,y+dy,h+dz)) for dx,dy in((0,0),(rad,0),(-rad,0),(0,rad),(0,-rad)) for dz in(5,50,95,140))
    # city lawns are painted with 'NoGrass' textures, so go by name here
    lawn={i for i,n in names.items() if re.search('grass|moss|clover|leaves|forest',n.lower()) and not re.search('road|rock|cobble|snow|path',n.lower())}
    cc=collections.Counter();cw=collections.Counter()
    for w in CITY:
        if WN[w]=='BrumaWorld':continue
        for ax,ay,k in own[w]:
            if tropic(k,int(ay//4096))<.7:continue
            for n in range(34):
                sd=330;x,y=ax+gauss(rnd3,sd),ay+gauss(rnd3,sd);h=ht(x,y);big=n<4
                if h is None or h<12:continue
                t=ground(x,y);no='texture '+names.get(t,str(t)) if t not in lawn else 'outside' if not inside(HULL[w],x,y,0) else 'path or building' if not clear(w,x,y,h,70 if big else 35) else None
                if no:cw[no]+=1;continue
                c=cgrid[w].get((int(x//4096),int(y//4096)))
                if not c:continue
                if big:
                    m=draw(rnd3,[(6,fern),(2,bush),(2,palmup)]);q=rnd3.uniform(.6,.95);fit=settle(w,m,x,y,h,q,rnd3.uniform(0,6.283),k)
                    if not fit:continue
                    m,q,yaw=fit;add(w,c,spotkey(w,x,y),m,x,y,h+LIFT[m]*q,0,0,yaw,q);path[w,int(x//512),int(y//512)].append((x,y,80));cc[WN[w],'plants']+=1
                else:
                    m=draw(rnd3,MIX[k])
                    if put(w,c,m,x,y,h,rnd3.uniform(.6,1),sinkof(m)):cc[WN[w],'grass']+=1
    number();print('inside cities',dict(cc),'rejected',cw.most_common(9))
# --- rebuild the master with swapped refs, extra refs and no quests/dialogue/actors
# --- the trees of places off the map: three worlds and a few rooms. Each place gets what grows in the part of Cyrodiil it belongs to (user, 25 December), on Oblivion's
# own spots. Every plant has its own random numbers, so that no other plant changes.
INTS,WORLDS=reach.reach(R,HID)[2:]
low=lambda l,n:[m for m in l if SIZE[m]<=n]
JERALL=([(4,pine),(1,LIST['jm'])],[(2,kps),(1,snows)]);SNOWY=([(1,snow)],[(1,snows)]) # beyond and beside Bruma: pines, no palms
OFFMAP={'PalePassWorld':([(5,snow),(1,pine)],SNOWY[1]),'MS37World':JERALL, # Frostfire Glade
 'MS14World':(T['niben'],TROPS)} # the Painted World hangs in Cheydinhal, and shows the forest around it
INDOORS=(([(1,['t_cyr_floragc_treepalm_04'])],[(3,low(fern,140)),(2,low(bush,130))]),([(1,['t_cyr_florakp_tree_03'])],[(1,low(bush,130))])) # Cheydinhal Castle; elsewhere: the tree in the cellar of the Blackwood Company, boxwood at Castle Skingrad
offmap=collections.Counter()
# Oblivion's spots suit its own tall trees: many lie far below the soil, some above it. Ours stand on the soil, or on the rock that carries them.
OFFW={i for i,n in WN.items() if n in OFFMAP};soil={};things=collections.defaultdict(list)
for r in R:
    if r.world not in OFFW:continue
    if r.type=='LAND' and b'VHGT' in r.d() and b'XCLC' in cells[r.cell].d():
        v=r.d()[b'VHGT'];b=struct.unpack_from('<f',v)[0];dl=struct.unpack_from('<1089b',v,4);h=[]
        for row in range(33):
            b+=dl[row*33];c=b;h.append([c*8])
            for q in range(1,33):c+=dl[row*33+q];h[-1].append(c*8)
        soil[r.world,struct.unpack_from('<ii',cells[r.cell].d()[b'XCLC'])]=h
    elif r.type=='REFR' and r.id not in GONE:
        d=r.d();t=B.get(struct.unpack('<I',d[b'NAME'])[0]);m=z(t.d().get(b'MODL',b'')).lower() if t and t.type=='STAT' else ''
        if re.match('rocks|architecture|dungeons|landscape',m):things[r.world].append((m,struct.unpack('<6f',d[b'DATA']),struct.unpack('<f',d[b'XSCL'])[0] if b'XSCL' in d else 1.))
def footing(w,x,y,foot,shrub):
    h=soil.get((w,(int(x//4096),int(y//4096))))
    if not h:return foot
    fx=x%4096/128;fy=y%4096/128;a,b=min(31,int(fx)),min(31,int(fy));u,v=fx-a,fy-b;g=(h[b][a]*(1-u)+h[b][a+1]*u)*(1-v)+(h[b+1][a]*(1-u)+h[b+1][a+1]*u)*v
    if (-32 if shrub else -64)<=foot-g<=5:return foot # as deep as in the province
    if foot>g:
        for m,p,k in things[w]:
            if math.dist(p[:2],(x,y))<3500*max(k,1) and (t:=pave.Paving.hit(pave.flats(m),collide.rot(*p[3:]),p[:3],k,x,y,foot-90)) is not None and t<=foot+70:offmap['on rocks']+=1;return min(foot,t-5)
    offmap['set on the soil']+=1;return FINE(g-(10 if shrub else 25))
for r in R:
    if r.type!='REFR' or r.world in TAMKIDS or r.id in GONE or not(r.world in WORLDS or r.world is None and r.cell in INTS):continue
    d=r.d();n=struct.unpack('<I',d[b'NAME'])[0]
    if n not in tree:continue
    nm=tree[n];where_=WN[r.world] if r.world else z(B[r.cell].d()[b'EDID']);q=random.Random(r.id*7+3);x,y,zz=struct.unpack('<3f',d[b'DATA'][:12]);s=struct.unpack('<f',d[b'XSCL'])[0] if b'XSCL' in d else 1.
    if r.world:mix=SNOWY if 'Snow' in nm and where_=='MS37World' else OFFMAP[where_];s=q.uniform(.85,1.2)
    else:mix=INDOORS['Cheydinhal' not in where_];s=min(s,1.)*(q.uniform(.8,1) if nm.startswith('Shrub') else .42 if 'Cheydinhal' in where_ else .7)
    if r.world:zz=footing(r.world,x,y,zz,nm.startswith('Shrub'))
    m=draw(q,mix[nm.startswith('Shrub')]);over[r.world,r.cell,r.grp].append(refr(r.id,m,x,y,zz+LIFT[m]*s,0,0,q.uniform(0,6.283),s));offmap[where_]+=1
pave.save();print('planted off the map',dict(offmap))
# Plants whose leaves run through walls all the same: turned, made smaller, replaced or left out as unclip.py found it best. Done last, so that no other plant changes.
UNCLIP={int(i,16):v for i,v in json.load(open(config.DATA+'/unclip.json')).items()};todo_=set(UNCLIP);stale=0;plantname={STATS[e]:e[4:] for e in STATS.l if e.startswith('PCT_')}
for g,l in over.items():
    for n,raw in enumerate(l):
        i=struct.unpack_from('<I',raw,12)[0]
        if i not in UNCLIP:continue
        x_,y_,*c=UNCLIP[i];d=dict(tes4.subs(raw[20:]));p=struct.unpack('<6f',d[b'DATA']);s_=struct.unpack('<f',d[b'XSCL'])[0];m0=plantname[struct.unpack('<I',d[b'NAME'])[0]];todo_.discard(i)
        if abs(p[0]-x_)>1 or abs(p[1]-y_)>1:stale+=1;continue
        if not c:l[n]=b'';GONE.add(i);continue
        m,yaw,q=c;new_={b'NAME':struct.pack('<I',stat(m)),b'DATA':struct.pack('<6f',p[0],p[1],p[2]-LIFT[m0]*s_+LIFT[m]*q,0,0,yaw),b'XSCL':struct.pack('<f',q)}
        l[n]=rec(b'REFR',i,b''.join(sr(a,new_.get(a,b_)) for a,b_ in tes4.subs(raw[20:])),struct.unpack_from('<I',raw,8)[0])
    l[:]=[r for r in l if r]
# With the tested files every entry fits. With others some plants stand elsewhere; the rest still helps, and build.py marks the result as unofficial.
if stale or todo_:print('NOTE: the planting has changed,',stale+len(todo_),'entries of data/unclip.json do not fit. Developers: put {} into it, build, run unclip.py with -fix, build again')
print('plants kept out of walls',len(UNCLIP),'of them left out',sum(len(v)<3 for v in UNCLIP.values()))
# Every foot goes into the ground: on slopes one side of a wide trunk or a root hung in the air, a few models have their origin elsewhere than expected, and leaning palms ran through a rise of the
# ground. See ground.py: such a plant is lowered, turned, or replaced by a straight one. Its number, spot and size stay, and so does every plant that stands well. After unclip.json, whose cures count.
import ground
_land={}
def soilat(w):
    def h(x,y):
        g=(math.floor(x/4096),math.floor(y/4096));k=(w if w in OFFW else TAM,g)
        if k not in _land:
            l=soil.get((w,g)) if w in OFFW else None
            if w not in OFFW and g in landrec and b'VHGT' in landrec[g].d():
                v=landrec[g].d()[b'VHGT'];q=struct.unpack_from('<f',v)[0];dl=struct.unpack_from('<1089b',v,4);l=[]
                for row in range(33):
                    q+=dl[row*33];c=q;l.append([c*8])
                    for n in range(1,33):c+=dl[row*33+n];l[-1].append(c*8)
            _land[k]=l
        l=_land[k]
        if not l:return None
        fx,fy=(x-g[0]*4096)/128,(y-g[1]*4096)/128;i,j=min(31,int(fx)),min(31,int(fy));u,v=fx-i,fy-j
        return (l[j][i]*(1-u)+l[j][i+1]*u)*(1-v)+(l[j+1][i]*(1-u)+l[j+1][i+1]*u)*v
    return h
under=collections.defaultdict(list) # what may carry a tree that stands higher than the soil
for r in R:
    if r.type=='REFR' and r.world==TAM and r.id not in GONE:
        d=r.d();t=B.get(struct.unpack('<I',d[b'NAME'])[0]);m=z(t.d().get(b'MODL',b'')).lower() if t and t.type in('STAT','ACTI') else ''
        if re.match('rocks|architecture|dungeons|landscape',m):p=struct.unpack('<6f',d[b'DATA']);under[int(p[0]//4096),int(p[1]//4096)].append((m,p,struct.unpack('<f',d[b'XSCL'])[0] if b'XSCL' in d else 1.))
def carried(x,y,foot):
    "the highest rock or wall there that can carry a tree with its foot at this height, or None"
    best=None;a,c=int(x//4096),int(y//4096)
    for i in(a-1,a,a+1):
        for j in(c-1,c,c+1):
            for m,p,k in under.get((i,j),()):
                if math.dist(p[:2],(x,y))<3500*max(k,1) and (t:=pave.Paving.hit(pave.flats(m),collide.rot(*p[3:]),p[:3],k,x,y,foot-120)) is not None and t<=foot+70:best=max(t,best or t)
    return best
STRAIGHT=lambda m:['t_sky_flora_treepine3snow_01'] if 'snow' in m else ['t_sky_flora_treepine3_01'] if 'pine' in m else ['t_cyr_floragc_treepalm_02','t_cyr_floragc_treepalm_05']
sat=collections.Counter();bushy=re.compile('bush_|shrub|fern|bushpine|treebush')
for (w,c_,_g),l in over.items():
    if w not in TAMKIDS and w not in OFFW:continue
    ht_=soilat(w)
    for n,raw in enumerate(l):
        i=struct.unpack_from('<I',raw,12)[0];d=dict(tes4.subs(raw[20:]));m=plantname.get(struct.unpack('<I',d[b'NAME'])[0])
        if i>=numbering.GRASS or m not in LIFT:continue
        p=struct.unpack('<6f',d[b'DATA']);s_=struct.unpack('<f',d[b'XSCL'])[0];h=ht_(p[0],p[1])
        if h is None:continue
        q=p[2];v=q-LIFT[m]*s_-h
        if v>15:
            if w!=TAM or (top:=carried(p[0],p[1],q-LIFT[m]*s_)) is not None:
                sat['on rocks, walls or in planters']+=1
                if w!=TAM or bushy.search(m):continue
                f0=q-LIFT[m]*s_;F,_,tall=ground.foot(model[m]);off=ground.gap(lambda a,c:max(ht_(a,c) or -1e9,-1e9 if (t:=carried(a,c,f0)) is None else t),F,p[0],p[1],q,s_,p[5])
                if off<=0:continue
                sat['of these lowered']+=1;c=dict(d);c[b'DATA']=struct.pack('<6f',p[0],p[1],FINE(q-min(off+ground.DEEP,.14*tall*s_+20)),*p[3:]) # at most as deep as on slopes: it may stand at the very edge
                l[n]=rec(b'REFR',i,b''.join(sr(a,c.get(a,b_)) for a,b_ in tes4.subs(raw[20:])),struct.unpack_from('<I',raw,8)[0]);continue
            q=h+LIFT[m]*s_;sat['hung above the soil']+=1
        f=ground.sit(ht_,model,m,p[0],p[1],q,s_,p[5],LIFT,bool(bushy.search(m)),STRAIGHT(m))
        if f and i in UNCLIP and f[4].startswith(('turned','replaced')):l[n]=b'';GONE.add(i);sat['left out, between a wall and a slope']+=1;continue # either it runs through the wall or through the ground
        if f:sat[f[4]]+=1
        elif q==p[2]:continue
        m2,q2,s2,yaw=f[:4] if f else(m,q,s_,p[5]);new_={b'NAME':struct.pack('<I',stat(m2)),b'DATA':struct.pack('<6f',p[0],p[1],FINE(q2),0,0,yaw),b'XSCL':struct.pack('<f',s2)}
        l[n]=rec(b'REFR',i,b''.join(sr(a,new_.get(a,b_)) for a,b_ in tes4.subs(raw[20:])),struct.unpack_from('<I',raw,8)[0])
    l[:]=[r for r in l if r]
pave.save();print('feet put into the ground',dict(sat))
swap={};extra=collections.defaultdict(list)
for (w,c,g),l in over.items():
    for r in l:
        i=struct.unpack_from('<I',r,12)[0]
        if i in B:swap[i]=r
        else:extra[c].append(r)
# Pieces of the Shivering Isles gateway in Niben Bay: their models are in that add-on's own archive, so they would show up as error markers.
# Dropped only now, after all planting, so that nothing else moves.
import obnif
have=obnif.Bsa().ix;gate=set()
for r in R:
    if r.type=='REFR' and r.world in TAMKIDS and r.id not in GONE:
        t=B.get(struct.unpack('<I',r.d()[b'NAME'])[0])
        if t and t.type!='TREE' and b'MODL' in t.d() and 'meshes\\'+z(t.d()[b'MODL']).lower().replace('/','\\') not in have:gate.add(r.id)
# The white flames in old forts and ruins: the expansion moved their model into its own archive, so 33 of them showed as yellow error markers. Oblivion has the same one under its first name.
for r in R:
    if r.type=='STAT' and (q:=re.fullmatch(r'effects\\se(fx\w+\.nif)',z(r.d().get(b'MODL',b'')).lower())) and 'meshes\\'+(m:='dungeons\\misc\\fx\\'+q[1]) in have:
        swap[r.id]=rec(b'STAT',r.id,b''.join(sr(a,m.encode()+b'\0' if a==b'MODL' else c) for a,c in tes4.subs(r.data())),r.flags&~0x40000);print('model under its first name',m)
# Rune stones with a glowing face: OpenMW draws the glow as a solid green slab, so they become the plain stone of the same shape.
plain={z(r.d().get(b'MODL',b'')).lower():r.id for r in R if r.type=='STAT'};glow=0
for r in R:
    if r.type=='REFR' and r.world in TAMKIDS and r.id not in GONE and r.id not in swap:
        t=B.get(struct.unpack('<I',r.d()[b'NAME'])[0]);q=re.fullmatch(r'(.*runestoneext\d+)glyph\d+\w?(\.nif)',z(t.d().get(b'MODL',b'')).lower()) if t else None
        if q:
            swap[r.id]=rec(b'REFR',r.id,b''.join(sr(a,struct.pack('<I',plain[q[1]+q[2]]) if a==b'NAME' else c) for a,c in tes4.subs(r.data())),r.flags&~0x40000);glow+=1
print('glowing rune stones made plain',glow)
GONE|=gate;print('dropped, model not in Oblivion itself',len(gate))
# Kvatch burned down months ago, so nothing burns there any more. OpenMW would also show Oblivion's flames as standing pictures, and the large ones here stand out.
flames=set()
for r in R:
    if r.type=='REFR' and r.id not in GONE and ('Kvatch' in WN[r.world] and r.world in WORLDS if r.world else r.cell in INTS and z(B[r.cell].d().get(b'EDID',b'')).startswith('KvatchCastle')):
        t=B.get(struct.unpack('<I',r.d()[b'NAME'])[0])
        if t and t.type in('ACTI','LIGH','STAT') and z(t.d().get(b'MODL',b'')).lower().startswith('fire\\fireopen'):flames.add(r.id)
GONE|=flames;print('flames put out in Kvatch',len(flames))
# The spectators in the Arena are models that OpenMW cannot move. The Arena is an empty venue (see VENUE in build_npcs.py).
crowd={r.id for r in R if r.type=='REFR' and r.id not in GONE and (t:=B.get(struct.unpack('<I',r.d()[b'NAME'])[0])) and 'arenaspectator' in z(t.d().get(b'MODL',b'')).lower()}
GONE|=crowd;print('spectators taken out of the Arena',len(crowd))
# Doors that a wall hides from whoever wants to open them come forward a little, and cobwebs across doors go: see doors.py. Done after the planting, which keeps clear of
# the places where the doors were.
DOORS=json.load(open(config.DATA+'/doors.json'));moved={int(i,16):v for i,v in DOORS['shift'].items()};GONE|={int(i,16) for i in DOORS['webs']}
for i,v in moved.items():
    r=B[i];d=r.d();assert i not in swap and B[struct.unpack('<I',d[b'NAME'])[0]].type=='DOOR'
    p=struct.unpack('<6f',d[b'DATA']);swap[i]=rec(b'REFR',i,b''.join(sr(a,struct.pack('<6f',*(p[k]+v[k] for k in range(3)),*p[3:]) if a==b'DATA' else c) for a,c in tes4.subs(r.data())),r.flags&~0x40000)
# Cave doors that let the player out below the ground: Oblivion lifts them up, OpenMW lets them fall for ever.
@functools.lru_cache(200)
def heights(g):
    v=landrec[g].d()[b'VHGT'];b=struct.unpack_from('<f',v)[0];dl=struct.unpack_from('<1089b',v,4);h=[]
    for row in range(33):
        b+=dl[row*33];c=b;h.append([c*8])
        for q in range(1,33):c+=dl[row*33+q];h[-1].append(c*8)
    return h
lifted=0
for r in R:
    if r.type!='REFR' or b'XTEL' not in (d:=r.d()) or r.id in GONE:continue
    t,x,y,h=struct.unpack_from('<I3f',d[b'XTEL']);g=(int(x//4096),int(y//4096))
    if t not in B or B[t].world!=TAM or g not in landrec or b'VHGT' not in landrec[g].d():continue
    u,v=(x-g[0]*4096)/128,(y-g[1]*4096)/128;i,j=min(31,int(u)),min(31,int(v));u-=i;v-=j;H_=heights(g)
    top=(H_[j][i]*(1-u)+H_[j][i+1]*u)*(1-v)+(H_[j+1][i]*(1-u)+H_[j+1][i+1]*u)*v
    if top-h>12:
        assert r.id not in swap;moved[r.id]=(0,0,0);lifted+=1
        swap[r.id]=rec(b'REFR',r.id,b''.join(sr(a,c[:12]+struct.pack('<f',FINE(top+5))+c[16:] if a==b'XTEL' else c) for a,c in tes4.subs(r.data())),r.flags&~0x40000)
print('arrival spots raised to the ground',lifted)
print('doors brought in front of their wall',len(DOORS['shift']),'cobwebs taken off doors',len(DOORS['webs']))
# --- what belongs to Cyrodiil. The rest of Oblivion (its realms, the Shivering Isles, test and dream worlds, rooms nobody can enter) stays out.
kept=[r for r in R if (r.cell in INTS or r.id in INTS and r.type=='CELL' if r.world is None else r.world in WORLDS) or r.type=='WRLD' and r.id in WORLDS]
kept=[r for r in kept if r.type not in('ACHR','ACRE','PGRD','ROAD') and r.id not in GONE];there={r.id for r in kept}
# Doors into something that is left out look as before but cannot be used: they become plain objects of the same shape.
shut={}
for r in kept:
    if r.type=='REFR' and b'XTEL' in (d:=r.d()) and struct.unpack_from('<I',d[b'XTEL'])[0] not in there:
        t=B[struct.unpack('<I',d[b'NAME'])[0]];shut[r.id]='CYR_Shut_'+z(t.d()[b'EDID'])
STATS.add(shut.values());doormodel={'CYR_Shut_'+z(r.d()[b'EDID']):z(r.d().get(b'MODL',b'\0')) for r in R if r.type=='DOOR'}
for i,n in shut.items():
    assert doormodel[n] and i not in swap;r=B[i];print('shut door',hex(i),n)
    swap[i]=rec(b'REFR',i,b''.join(sr(a,struct.pack('<I',STATS[n]) if a==b'NAME' else c) for a,c in tes4.subs(r.data()) if a not in(b'XTEL',b'XLOC')),r.flags&~0x40000)
# Every object in the list is written, used or not, because other mods may place it. A plant that is gone from Tamriel Data stops the build here.
stats=b''.join(rec(b'STAT',STATS[e],sr(b'EDID',e.encode()+b'\0')+sr(b'MODL',(model[e[4:]] if e.startswith('PCT_') else doormodel[e]).encode('cp1252')+b'\0')+sr(b'MODB',struct.pack('<f',600))) for e in STATS.l if not e.startswith('CYA_')) # those are made by gates.py
# Building pieces and furniture are kept even if nothing uses them, for other modders; not those of Oblivion's realms or without a model here
KIT=('STAT','DOOR','ACTI','CONT','FURN','LIGH','FLOR','MISC','BOOK','KEYM')
def kit(r):
    m=z(r.d().get(b'MODL',b'')).lower().replace('/','\\');return m and 'meshes\\'+m in have and not m.startswith('oblivion')
roots=[r for r in kept if r.id not in swap or r.id in shut or r.id in moved]+[r for r in R if r.type in KIT and kit(r)]
BASES=reach.needed(R,B,roots);out_=collections.Counter(r.type for r in R if r.world is None and r.cell is None and r.type not in('CELL','WRLD','TES4') and r.id not in BASES)
print('kept worlds',len(WORLDS),'interiors',len(INTS),'base records left out',dict(out_))
# Place names. OpenMW and many mods show a cell's editor ID as its name, so the countryside gets none and every named cell of a city world gets the
# city's name. coc goes to the last cell with a name, so the arrival cell of each city (PLACE) is written at the end of its world.
IC='Imperial City, '
PLACE={'LeyawiinWorld':('Leyawiin','LeyawiinExterior15'),'BrumaWorld':('Bruma','BrumaExterior05'),'BravilWorld':('Bravil','BravilPlaza'),'AnvilWorld':('City of Anvil','AnvilExterior02'),
 'CheydinhalWorld':('Cheydinhal','CheydinhalExterior07'),'SkingradWorld':('Skingrad','SkingradExterior'),'ChorrolWorld':('Chorrol','ChorrolExterior14'),'KvatchPlaza':('Kvatch','KvatchMainPlaza'),
 'ICMarketDistrict':(IC+'Market District','ICMarketDistrict01'),'ICTalosPlazaDistrict':(IC+'Talos Plaza District','ICTalosPlazaDistrict03'),'ICTempleDistrict':(IC+'Temple District','ICTempleDistrict03'),
 'ICElvenGardensDistrict':(IC+'Elven Gardens District','ICElvenGardensDistrict02'),'ICArboretumDistrict':(IC+'Arboretum','ICArboretum02'),'ICImperialPalace':(IC+'Green Emperor Way','ICPalace05'),
 'ICTheArcaneUniversity':(IC+'Arcane University','ICTheArcaneUniversity01'),'ICArenaDistrict':(IC+'Arena District','ICArena01'),'ICImperialPrisonDistrict':(IC+'Prison District','ICImperialLegionHQ05')}
# shown on the map and in the corner where a cell has no name of its own ('City of Anvil', because Project Cyrodiil has its own Anvil)
WFULL={'Tamriel':'Cyrodiil','AnvilCastleCourtyardWorld':'City of Anvil'}|{w:n for w,(n,_) in PLACE.items()}
cellname={r.id:z(r.d().get(b'EDID',b'\0')) for r in cells.values()};named=collections.Counter()
main={r.id:r.world for r in cells.values() if r.world and PLACE.get(WN[r.world],(0,0))[1]==cellname[r.id]};assert len(main)==len(PLACE),main
import places
ROOMS=places.names([cells[i] for i in INTS],{r.id:r for r in R if r.type=='REFR'},{w:WN[w] for w in WORLDS},{tes3.z(s[0][1]).lower() for f in tes3.FILES for t,s in tes3.load(f,('CELL',)) if s[0][1]!=b'\0'})
def rename(i,raw): # CELL and WRLD records
    r=B[i]
    if r.type=='WRLD':
        n=WFULL.get(WN[i])
        if not n:return raw
        l=[(a,b) for a,b in tes4.subs(r.data()) if a!=b'FULL'];l.insert(1,(b'FULL',n.encode()+b'\0'))
    else:
        if not cellname[i]:return raw
        if not r.world:
            if i not in ROOMS:return raw
            n=ROOMS[i];assert n not in CITYNAMES,'coc would go to this room: '+n
            l=[(b'EDID',n.encode('cp1252')+b'\0'),(b'FULL',n.encode('cp1252')+b'\0')]+[(a,b) for a,b in tes4.subs(r.data()) if a not in(b'EDID',b'FULL')];named['rooms']+=1
            return rec(b'CELL',i,b''.join((sr(b'XXXX',struct.pack('<I',len(b)))+a+b'\0\0'+b) if len(b)>65535 else sr(a,b) for a,b in l),r.flags&~0x40000)
        n=PLACE.get(WN[r.world],('',))[0]
        l=[(a,b) for a,b in tes4.subs(r.data()) if a!=b'EDID'];named['kept' if n else 'cleared']+=1
        if n:l.insert(0,(b'EDID',n.encode()+b'\0'))
    return rec(r.type.encode(),i,b''.join((sr(b'XXXX',struct.pack('<I',len(b)))+a+b'\0\0'+b) if len(b)>65535 else sr(a,b) for a,b in l),r.flags&~0x40000)
CITYNAMES={n for n,_ in PLACE.values()}|{'Anvil'}
# Doors say where they lead. OpenMW shows the name of the door's type, so there is one copy of the type for every place behind it. Swinging doors, and those that
# lead to another spot of the same place, keep Oblivion's name; shams that pass the player on (scripts/cyrodiil/objects.lua) carry the name of the real door.
WATERFRONT=lambda x,y:abs(x-17800)<9000 and abs(y-45500)<7500 # part of the open country, but a district of the city
def behind(i): # number of the place a door leads to, and its name
    r=B[i];t,x,y=struct.unpack_from('<I2f',r.d()[b'XTEL']);t=B[t];k=t.world or t.cell
    if k==(r.world or r.cell):return None
    if k==TAM and WATERFRONT(x,y):return 0,IC.rstrip(', ')+' Waterfront'
    return k,(WFULL.get(WN[k]) or z(B[k].d().get(b'FULL',b''))) if t.world else ROOMS[k]
where={};stood=lambda r:tuple(a+b for a,b in zip(struct.unpack_from('<3f',r.d()[b'DATA']),moved.get(r.id,(0,0,0))));import obnif
refs_=[r for r in kept if r.type=='REFR' and r.id not in shut]
for r in refs_:
    if b'XTEL' in r.d() and (n:=behind(r.id)) and n[1]:where[r.id]=n
for i,(l,_) in reach.shams(refs_,B,obnif.Bsa().get,stood).items():
    if l and len(n:={where.get(k) for k in l})==1 and None not in n:where[i]=n.pop()
LEADS={}
for i,(k,n) in where.items():
    b=B[struct.unpack('<I',B[i].d()[b'NAME'])[0]];assert b.type=='DOOR' and b.id in BASES
    if b'FULL' in b.d():LEADS[i]=('%s %06x'%(z(b.d()[b'EDID']),k),b,n)
DOORNO=numbering.doors;DOORNO.add(v[0] for v in LEADS.values());leads={}
for i,(k,b,n) in LEADS.items():
    leads[k]=rec(b'DOOR',DOORNO[k],b''.join(sr(a,b'CYR_Door_'+k.replace(' ','_').encode()+b'\0' if a==b'EDID' else n.encode('cp1252')+b'\0' if a==b'FULL' else c) for a,c in tes4.subs(b.data())),b.flags&~0x40000)
    old=tes4.subs(swap[i][20:]) if i in swap else tes4.subs(B[i].data());swap[i]=rec(b'REFR',i,b''.join(sr(a,struct.pack('<I',DOORNO[k]) if a==b'NAME' else c) for a,c in old),B[i].flags&~0x40000)
leads=b''.join(leads[k] for k in sorted(leads,key=DOORNO.ix.get));print('doors that say where they lead',len(LEADS),'types',len(set(v[0] for v in LEADS.values())),'places',len(set(where.values())))
json.dump({'%06x'%i:[n,k] for i,(k,_,n) in sorted(LEADS.items())},open(config.WORK+'/doornames.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
tail={} # arrival cells, taken out of their block and written last
nrec=[0]
DROP={b'INFO',b'DIAL',b'QUST',b'PACK',b'IDLE',b'CSTY',b'LSCR',b'SCPT',b'ROAD'};DROPREF={b'ACHR',b'ACRE',b'PGRD'}
src=open(tes4.OB,'rb').read()
has6=set()
def scan(p,e):
    while p<e:
        n=struct.unpack_from('<I',src,p+4)[0]
        if src[p:p+4]==b'GRUP':
            if struct.unpack_from('<i',src,p+12)[0]==6:has6.add(struct.unpack_from('<I',src,p+8)[0])
            scan(p+20,p+n);p+=n
        else:p+=20+n
scan(20+struct.unpack_from('<I',src,4)[0],len(src))
def temp(c):x=extra.pop(c);nrec[0]+=len(x);return grp(struct.pack('<I',c),9,b''.join(x))
def build(p,e):
    o=[]
    while p<e:
        t=src[p:p+4];n,f,i=struct.unpack_from('<III',src,p+4)
        if t==b'GRUP':
            lab=src[p+8:p+12];gt=struct.unpack_from('<i',src,p+12)[0]
            who=struct.unpack('<I',lab)[0]
            if not(gt==0 and lab in DROP or gt==1 and who not in WORLDS or gt==6 and B[who].world is None and who not in INTS):
                b=build(p+20,p+n)
                own_=struct.unpack('<I',lab)[0] if gt in(1,6) else None
                if gt==0 and lab==b'STAT':b+=stats
                if gt==0 and lab==b'DOOR':b+=leads
                if gt==9:
                    x=extra.pop(struct.unpack('<I',lab)[0],None)
                    if x:b+=b''.join(x);nrec[0]+=len(x)
                if gt==6 and struct.unpack('<I',lab)[0] in extra:b+=temp(struct.unpack('<I',lab)[0])
                if gt==1 and struct.unpack('<I',lab)[0] in newcells:
                    q=b''
                    for c,(gx,gy) in newcells[struct.unpack('<I',lab)[0]]:
                        q+=rec(b'CELL',c,sr(b'DATA',b'\x02')+sr(b'XCLC',struct.pack('<ii',gx,gy)))+grp(struct.pack('<I',c),6,temp(c));nrec[0]+=1
                    gx,gy=newcells[struct.unpack('<I',lab)[0]][0][1];b+=grp(struct.pack('<hh',gy//32,gx//32),4,grp(struct.pack('<hh',gy//8,gx//8),5,q))
                if gt==1:
                    for c,w in main.items():
                        if w==own_:
                            gx,gy=struct.unpack_from('<ii',cells[c].d()[b'XCLC']);b+=grp(struct.pack('<hh',gy//32,gx//32),4,grp(struct.pack('<hh',gy//8,gx//8),5,b''.join(tail.pop(c))))
                q=b'GRUP'+struct.pack('<I',len(b)+20)+src[p+8:p+20]+b
                if gt==6 and own_ in main:tail[own_].append(q)
                elif b or gt>=6:o.append(q)
            p+=n;continue
        q=p+20+n
        r=B[i];ok=i in WORLDS if t==b'WRLD' else r.world is not None or i in INTS if t==b'CELL' else i in BASES if r.world is None and r.cell is None else True
        if ok and t not in DROPREF and not(t==b'REFR' and i in GONE):
            x=swap.get(i) or src[p:q];nrec[0]+=1;to=o
            if t in(b'CELL',b'WRLD'):x=rename(i,x)
            if t==b'CELL' and i in main:to=tail.setdefault(i,[])
            to.append(x)
            if t==b'CELL' and i in extra and i not in has6:to.append(grp(struct.pack('<I',i),6,temp(i)))
        p=q
    return b''.join(o)
hl=struct.unpack_from('<I',src,4)[0];body=build(20+hl,len(src))
assert not tail;print('place names',dict(named))
def tally(p,e): # records and groups, as Oblivion.esm counts them
    n=0
    while p<e:
        l=struct.unpack_from('<I',body,p+4)[0];n+=1
        if body[p:p+4]==b'GRUP':n+=tally(p+20,p+l);p+=l
        else:p+=20+l
    return n
hd=sr(b'HEDR',struct.pack('<fII',1.0,tally(0,len(body)),0x01000000))+sr(b'CNAM',b'Cyrodiil: Starry Heart of Nirn\0')+sr(b'SNAM',release.TITLE+release.UNOFFICIAL+b'\0')
out=rec(b'TES4',0,hd,1)+body
os.makedirs(os.path.dirname(OUT),exist_ok=True);open(OUT+'.tmp','wb').write(out);os.replace(OUT+'.tmp',OUT)
json.dump({'%d,%d'%g:k for g,k in creg.items()},open(config.WORK+'/regions.json','w'))
json.dump(config.READ,open(config.WORK+'/meshes.json','w'),indent=0,sort_keys=True)
print('numbers, total and new',numbering.save(),'grass',nextgrass-numbering.GRASS)
print('giants near buildings replaced',swapped_small);print('removed hidden/gate refs',len(GONE),'bytes',len(out),'swapped',len(swap),dict(cnt),'extra',made,'unplaced',sum(map(len,extra.values())))
