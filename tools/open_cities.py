"""Open cities. In Oblivion every walled city is a land of its own, and from outside one sees a simplified copy of it. Here the real city takes the place of the copy
in the open country: its lands use the same ground and the same coordinates. Runs after the people are placed; rewrites CyrodiilWorld.esm, places.lua and writes open.lua.
  python open_cities.py               part of the build
  python open_cities.py -map CITY     only draws work/open_CITY.png and lists what stays: blue the city's own pieces, red those of the countryside, grey what goes, green the inside
Rules: inside the walls and at them the city's own pieces win, farther out those of the countryside. Every record keeps its number. The old lands stay, empty, so that a
save from before finds its place: scripts/cyrodiil/open.lua brings the player and all he left there over."""
import sys,os,struct,collections,math,re,zlib
import config,tes4,numbering,obnif,collide,niches,gates,council,owners
from tes4 import z
T=0x3c;FILE=config.BUILD+'/CyrodiilWorld.esm';S=64
# lands: what belongs together; the first gives the cells their name. shut: lines that close the outline where no wall stands (river, broken wall).
# copy: more models of the countryside that only stand in for the real ones. own: models of the city's land that only show what lies outside. keep/drop: single pieces by number
CITY=[dict(lands=('ChorrolWorld',)),dict(lands=('BrumaWorld',)),
 dict(lands=('CheydinhalWorld',)),
 dict(lands=('BravilWorld',),also='watergate'), # the river gates only stand in the countryside
 dict(lands=('SkingradWorld',),leave=((( -63296,-3008),3200),((-60800,700),1900))), # Castle Skingrad and its bridge: the real ones stand in the countryside
 dict(lands=('AnvilWorld','AnvilCastleCourtyardWorld'),pair='ancastlegate01', # these gatehouses are open on one side only: the one that faces in and the one that faces out both stay
  lower={0x038e48:20}, # a step too high to climb where the two floors of the north gate meet
  copy='anvilhousegeneric01',both=(((-187000,-40300),2600),),drop=(0x03ab20,0x03ab21,0x03ab22), # the castle: its terrace and outer walls only stand in the countryside
  less=r'castle\\(skingrad\\skcastle(wall|base)|anvil\\ancastle(wallflat|roof|under|tower))',where=((-187000,-40300),2600)),
 dict(lands=('LeyawiinWorld',)),
 dict(lands=('KvatchEntrance','KvatchPlaza','KvatchEast'),drop=(0x028d03,0x05d1c8)), # its portcullis is up
 dict(lands=('ICMarketDistrict','ICArboretumDistrict','ICTalosPlazaDistrict','ICElvenGardensDistrict','ICTempleDistrict','ICArenaDistrict','ICImperialPrisonDistrict','ICImperialPalace','ICTheArcaneUniversity'),doors=True,outworks='icexteriorwall|icauouterwall|icprisonouterwall')] # its walls have no passages: the doors stay and lead through them; the outside of the walls only stands in the countryside
WALL=re.compile(r'architecture\\(castle|cheydinhal|anvil|bruma|bravil|skingrad|leyawiin|chorrol|imperialcity|kvatch)\\.*(wall|tower|gate|keep|citydoor|doorlarge|castledoor)');NOWALL=re.compile(r'banner|light|stonewall|watergate|bridge|house')
class World:
    def __init__(s,fn):
        s.src=open(fn,'rb').read();s.R=R=tes4.load(fn);s.W={z(r.d()[b'EDID']):r.id for r in R if r.type=='WRLD'};s.full={r.id:z(r.d().get(b'FULL',b'')) for r in R if r.type=='WRLD'}
        s.B={r.id:(r.type,z(r.d().get(b'MODL',b'')).lower(),z(r.d().get(b'EDID',b''))) for r in R if r.world is None and r.cell is None};s.C={r.id:r for r in R if r.type=='CELL'}
        s.refs=collections.defaultdict(list)
        for r in R:
            if r.type=='REFR' and r.world:
                d=r.d();s.refs[r.world].append((r.id,struct.unpack('<6f',d[b'DATA']),s.B.get(struct.unpack('<I',d[b'NAME'])[0],('?','','?')),d,r))
        s.land={q[0]:w for w in s.refs for q in s.refs[w]};s.cell={};s.all=None
        for i,r in s.C.items():
            if r.world==T:
                x=r.d().get(b'XCLC')
                if x and r.grp==5:s.cell[struct.unpack_from('<ii',x)]=i
                elif s.all is None:s.all=i # holds what is always loaded, for example doors
bsa=None;TR={}
def tris(m):
    global bsa
    if m not in TR:bsa=bsa or obnif.Bsa();b=bsa.get(m);TR[m]=(obnif.tris(b)[0] or []) if b else []
    return TR[m]
def footprint(q,cells,size=S):
    x=q[1];s=struct.unpack('<f',q[3][b'XSCL'])[0] if b'XSCL' in q[3] else 1;M=collide.rot(*x[3:])
    for v,t in tris(q[2][1]):
        P=[(M[0][0]*a*s+M[0][1]*b*s+M[0][2]*c*s+x[0],M[1][0]*a*s+M[1][1]*b*s+M[1][2]*c*s+x[1]) for a,b,c in v]
        for f in t:
            p=[P[i] for i in f];l=max(math.dist(p[0],p[1]),math.dist(p[1],p[2]),math.dist(p[0],p[2]));n=min(60,int(l/(size*.7))+1)
            for i in range(n+1):
                for j in range(n+1-i):a,b=i/n,j/n;cells.add((int((p[0][0]*(1-a-b)+p[1][0]*a+p[2][0]*b)//size),int((p[0][1]*(1-a-b)+p[1][1]*a+p[2][1]*b)//size)))
COPIES={numbering.PLANT+i for i,k in enumerate(numbering.plants.l) if '@' in k}
def plant(q):return q[0]>=numbering.PLANT or q[2][0]=='TREE' or bool(re.match(r'(pc|sky|tr|grass|x|y|t|f|o)\\|trees|plants|grass',q[2][1]))
def isgate(w,q,lands):
    if b'XTEL' not in q[3]:return False
    o=w.land.get(struct.unpack_from('<I',q[3][b'XTEL'])[0]);return o is not None and (o==T or o in lands)
def plan(w,c):
    "What goes and what moves for one city"
    lands=[w.W[n] for n in c['lands']];own=[q for l in lands for q in w.refs[l]];gone={};twin=lambda q:400 if 'cathedral\\cathedral' in q[2][1] and 'door' not in q[2][1] else 60;keep=[]
    ends=[sorted(q[1][k] for q in own if WALL.search(q[2][1])) for k in(0,1)];k=len(ends[0])//50;ex=(ends[0][k]-3000,ends[0][-1-k]+3000,ends[1][k]-3000,ends[1][-1-k]+3000)
    for q in own: # strays, miles away
        if not(ex[0]<q[1][0]<ex[1] and ex[2]<q[1][1]<ex[3]):gone[q[0]]=q;assert b'XTEL' not in q[3],hex(q[0])
    far=len(gone);own=[q for q in own if q[0] not in gone]
    gates=[q for q in own if isgate(w,q,lands)];gid={q[0] for q in gates};wall=set()
    ring=[q for q in own if WALL.search(q[2][1]) and not NOWALL.search(q[2][1].split('\\')[-1]) or q[0] in gid]
    if 'also' in c:ring+=[q for q in w.refs[T] if re.search(c['also'],q[2][1]) and any(math.dist(q[1][:2],r[1][:2])<1500 for r in ring)]
    for q in ring:footprint(q,wall)
    for (a,b),(e,f) in c.get('shut',()):
        n=int(math.dist((a,b),(e,f))/32)+1
        for i in range(n+1):wall.add((int((a+(e-a)*i/n)//S),int((b+(f-b)*i/n)//S)))
    thick={(a+i,b+j) for a,b in wall for i in(-1,0,1) for j in(-1,0,1)}
    x0,x1,y0,y1=(min(a for a,_ in thick)-2,max(a for a,_ in thick)+2,min(b for _,b in thick)-2,max(b for _,b in thick)+2);sea={(x0,y0)};st=[(x0,y0)]
    while st:
        a,b=st.pop()
        for g in((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
            if x0<=g[0]<=x1 and y0<=g[1]<=y1 and g not in sea and g not in thick:sea.add(g);st.append(g)
    inside={(a,b) for a in range(x0,x1+1) for b in range(y0,y1+1)}-sea
    # Where the walls have gaps: what lies between the houses counts as inside, too
    away=c.get('leave',());FAR=lambda q:any(math.dist(q[1][:2],p)<r for p,r in away);core_=set()
    for q in own:
        if 'architecture' in q[2][1] and q[0]<numbering.STATIC and q[0] not in gid and not WALL.search(q[2][1]) and not FAR(q):footprint(q,core_)
    K=c.get('close',14);D=[(i,j) for i in range(-K,K+1) for j in range(-K,K+1) if i*i+j*j<=K*K];big=set()
    for a,b in core_:
        for i,j in D:big.add((a+i,b+j))
    rim={(a,b) for a,b in big if (a+1,b) not in big or (a-1,b) not in big or (a,b+1) not in big or (a,b-1) not in big};bad={(a+i,b+j) for a,b in rim for i,j in D};inside|=(big-bad)|core_
    x0,x1,y0,y1=min(x0,min(a for a,_ in inside)),max(x1,max(a for a,_ in inside)),min(y0,min(b for _,b in inside)),max(y1,max(b for _,b in inside))
    INS=lambda q:(int(q[1][0]//S),int(q[1][1]//S)) in inside and not FAR(q)
    N=c.get('reach',7);near={(a+i,b+j) for a,b in wall for i in range(-N,N+1) for j in range(-N,N+1) if i*i+j*j<=N*N}|inside;AT=lambda q:(int(q[1][0]//S),int(q[1][1]//S)) in near and not FAR(q)
    tg=collections.defaultdict(list)
    for q in w.refs[T]:
        if x0*S-2000<q[1][0]<x1*S+2000 and y0*S-2000<q[1][1]<y1*S+2000:tg[int(q[1][0]//256),int(q[1][1]//256)].append(q)
    def by(x,y,r):return[q for a in range(int((x-r)//256),int((x+r)//256)+1) for b in range(int((y-r)//256),int((y+r)//256)+1) for q in tg.get((a,b),())]
    why=collections.Counter({'far away':far});out=[];mine=collections.defaultdict(list)
    for q in own:
        x,y=q[1][:2]
        if q[0] in gid:
            if c.get('doors'):keep.append(q)
            else:why['gate']+=1;gone[q[0]]=q
            continue
        if q[0] in COPIES or q[2][0]=='SBSP':why['copied plant']+=1;gone[q[0]]=q;continue
        if q[0] in c.get('drop',()) or 'less' in c and re.search(c['less'],q[2][1]) and math.dist(q[1][:2],c['where'][0])<c['where'][1]:gone[q[0]]=q;why['by number']+=1;continue
        if len(lands)>1: # two lands of one town show the same piece: the land it belongs to comes first in the list
            k=(q[2][1],int(q[1][0]//100),int(q[1][1]//100));m=next((o for i in(-1,0,1) for j in(-1,0,1) for o in mine.get((k[0],k[1]+i,k[2]+j),()) if o[4].world!=q[4].world and math.dist(o[1][:3],q[1][:3])<60),None)
            if m and q[2][1]:
                why['twin in another part']+=1
                if b'XTEL' not in q[3]:gone[q[0]]=q;continue
                if b'XTEL' not in m[3]:gone[m[0]]=m;keep=[p for p in keep if p[0]!=m[0]] # a door that leads somewhere stays
            mine[k].append(q)
        tw=[] if re.search(c.get('pair','^$'),q[2][1]) else [t for t in by(x,y,twin(q)) if t[2][1]==q[2][1] and q[2][1] and math.dist(t[1][:3],q[1][:3])<twin(q) and t[0] not in gone]
        if q[0] in c.get('keep',()):pass
        elif not INS(q):
            if plant(q) or tw or re.search(c.get('own','^$'),q[2][1]):why['shows what lies outside']+=1;gone[q[0]]=q;continue
        if tw:t=min(tw,key=lambda t:math.dist(t[1][:3],q[1][:3]));gone[t[0]]=t;why['twin in the countryside']+=1
        if not INS(q):out.append(q)
        keep.append(q)
    for q in () if c.get('doors') else gates:
        i=struct.unpack_from('<I',q[3][b'XTEL'])[0];t=next((p for p in w.refs[T] if p[0]==i),None)
        if t:gone[i]=t
    left=[];pairs=set()
    for l in tg.values():
        for t in l:
            if t[0] in gone or t[0] in c.get('keep',()):continue
            n=t[2][1].split('\\')[-1]
            if t[0] in c.get('drop',()):k='by number'
            elif re.search(c.get('pair','^$'),n) and any(math.dist(g[1][:2],t[1][:2])<250 for g in gates):pairs.add(t[0]);continue
            elif b'XTEL' in t[3]:continue
            elif INS(t) and plant(t):k='countryside plant inside'
            elif 'lod' in n and 'architecture' in t[2][1] and AT(t) or c.get('copy') and re.search(c['copy'],n) and AT(t):k='stand-in'
            elif AT(t) and WALL.search(t[2][1]) and not NOWALL.search(n) and not re.search(c.get('outworks','^$'),n) and not any(math.dist(t[1][:2],p)<r for p,r in c.get('both',())):k='wall of the copy'
            else:
                if AT(t):left.append(t)
                continue
            gone[t[0]]=t;why[k]+=1
    return dict(c=c,lands=lands,keep=keep,gone=gone,out=out,left=left,why=why,inside=inside,wall=wall,box=(x0,x1,y0,y1),gates=gates,own=own,pairs=pairs,near=near,tg=tg)
def picture(w,p,fn):
    s=32;x0,x1,y0,y1=[v*2 for v in p['box']];x0-=30;x1+=30;y0-=30;y1+=30;W_,H=x1-x0+1,y1-y0+1;im=bytearray(b'\xff'*(W_*H*3))
    def paint(cells,col):
        for a,b in cells:
            if x0<=a<=x1 and y0<=b<=y1:o=((y1-b)*W_+a-x0)*3;im[o:o+3]=bytes(col)
    paint(((a*2+i,b*2+j) for a,b in p['inside'] for i in(0,1) for j in(0,1)),(215,240,215));near=lambda q:'architecture' in q[2][1] and x0*s<q[1][0]<x1*s and y0*s<q[1][1]<y1*s
    A=set();B_=set();C=set()
    for q in p['gone'].values():
        if near(q) and q[4].world==T:footprint(q,A,s)
    for l in p['tg'].values():
        for q in l:
            if near(q) and q[0] not in p['gone']:footprint(q,B_,s)
    for q in p['keep']:
        if near(q):footprint(q,C,s)
    paint(A,(170,170,170));paint(C,(60,90,220));paint(B_-C,(225,40,40));paint(B_&C,(160,0,200));paint([(int(q[1][0]//s)+i,int(q[1][1]//s)+j) for q in p['gates'] for i in range(-3,4) for j in range(-3,4)],(250,200,0))
    raw=b''.join(b'\0'+bytes(im[k*W_*3:(k+1)*W_*3]) for k in range(H));ch=lambda t,b:struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b))
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',W_,H,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''));print('picture',W_,'x',H,'left top corner',x0*s,(y1+1)*s,'32 units a dot')
def forward(w,plans,shut):
    "The doors of the Imperial City whose niches are less deep now (niches.py): number -> the record with its new place, and the new spot where it leads"
    gone=set().union(*(p['gone'] for p in plans));Q={q[0]:q for l in w.refs.values() for q in l if q[0] not in gone};D={i:(q[1],*(lambda i,*p:(i,p))(*struct.unpack_from('<I3f',q[3][b'XTEL']))) for i,q in Q.items() if b'XTEL' in q[3] and 'icwalldoor01' in q[2][1]}
    go,arrive=niches.doors([(q[2][1],q[1]) for q in Q.values()],D);out={}
    for i in sorted((set(go)|set(arrive))-shut):
        r=Q[i][4];l=[]
        for a,b in tes4.subs(r.data()):
            for tag,at,way in((b'DATA',0,go),(b'XTEL',4,arrive)):
                if a==tag and i in way:x,y=struct.unpack_from('<2f',b,at);b=b[:at]+struct.pack('<2f',round(x+way[i][0],2),round(y+way[i][1],2))+b[at+8:]
            l.append((a,b))
        b=b''.join(a+struct.pack('<H',len(b))+b for a,b in l);out[i]=b'REFR'+struct.pack('<III',len(b),r.flags&~0x40000,i)+b'\0\0\0\0'+b
    assert len(go)==19;print('doors that come forward',len(out));return out
def write(w,plans):
    "The new world file"
    import release
    owned=owners.marked();mine=lambda i,raw:owners.mark(raw,owned[i]) if i in owned else raw
    shut=gates.doors(w);front=forward(w,plans,shut);pairs=set().union(*(p['pairs'] for p in plans));lower={i:h for p in plans for i,h in p['c'].get('lower',{}).items()};gone=set();add=collections.defaultdict(list);name={};old=set();src=w.src;done=collections.Counter()
    rec=lambda t,i,b,f=0:t+struct.pack('<III',len(b),f,i)+b'\0\0\0\0'+b;grp=lambda lab,gt,b,x=b'\0\0\0\0':b'GRUP'+struct.pack('<I',len(b)+20)+lab+struct.pack('<i',gt)+x+b;num=lambda c:struct.pack('<I',c)
    for p in plans:
        p['keep']=[q for q in p['keep'] if q[0] not in shut];gone|=set(p['gone']);old|=set(p['lands']);per=collections.defaultdict(collections.Counter);room=collections.Counter((a*S//4096,b*S//4096) for a,b in p['inside'])
        for q in p['keep']:
            g=(int(q[1][0]//4096),int(q[1][1]//4096));add[w.all if q[4].grp==8 else w.cell[g]].append((q[0],mine(q[0],front.pop(q[0],q[4].raw))))
            if 'architecture' in q[2][1]:per[g][w.full[q[4].world]]+=1
        for g,c in per.items():
            if room[g]>=250:name[w.cell[g]]=max(c,key=lambda n:(c[n],n))
    # the walls of the Imperial City: passages instead of doors, and walkways on top (gates.py)
    stay={q[0]:q for p in plans for q in p['keep']}|{q[0]:q for q in w.refs[T] if q[0] not in gone};new,ways=gates.pieces([(i,q[2][1],q[1]) for i,q in stay.items() if q[2][1].startswith(gates.P)],tris);sub=lambda t,b:t+struct.pack('<H',len(b))+b
    L=numbering.lines('statics',numbering.NEW);more=[k for k in (*sorted('CYA_IC'+n+e for n,_ in new for e in('','_ref')),*(r[0]+'_ref' for r in council.ROOM)) if k not in set(L)];L+=more;numbering.write('statics',L);no={k:numbering.STATIC+i for i,k in enumerate(L)};stats=[];os.makedirs(config.WORK+'/gates',exist_ok=True)
    for f in os.listdir(config.WORK+'/gates'):os.remove(config.WORK+'/gates/'+f)
    for n,m in new:
        k='CYA_IC'+n;fn=k.lower()+'.nif';open(config.WORK+'/gates/'+fn,'wb').write(m.nif());stats.append((no[k],rec(b'STAT',no[k],sub(b'EDID',k.encode()+b'\0')+sub(b'MODL',b'cyrodiil\\'+fn.encode()+b'\0')+sub(b'MODB',struct.pack('<f',3000)))))
        i=no[k+'_ref'];add[w.cell[int(m.at[0]//4096),int(m.at[1]//4096)]].append((i,rec(b'REFR',i,sub(b'NAME',struct.pack('<I',no[k]))+sub(b'DATA',struct.pack('<6f',*m.at,0,0,0)))));w.land[i]=0
    room_=b''.join(rec(b'REFR',no[n+'_ref'],sub(b'NAME',struct.pack('<I',b))+(sub(b'XSCL',struct.pack('<f',s)) if s!=1 else b'')+sub(b'DATA',struct.pack('<6f',*at))) for n,b,at,s in council.ROOM);furnished=[]
    gone|=shut
    last={} # the cell that is found by the name of the city: the one that had the name in the city's own land
    for i,r in w.C.items():
        if r.world in old and z(r.d().get(b'EDID',b'')):last[r.world]=w.cell.get(struct.unpack_from('<ii',r.d()[b'XCLC'])) if b'XCLC' in r.d() else None
    last={c for l,c in last.items() if c in name and name[c]==w.full[l]};tail=collections.defaultdict(list)
    gone-={i for l in add.values() for i,_ in l if w.land[i]==T} # nothing of the countryside moves
    put=lambda c:b''.join(b for _,b in sorted(add.pop(c)))
    def build(p,e,world):
        o=[];cell=None
        while p<e:
            t=src[p:p+4];n,f,i=struct.unpack_from('<III',src,p+4)
            if t==b'GRUP':
                lab=src[p+8:p+12];gt=struct.unpack_from('<i',src,p+12)[0];who=struct.unpack('<I',lab)[0]
                if gt==6 and world in old:p+=n;cell=None;continue # the old land keeps its empty cells
                b=build(p+20,p+n,who if gt==1 else world)
                if gt==9 and who==council.CELL:b+=room_;furnished.append(1)
                if gt==0 and lab==b'STAT':b+=b''.join(x for _,x in sorted(stats))
                if world==T:
                    if gt==(8 if who==w.all else 9) and who in add:b+=put(who)
                    if gt==6 and who in add:b+=grp(lab,8 if who==w.all else 9,put(who))
                if gt==1 and who==T:
                    for c in sorted(last,key=lambda c:name[c]):
                        gx,gy=struct.unpack_from('<ii',w.C[c].d()[b'XCLC']);b+=grp(struct.pack('<hh',gy//32,gx//32),4,grp(struct.pack('<hh',gy//8,gx//8),5,b''.join(tail.pop(c))))
                q=b'GRUP'+struct.pack('<I',len(b)+20)+src[p+8:p+20]+b;(tail[who] if gt==6 and who in last else o).append(q);p+=n;cell=None;continue
            if cell in add:(tail[cell] if cell in last else o).append(grp(num(cell),6,grp(num(cell),9,put(cell))));done['cells that were empty']+=1
            q=p+20+n;cell=i if t==b'CELL' and world==T else None;x=src[p:q]
            if t==b'REFR' and i in gone:p=q;continue
            if t==b'REFR' and i in front:x=front.pop(i)
            if i in owned:x=owners.mark(x,owned[i]);done['owners']+=1
            if i in lower:
                k=x.index(b'DATA')+6+8;assert t==b'REFR' and not struct.unpack_from('<I',x,8)[0]&0x40000;x=x[:k]+struct.pack('<f',struct.unpack_from('<f',x,k)[0]-lower[i])+x[k+4:]
            if i in pairs: # a trace larger, so that walls in the same place do not flicker
                r=next(r for r in w.R if r.id==i);l=[(a,b) for a,b in tes4.subs(r.data()) if a!=b'XSCL'];k=next(k for k,(a,_) in enumerate(l) if a==b'DATA');l.insert(k,(b'XSCL',struct.pack('<f',1.003)))
                x=rec(b'REFR',i,b''.join(a+struct.pack('<H',len(b))+b for a,b in l),r.flags&~0x40000);done['pairs']+=1
            if t==b'CELL' and (i in name or world in old):
                r=w.C[i];l=[(a,b) for a,b in tes4.subs(r.data()) if a!=b'EDID' and (a!=b'FULL' or i not in name)]
                if i in name:l.insert(0,(b'EDID',name[i].encode()+b'\0'));done['named']+=1
                x=rec(b'CELL',i,b''.join(a+struct.pack('<H',len(b))+b for a,b in l),r.flags&~0x40000)
            (tail[i] if cell in last else o).append(x);p=q
        if cell in add:o.append(grp(num(cell),6,grp(num(cell),9,put(cell))))
        return b''.join(o)
    hl=20+struct.unpack_from('<I',src,4)[0];n=sum(map(len,add.values()));body=build(hl,len(src),None);assert len(furnished)==1,'the council chamber';assert not add and not tail and not front,(list(add),list(tail),list(front))
    def tally(p,e):
        k=0
        while p<e:
            l=struct.unpack_from('<I',body,p+4)[0];k+=1
            if body[p:p+4]==b'GRUP':k+=tally(p+20,p+l);p+=l
            else:p+=20+l
        return k
    head=bytearray(src[:hl]);assert head[20:24]==b'HEDR';struct.pack_into('<I',head,30,tally(0,len(body)))
    open(FILE+'.tmp','wb').write(bytes(head)+body);os.replace(FILE+'.tmp',FILE);print('gatehouses back to back',done['pairs']);print('doors between districts taken away',len(shut),'new pieces',len(new),'statics',len(L));print('moved into the open country',n,'gone',len(gone),'cells with a name',done['named'],'cells that were empty',done['cells that were empty'],'found by name',len(last));return old,ways
def build():
    w=World(FILE);plans=[]
    if all(not w.refs[w.W[n]] for c in CITY for n in c['lands']):raise SystemExit('The cities are open already: build the world again first.')
    for c in CITY:p=plan(w,c);plans.append(p);print(c['lands'][0],dict(p['why']),'moves',len(p['keep']))
    old,ways=write(w,plans);D=config.BUILD+'/scripts/cyrodiil/';square=collections.defaultdict(list);box={}
    for i,r in w.C.items():
        if r.world in old and b'XCLC' in (d:=r.d()):x,y=struct.unpack_from('<ii',d[b'XCLC']);b=box.setdefault(r.world,[x,y,x,y]);box[r.world]=[min(b[0],x),min(b[1],y),max(b[2],x),max(b[3],y)]
    for f in('spawns.lua','objects_data.lua'):
        for l,x,y in re.findall(r"\['([0-9a-f]{6}):(-?\d+):(-?\d+)'\]=",open(D+f,encoding='utf8').read()):
            k='%s:%s:%s'%(l,x,y)
            if int(l,16) in old and k not in square[x+':'+y]:square[x+':'+y].append(k)
    core={l:p for p in plans for l in p['lands']}
    for l in old: # only where something of the city stood; the old land reaches far into the country
        a=[(int(q[1][0]//4096),int(q[1][1]//4096)) for q in core[l]['keep'] if q[4].world==l];box[l]=[min(x for x,_ in a)-2,min(y for _,y in a)-2,max(x for x,_ in a)+2,max(y for _,y in a)+2]
    with open(D+'cities.lua','w',encoding='utf8',newline='\n') as f:
        f.write("-- generated by tools/open_cities.py. lands: the lands of their own that the cities had up to 0.6, now empty, and the squares they covered. at: the lists of a\n-- square of the open country that are still kept under the city's old land (spawns.lua, objects_data.lua). gates: the passages of the Imperial City, x and y of both ends, then the height of both floors\nreturn{country=0x%06x,lands={\n"%w.all)
        f.write(''.join("['%06x']={%d,%d,%d,%d,cell=0x%06x},\n"%(l,*box[l],min(i for i,r in w.C.items() if r.world==l)) for l in sorted(old))+'},\nat={\n'+''.join("['%s']={%s},\n"%(k,','.join("'%s'"%x for x in sorted(v))) for k,v in sorted(square.items()) if v)+'},\ngates={\n'+''.join('{%d,%d,%d,%d,%d,%d},\n'%g for g in ways)+'}}\n')
    s=open(D+'places.lua',encoding='utf8').read();mine={'%06x'%i for i,r in w.C.items() if r.world in old} # the temples: their cell only names the land
    open(D+'places.lua','w',encoding='utf8',newline='\n').write(re.sub(r'(cell=0x)([0-9a-f]{6})',lambda m:m[1]+('%06x'%w.all if m[2] in mine else m[2]),s))
if __name__=='__main__':
    if sys.argv[1:2]!=['-map']:build();raise SystemExit
    w=World(sys.argv[3] if len(sys.argv)>3 else FILE)
    for c in CITY:
        if sys.argv[2] not in c['lands'][0]:continue
        p=plan(w,c);print(c['lands'],dict(p['why']),'moves',len(p['keep']),'inside',len(p['inside']));picture(w,p,config.WORK+'/open_%s.png'%c['lands'][0])
        f=lambda q:'%06x %s %s'%(q[0],(q[2][1] or q[2][2]).replace('architecture\\',''),[round(v) for v in q[1][:3]]);dull=re.compile(r'rocks|marker|trigz')
        print('CITY PIECES OUTSIDE\n '+'\n '.join(sorted((f(q) for q in p['out'] if not dull.search(q[2][1])),key=lambda s:s[7:])));print('COUNTRYSIDE PIECES THAT STAY AT THE WALLS\n '+'\n '.join(sorted((f(q) for q in p['left'] if not dull.search(q[2][1]) and not plant(q)),key=lambda s:s[7:])))
