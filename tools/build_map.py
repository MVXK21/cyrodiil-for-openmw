"""The map of Cyrodiil for the map and compass in src/mod/scripts/cyrodiil/ngla (and for the full NGLA, which looks for it in the same place):
  scripts/NGLA/lands/cyrodiil/data.lua       every place, the frame and the list of pictures         textures/NGLA/map_cyrodiil/   the painted map in four sizes
  scripts/NGLA/lands/cyrodiil/interiors.lua  doors on the way out of every room, for the compass      scripts/cyrodiil/map_places.lua  Oblivion's map markers and the places they stand for
Made from the finished world, so it runs after open_cities.py; and last of all, because build_assets.py clears away pictures it does not know. The places follow NGLA's own generator (tools/generator/cyrodiil.py there), the painting its look; paint() needs no more than Python.
The result has to be the same on every PC. So: whole numbers, + - * / and square roots while painting; math.fsum instead of sum, which adds decimals differently since Python 3.12; PNG files without
compression, because Python 3.14 brings another zlib; and strips of a fixed height, however many of them are painted at a time."""
import sys,os,re,struct,math,zlib,time,collections,hashlib,json
from itertools import accumulate
CELL=4096;PX=32;STEP=CELL//PX # pixels per square: one for every height the game knows
TILE=512;STRIP=4;MARGIN=3 # squares painted at a time, and how many more above and below are needed for what is blurred
VOID=(34,32,30);LEVELS=(64,32,16,8)
# --- painting, one strip at a time, in several processes
S=28;ONES=1|1<<S|1<<2*S;M=(1<<S)-1 # a colour is one whole number, 28 bits each for red, green and blue: one sum does all three
pack=lambda c:c[0]|c[1]<<S|c[2]<<2*S
def table(f,n):return [f(i) for i in range(n)]
mix=lambda a,b,t:tuple(x*(1-t)+y*t for x,y in zip(a,b))
SHALLOW,DEEP,SHORE,CANOPY,BEYOND=(86,138,150),(26,50,76),(150,190,190),(50,80,42),(112,106,92)
def water(d):t=d/450;r=math.sqrt(t);return pack([int(x*16) for x in mix(SHALLOW,DEEP,r*math.sqrt(r))]) # by depth, a step for every 4 units
WATER=table(water,451);GLOWING=table(lambda g:pack([int(x*16*(g/255*.55)) for x in SHORE]),256);KEPT=table(lambda g:int(256*(1-g/255*.55)),256)
def heights(b):
    o,=struct.unpack_from('<f',b);d=struct.unpack_from('<1089b',b,4);out=[];a=o*8
    for r in range(33):a+=d[33*r]*8;out.append([round(v) for v in accumulate([a]+[x*8 for x in d[33*r+1:33*r+33]])])
    return out
def ground(subs,colour,zero):
    "32 rows of 32 packed colours, south first: the textures of the soil as they lie over each other, darkened a little where Oblivion's painters did"
    G=[[zero]*32 for _ in range(32)];layer=None;V=None
    for t,d in subs:
        if t==b'VCLR' and len(d)>=3267:V=d
        elif t in(b'BTXT',b'ATXT'):
            f,q=struct.unpack_from('<IB',d);c=colour.get(f,zero);r0,c0=16*(q>>1),16*(q&1)
            if t==b'BTXT':
                for r in range(r0,r0+16):G[r][c0:c0+16]=[c]*16
            else:layer=(c,r0,c0)
        elif t==b'VTXT' and layer:
            c,r0,c0=layer;layer=None
            for p,_,o in struct.iter_unpack('<HHf',d[:len(d)//8*8]):
                y,x=divmod(p,17)
                if y<16 and x<16:
                    a=int(min(1,max(0,o))*64);g=G[r0+y];g[c0+x]=(g[c0+x]*(64-a)+c*a>>6)&MASK
    if V:
        for r in range(32):
            b=99*r;g=G[r];G[r]=[(p&M)*(166+(x*90>>8))>>8|((p>>S&M)*(166+(y*90>>8))>>8)<<S|((p>>2*S)*(166+(z*90>>8))>>8)<<2*S for p,x,y,z in zip(g,V[b:b+96:3],V[b+1:b+96:3],V[b+2:b+97:3])]
    return G
MASK=pack((0xffff,)*3)
def soft(rows): # every pixel with its neighbours, 1 2 1 each way; the result is 16 times as large
    R=[[a+2*b+c for a,b,c in zip([r[0]]+r,r,r[1:]+[r[-1]])] for r in rows]
    return [[a+2*b+c for a,b,c in zip(R[max(0,i-1)],R[i],R[min(len(R)-1,i+1)])] for i in range(len(R))]
def box(rows,k): # mean over 2k+1 pixels each way, times (2k+1)^2
    n=2*k+1;R=[]
    for r in rows:
        if not any(r):R.append(r);continue
        s=list(accumulate([0]+[r[0]]*k+r+[r[-1]]*k));R.append([b-a for a,b in zip(s,s[n:])])
    P=[R[0]]*k+R+[R[-1]]*k;s=[sum(c) for c in zip(*P[:n])];out=[s]
    for i in range(1,len(rows)):s=[x+b-a for x,a,b in zip(s,P[i-1],P[i+n-1])];out.append(s)
    return out
def blur(rows,ks): # three boxes are nearly a bell
    for k in ks:n=(2*k+1)**2;rows=[[x//n for x in r] if any(r) else r for r in box(rows,k)]
    return rows
def fade(bare,y): # from the middles of the squares to the row of pixels y
    nr,nc=len(bare),len(bare[0]);a=(2*y+1-PX)/(2*PX);r=math.floor(a);t=a-r;m=[p*(1-t)+q*t for p,q in zip(bare[min(nr-1,max(0,r))],bare[min(nr-1,r+1)])];o=[]
    if not any(m):return [0]*(nc*PX)
    for x in range(nc*PX):b=(2*x+1-PX)/(2*PX);i=math.floor(b);u=b-i;o.append(int(m[max(0,i)]*(1-u)+m[min(nc-1,i+1)]*u))
    return o
def strip(job):
    "One strip of the map, top row first: the bytes of its pixels"
    top,cols,cells,trees,bare,colour,zero=job;rows=STRIP+2*MARGIN;W=cols*PX;n=rows*PX;m=MARGIN*PX
    H=[None]*n;G=[None]*n;L=[None]*n # height above the water, soil, 1 for land, None for nothing at all
    for cy in range(rows):
        part=[cells.get((cy,cx)) for cx in range(cols)];dec=[c and(heights(c[0]),c[1],ground(c[2],colour,zero) if MARGIN-1<=cy<=rows-MARGIN else None) for c in part]
        for r in range(PX):
            h,g,l=[],[],[];y=PX-1-r
            for d in dec:
                if d:a=d[0][y][:PX];w=d[1];h+=[x-w for x in a] if w else a;g+=d[2][y] if d[2] else [zero]*PX;l+=[1]*PX
                else:h+=[0]*PX;g+=[zero]*PX;l+=[0]*PX
            H[cy*PX+r],G[cy*PX+r],L[cy*PX+r]=h,g,l
    dry=[[255 if x>0 else 0 for x in r] for r in H];glow=blur(dry,(22,22,22))[m:-m]
    G=soft(G[m-2:n-m+2])[2:-2]
    T=[[0]*W for _ in range(n)]
    for x,y in trees:T[y][x]+=1<<20
    T=T[m-12:n-m+12];cover=[[x>>8 for x in r] if any(r) else r for r in blur(T,(3,3,2))[12:-12]];grain=[[x>>12 for x in r] for r in soft(T)[12:-12]];out=bytearray()
    for i in range(STRIP*PX):
        y=m+i;h=H[y];up,down=H[y-1],H[y+1];left=[h[0]]+h[:-1];right=h[1:]+[h[-1]];l=L[y];g=G[i];cv=cover[i]
        if any(cv): # the crowns of the trees: a forest is made of objects, and without them the map would show a desert
            gr=grain[i]
            g=[p if not c else ((p*(256-(a:=min(205,(min(159,c)+min(45,q*45//683))))))>>8&MASK)+(CROWN[a]*(105+((p&M)+(p>>S&M)+(p>>2*S))*128//(3*16*140))>>8&MASK) for p,c,q in zip(g,cv,gr)]
        f=fade(bare,top+i)
        if any(f):g=[p if not b else((p*(256-b)>>8)&MASK)+(BARE*b>>8&MASK) for p,b in zip(g,f)]
        row=[]
        for p,a,e,w,u,d,k,s in zip(g,h,right,left,up,down,glow[i],l):
            if a>0:
                gx=(e-w)*RISE;gy=(d-u)*RISE;t=(.70710678+.5*(gx+gy))/math.sqrt(1+gx*gx+gy*gy)
                t=int(141+154*t) if t>0 else 141 # 256 is full light
                if e<=0 or w<=0 or u<=0 or d<=0:t=t*200>>8 # the line along the shore
                row.append(p*t>>8&MASK)
            elif s:row.append((WATER[min(450,-a>>2)]*KEPT[k]>>8&MASK)+GLOWING[k])
            else:row.append(NIGHT)
        b=bytearray(3*W);b[0::3]=bytes([x if (x:=(p&0xfffffff)>>4)<256 else 255 for p in row]);b[1::3]=bytes([x if (x:=(p>>S&M)>>4)<256 else 255 for p in row]);b[2::3]=bytes([x if (x:=(p>>2*S)>>4)<256 else 255 for p in row]);out+=b
    return bytes(out)
RISE=1.6/(2*STEP);CROWN=table(lambda a:pack([x*16*a//256 for x in CANOPY]),256);BARE=pack([x*16 for x in BEYOND]);NIGHT=pack([x*16 for x in VOID])
def half(b,w,h): # the same picture at half the size
    o=bytearray(w//2*(h//2)*3);n=w*3
    for y in range(0,h-1,2):
        p,q=b[y*n:y*n+n],b[y*n+n:y*n+2*n];r=bytearray(n//2)
        for c in range(3):r[c::3]=bytes([a+d+e+f+2>>2 for a,d,e,f in zip(p[c::6],p[c+3::6],q[c::6],q[c+3::6])])
        o[y//2*(n//2):(y//2+1)*(n//2)]=r
    return o
WIDTH={64:3,32:2,16:2,8:1};LINE,EDGE=(176,172,164),(40,32,24)
def roads(b,w,h,paths,px,left,top):
    "Draws the roads into the picture b: a light line with a soft dark edge, as wide at every size"
    k=px/8192;half_=WIDTH[px]/2;reach=half_+1.5;on={}
    for p in paths:
        q=[((x-left)*k-.5,(top-y)*k-.5) for x,y in p]
        for (x0,y0),(x1,y1) in zip(q,q[1:]):
            dx,dy=x1-x0,y1-y0;ll=dx*dx+dy*dy
            for y in range(max(0,math.ceil(min(y0,y1)-reach)),min(h-1,math.floor(max(y0,y1)+reach))+1):
                for x in range(max(0,math.ceil(min(x0,x1)-reach)),min(w-1,math.floor(max(x0,x1)+reach))+1):
                    t=min(1,max(0,((x-x0)*dx+(y-y0)*dy)/ll)) if ll else 0;u=x-x0-t*dx;v=y-y0-t*dy;d=u*u+v*v;i=y*w+x
                    if d<reach*reach and d<on.get(i,99):on[i]=d
    for i,d in on.items():
        d=math.sqrt(d);a=int(256*min(1,max(0,half_+.5-d)));e=int(90*min(1,max(0,reach-d)));i*=3
        for c in range(3):b[i+c]=(((b[i+c]*(256-e)+EDGE[c]*e)>>8)*(256-a)+LINE[c]*a)>>8
def png(w,h,raw):
    "An uncompressed PNG. raw: rows of red, green, blue, each with a 0 in front"
    part=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d));z=bytearray(b'\x78\x01')
    for p in range(0,len(raw),65535):q=raw[p:p+65535];z+=struct.pack('<BHH',p+65535>=len(raw),len(q),len(q)^0xffff)+q
    return b'\x89PNG\r\n\x1a\n'+part(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+part(b'IDAT',bytes(z)+struct.pack('>I',zlib.adler32(raw)))+part(b'IEND',b'')
def tiles(b,w,h,px,folder):
    "Cuts the picture into squares of 512 pixels; leaves out those with nothing on them"
    night=bytes(VOID);done=[]
    for r in range(-(-h//TILE)):
        for c in range(-(-w//TILE)):
            n=min(TILE,w-c*TILE);rows=[bytes(b[3*(y*w+c*TILE):3*(y*w+c*TILE+n)]) for y in range(r*TILE,min(h,(r+1)*TILE))]
            if all(x==night*n for x in rows):continue
            rows=[x+night*(TILE-n) for x in rows]+[night*TILE]*(TILE-len(rows))
            open('%s/t%d_%d_%d.png'%(folder,px,c,r),'wb').write(png(TILE,TILE,b'\0'+b'\0'.join(rows)));done.append((c,r))
    return done
# --- the world
def dist(a,b):x,y=a[0]-b[0],a[1]-b[1];return math.sqrt(x*x+y*y)
mean=lambda l:math.fsum(l)/len(l)
MARKER_CITY,MARKER_SETTLEMENT,MARKER_GATE=3,9,11;TAM=0x3c
PALACE,UNIVERSITY,PRISON,ANVIL_CASTLE=0x2c10f,0x2c107,0x2c10e,0x38d48 # the last one is called "City of Anvil" too
PALACE_R,RING_R=4500,10300 # the Imperial City is a hexagon: from its middle to the inner and the outer wall
WILD=re.compile(r'\b(cave|cavern|caverns|mine|sewers?)\b',re.I);OUTSIDE={'Castle Skingrad'};SKIP={'A Strange Door'} # near a city but not within its walls; the door of a quest that is not in the mod
FOREST=re.compile(r'(^|/)f/[^/]*(tree|palm|cypress|pine)',re.I)
R3=.8660254037844386;SIDES=((1,0),(.5,R3),(-.5,R3),(-1,0),(-.5,-R3),(.5,-R3));ROUND=((1,0),(R3,.5),(.5,R3),(0,1),(-.5,R3),(-R3,.5),(-1,0),(-R3,-.5),(-.5,-R3),(0,-1),(.5,-R3),(R3,-.5))
def side(dx,dy):return max(range(6),key=lambda k:dx*SIDES[k][0]+dy*SIDES[k][1]) # 0 is east, then against the clock
key=lambda s:re.sub('[^a-z]','',s.lower())
class Place:
    def __init__(s,name,x,y,kind,town=False,arrive=None,reach=None):s.name,s.x,s.y,s.kind,s.town,s.arrive,s.reach=name,x,y,kind,town,arrive,reach # kind: e entrance, l named place. reach: this close to the middle of a city counts as being there
class Land:
    def __init__(s,fn,cities):
        import tes4;from tes4 import z;s.names={};s.cells={};s.water={};s.land={};s.ltex={};models={};refs=[];s.filled=collections.Counter();s.cellof=None
        for r in tes4.load(fn):
            if r.type=='REFR':
                refs.append(r)
                if r.world==TAM and r.id&0xffffff<0x800000:s.filled[r.cell]+=1 # not the plants we added
            elif r.type=='LAND':
                if r.world==TAM:s.land[r.cell]=r
            elif r.type in('WRLD','CELL','LTEX','STAT','TREE'):
                d=r.d()
                if r.type=='WRLD':s.names[r.id]=z(d.get(b'FULL',b'')) or z(d.get(b'EDID',b''))
                elif r.type=='CELL':
                    if r.world is None:s.cells[r.id]=z(d.get(b'EDID',b'')) or z(d.get(b'FULL',b''))
                    elif r.world==TAM and b'XCLC' in d:
                        if s.cellof is None:s.cellof=r.id
                        s.water[r.id]=(struct.unpack_from('<ii',d[b'XCLC']),struct.unpack('<f',d[b'XCLW'])[0] if b'XCLW' in d else 0.0)
                elif r.type=='LTEX':s.ltex[r.id]=z(d.get(b'ICON',b''))
                else:models[r.id]=z(d.get(b'MODL',b'')).replace('\\','/').lower()
        s.squares={int(w,16):(int(a)+2,int(b)+2,int(c)-2,int(d)-2) for w,a,b,c,d in re.findall(r"\['([0-9a-f]{6})'\]=\{(-?\d+),(-?\d+),(-?\d+),(-?\d+),\s*cell",open(cities,encoding='utf8').read())} # cities.lua has a margin of two
        forest={i for i,m in models.items() if FOREST.search(m)};s.doors={};s.markers=[];s.trees=[];s.north={}
        for r in refs:
            d=r.d();b=struct.unpack('<I',d[b'NAME'])[0];p=struct.unpack('<6f',d[b'DATA'])
            if b in forest and r.world==TAM:s.trees.append(p[:2])
            elif b==3 and r.world is None:s.north[s.cells[r.cell]]=p[5]
            elif b'XTEL' in d:x=struct.unpack('<I6f',d[b'XTEL'][:28]);s.doors[r.id]=(r.world,r.cell,p,x[0],x[1:])
            elif b'XMRK' in d and r.world==TAM:s.markers.append((z(d.get(b'FULL',b'')).strip(),d.get(b'TNAM',b'\0')[0],p,r.id))
        s.grid={g:c for c,(g,_) in s.water.items()};s.h={};s.near=collections.defaultdict(list)
        for t in s.trees:s.near[int(t[0]//512),int(t[1]//512)].append(t)
        mid=lambda w:((s.squares[w][0]+s.squares[w][2]+1)*CELL/2,(s.squares[w][1]+s.squares[w][3]+1)*CELL/2);s.middle=mid(PALACE);s.ring={}
        for w in s.squares:
            if s.imperial(w) and w not in(PALACE,UNIVERSITY,PRISON):s.ring[side(mid(w)[0]-s.middle[0],mid(w)[1]-s.middle[1])]=w
    def imperial(s,w):return s.names[w].startswith('Imperial City')
    def title(s,w):return 'Castle Anvil' if w==ANVIL_CASTLE else s.names[w]
    def city_at(s,x,y):
        "the walled city or district of the Imperial City around a spot, as the number of the land it once was; None in the countryside"
        dx,dy=x-s.middle[0],y-s.middle[1];k=side(dx,dy);out=dx*SIDES[k][0]+dy*SIDES[k][1]
        if out<PALACE_R:return PALACE
        if out<RING_R:return s.ring.get(k)
        size=lambda w:(s.squares[w][2]-s.squares[w][0]+1)*(s.squares[w][3]-s.squares[w][1]+1)
        return min((w for w,a in s.squares.items() if(w in(UNIVERSITY,PRISON) or not s.imperial(w)) and a[0]<=x//CELL<=a[2] and a[1]<=y//CELL<=a[3]),key=size,default=None)
    def belongs(s,name,w):return not WILD.search(name) and s.names[w].split(',')[0].replace('City of ','').lower() in name.lower()
    def height(s,x,y):
        c=s.grid.get((math.floor(x/CELL),math.floor(y/CELL)))
        if c not in s.land:return None
        if c not in s.h:
            b=s.land[c].d().get(b'VHGT');s.h[c]=heights(b) if b and len(b)>=1093 else None
        H=s.h[c]
        if H is None:return None
        fx,fy=x%CELL/128,y%CELL/128;i,j=min(31,int(fx)),min(31,int(fy));u,v=fx-i,fy-j
        return H[j][i]*(1-u)*(1-v)+H[j][i+1]*u*(1-v)+H[j+1][i]*(1-u)*v+H[j+1][i+1]*u*v
    def water_at(s,x,y):c=s.grid.get((math.floor(x/CELL),math.floor(y/CELL)));return s.water[c][1] if c else 0
    def clear(s,x,y):return all(dist((x,y),t)>140 for i in(-1,0,1) for j in(-1,0,1) for t in s.near.get((int(x//512)+i,int(y//512)+j),()))
    def flat(s,x,y):h=[s.height(x+a,y+b) for a,b in((-96,0),(96,0),(0,-96),(0,96))];return None not in h and max(h)-min(h)<140
    def stand(s,pos,near):
        "where to arrive at a map marker: in front of a door close by, else the game's own spot, moved clear of the trees"
        l=[e.arrive for e in near if e.arrive and dist(e.arrive,pos)<1500]
        if l:return min(l,key=lambda a:dist(a,pos))
        for ring in range(0,900,100):
            for c,n in ROUND[:12 if ring else 1]:
                x,y=pos[0]+ring*c,pos[1]+ring*n;g=s.height(x,y)
                if g is not None and s.clear(x,y) and g>s.water_at(x,y)+8 and s.flat(x,y):return x,y,g if ring else max(pos[2],g),pos[5]
        return pos[0],pos[1],max(pos[2],s.height(pos[0],pos[1]) or pos[2]),pos[5]
    def places(s):
        by=collections.defaultdict(list);out=[]
        for w,_,p,dest,_ in s.doors.values():
            b=s.doors.get(dest)
            if w==TAM and b and b[0] is None: # where its inner door lets one out, if that is on this map
                a=b[4] if b[3] in s.doors and s.doors[b[3]][0]==TAM else None;by[s.cells[b[1]]].append((p,a and(a[0],a[1],a[2],a[5])))
        settled={n.lower() for n,k,*_ in s.markers if k in(MARKER_CITY,MARKER_SETTLEMENT)};first=collections.Counter(n.split(',')[0].lower() for n in by if ',' in n)
        for name,doors in sorted(by.items()):
            groups=[]
            for d in doors:
                g=next((g for g in groups if dist(g[0][0],d[0])<CELL),None)
                if g:g.append(d)
                else:groups.append([d])
            p=name.split(',')[0].lower()
            for g in groups:
                x,y=(mean([d[0][i] for d in g]) for i in(0,1));c=s.city_at(x,y);spots=[d[1] for d in g if d[1]]
                out.append(Place(name,x,y,'e',c is not None and s.belongs(name,c) or ',' in name and(first[p]>=5 or p in settled),spots[0] if spots else None))
        doors=list(out);cities=s.cities(doors);s.at={} # marker -> name of the place it stands for
        for name,kind,p,i in s.markers:
            if kind==MARKER_GATE or name in SKIP:continue
            c=next((c for c in cities if key(c.name)==key(name) and dist((c.x,c.y),p)<24000),None) # a city has one marker of its own. Kvatch's stands in the camp far below
            if not c and kind==MARKER_CITY and name not in OUTSIDE and(w:=s.city_at(*p[:2])) and s.belongs(name,w):c=next((c for c in cities if c.name==s.title(w)),None) or Place(name,0,0,'l')
            near=[e for e in doors if dist((e.x,e.y),p)<6000];c=c or next((e for e in near if key(e.name)==key(name)),None)
            if c:s.at[i]=c.name;continue
            s.at[i]=name;out.append(Place(name,p[0],p[1],'l',False,s.stand(p,near)))
        out+=cities;seen={};unique=[]
        for p in out: # one dot for every name
            k=key(p.name),p.kind
            if p.kind=='l' and k in seen and dist((p.x,p.y),(seen[k].x,seen[k].y))<16000:continue
            seen[k]=p;unique.append(p)
        s.towns={c.name for c in cities};return unique
    def cities(s,doors):
        "one place for each city: in the middle of its buildings, arriving at one of its gates"
        g=collections.defaultdict(set);out=[]
        for w in s.squares:g[s.title(w)].add(w) # Kvatch used to be three lands
        ways=[(d[2],d[4]) for d in s.doors.values() if d[0]==TAM and d[3] in s.doors and s.doors[d[3]][0]==TAM]
        for name,ws in sorted(g.items()):
            w=min(ws);ins=[e for e in doors if s.city_at(e.x,e.y) in ws and s.belongs(e.name,w)]
            if not ins:continue
            m=mean([e.x for e in ins]),mean([e.y for e in ins]);far=lambda p:dist(p,m)
            spots=[(a[0],a[1],a[2],a[5]) for p,a in ways if s.city_at(*a[:2]) in ws and(s.city_at(*p[:2]) not in ws or far(p)>far(a))] # doors through the wall, else the markers at the gates, else a building
            if not spots:
                l=[(n,(p[0],p[1],p[2],p[5])) for n,k,p,_ in s.markers if k==MARKER_CITY and s.city_at(*p[:2]) in ws and s.belongs(n,w) and s.clear(*p[:2])]
                spots=[p for n,p in l if 'castle' not in n.lower()] or [p for _,p in l]
            spots=spots or [e.arrive for e in ins if e.arrive]
            if not spots:continue
            spots=[a for a in spots if math.sin(a[3])*(m[0]-a[0])+math.cos(a[3])*(m[1]-a[1])>0] or spots;a=min(spots,key=far);out.append(Place(name,*m,'l',False,a,round(far(a))+300)) # rather one that looks into the city
        return out
    def ways_out(s):
        ex,into=collections.defaultdict(list),collections.defaultdict(list)
        for w,c,p,dest,a in s.doors.values():
            if w is not None or dest not in s.doors:continue
            dw,dc=s.doors[dest][:2];me=s.cells[c].lower()
            if dw==TAM:ex[me].append((round(p[0]),round(p[1]),round(a[0]),round(a[1]),1))
            elif dw is None and dc!=c:into[s.cells[dc].lower()].append((me,p))
        route,now,done={},list(ex),set(ex)
        while now:
            later=[]
            for b in now:
                for a,p in into.get(b,()):
                    if a not in done:done.add(a);route[a]=(round(p[0]),round(p[1]),b);later.append(a)
            now=later
        return ex,route
def dds(b):
    "the mean colour of a compressed picture, from one of its small copies"
    h,w=struct.unpack_from('<II',b,12);n=struct.unpack_from('<I',b,28)[0];f=b[84:88];size={b'DXT1':8,b'DXT3':16,b'DXT5':16}[f];p=128
    while n>1 and min(w,h)>16:p+=max(1,w+3>>2)*max(1,h+3>>2)*size;w>>=1;h>>=1;n-=1
    t=[0,0,0];k=max(1,w>>2)*max(1,h>>2)
    for i in range(k):
        a,c,bits=struct.unpack_from('<HHI',b,p+i*size+size-8);u,v=(((x>>11)*527+23>>6,(x>>5&63)*259+33>>6,(x&31)*527+23>>6) for x in(a,c));full=a>c or size==16
        for _ in range(16):
            q=bits&3;bits>>=2
            for j in range(3):t[j]+=6*(u[j] if q==0 else v[j] if q==1 else (2*u[j]+v[j])/3 if full and q==2 else (u[j]+2*v[j])/3 if full else (u[j]+v[j])/2 if q==2 else 0)
    return [x/(96*k) for x in t]
def tone(c):
    "softer and a little paler, as on the map of Morrowind: dark soil becomes lighter, light soil stays"
    l=(c[0]+c[1]+c[2])/3+.001;t=l/95;e=1-1/(1+t+t*t/2+t*t*t/6+t*t*t*t/24+t*t*t*t*t/120);n=225*e;return [min(255,max(0,n+(x*n/l-n)*.72)) for x in c]
def main():
    import config,obnif,shutil
    from concurrent.futures import ProcessPoolExecutor
    t0=time.time();B=config.BUILD;s=Land(B+'/CyrodiilWorld.esm',B+'/scripts/cyrodiil/cities.lua');P=s.places();print('read and placed %.0f s'%(time.time()-t0))
    g=[s.water[c][0] for c in s.land];x0,x1,y0,y1=min(x for x,_ in g)//2-1,max(x for x,_ in g)//2+1,min(y for _,y in g)//2-1,max(y for _,y in g)//2+1;cols,rows=x1-x0+1,y1-y0+1 # in squares of 8192, the unit of NGLA's maps
    left,top=2*x0,2*y1+1;nc,nr=2*cols,2*rows
    arc=obnif.Bsa(config.need(config.OBLIVION,'Oblivion - Textures - Compressed.bsa'));colour={}
    for i,f in [*s.ltex.items(),(0,'')]:
        f='textures\\landscape\\'+(f or 'terrainhddirt01.dds').lower().replace('/','\\')
        if f not in arc.ix:print('no picture of the soil',f)
        colour[i]=pack([int(x+.5) for x in tone(dds(arc.read(f)) if f in arc.ix else (120,110,90))])
    # beyond the border the land is bare and half painted: how far a square is from where Oblivion has put things
    full=[[0]*nc for _ in range(nr)];cell={}
    for c,r in s.land.items():
        (x,y),w=s.water[c];full[top-y][x-left]=(1<<20)*(s.filled[c]>=6);b=[(t,d) for t,d in __import__('tes4').subs(r.data()) if t in(b'VHGT',b'VCLR',b'BTXT',b'ATXT',b'VTXT')]
        h=next((d for t,d in b if t==b'VHGT' and len(d)>=1093),None)
        if h:cell[top-y,x-left]=(h,round(w),[e for e in b if e[0]!=b'VHGT'])
    full=blur(full,(1,1,1));bare=[[int(200*(1-min(1,max(0,(v/(1<<20)-.18)/.34)))) for v in r] for r in full]
    trees=collections.defaultdict(list)
    for x,y in s.trees:
        i,j=int((x-left*CELL)//STEP),int(((top+1)*CELL-y)//STEP)
        if 0<=i<nc*PX and 0<=j<nr*PX:trees[j//PX].append((i,j))
    def jobs():
        for a in range(0,nr,STRIP):
            o=a-MARGIN;span=range(o,a+STRIP+MARGIN)
            yield a*PX,nc,{(r-o,c):cell[r,c] for r in span for c in range(nc) if(r,c) in cell},[(x,y-o*PX) for r in span for x,y in trees.get(r,())],bare,colour,colour[0]
    n=min(8,max(1,(os.cpu_count() or 2)-1));n=int(os.environ.get('CYRODIIL_CORES') or n)
    if n==1:parts=[strip(j) for j in jobs()]
    else:
        with ProcessPoolExecutor(n) as ex:parts=list(ex.map(strip,jobs()))
    W,H=nc*PX,nr*PX;img=bytearray(b''.join(parts)[:3*W*H]);print('painted %d x %d by %d at a time, %.0f s'%(W,H,n,time.time()-t0))
    t=open(config.DATA+'/roads.txt').read().split('\n');k=int(t[1].split()[1]);node=[tuple(map(int,l.split()[:2])) for l in t[2:2+k]];paths=[]
    for l in t[3+k:]:
        if '|' in l:
            a,pts=l.split('|');a=a.split();v=list(map(int,pts.split()));paths.append([node[int(a[0])-1],*zip(v[::3],v[1::3]),node[int(a[1])-1]])
    d=B+'/textures/NGLA/map_cyrodiil';shutil.rmtree(d,ignore_errors=True);os.makedirs(d);lev=[];w,h=W,H
    for px in LEVELS:
        if px<64:img=half(img,w,h);w//=2;h//=2
        b=bytearray(img);roads(b,w,h,paths,px,left*CELL,(top+1)*CELL);lev.append((px,tiles(b,w,h,px,d)))
    q=lambda x:'"'+x.replace('\\','\\\\').replace('"','\\"')+'"';o=B+'/scripts/NGLA/lands/cyrodiil';os.makedirs(o,exist_ok=True);warn='-- generated by tools/build_map.py from your own Oblivion. Do not publish.\n'
    def line(p):
        t='n=%s, x=%d, y=%d, k="%s"'%(q(p.name),round(p.x),round(p.y),p.kind)+', t=true'*bool(p.town)+(', r=%d'%p.reach if p.reach else '')
        return '{'+t+(', a={%.1f,%.1f,%.1f,%.3f}'%(p.arrive[0],p.arrive[1],p.arrive[2]+5,p.arrive[3]) if p.arrive else '')+'},\n'
    with open(o+'/data.lua','w',encoding='utf8',newline='\n') as f:
        f.write(warn+'return{key="cyrodiil",title="Cyrodiil",master="CyrodiilWorld.esm",tileDir="textures/NGLA/map_cyrodiil/",\nminCellX=%d,maxCellY=%d,cols=%d,rows=%d,pxPerCell=32,tileSize=%d,mapWidth=%d,mapHeight=%d,oceanColor={%s},\n'%(x0,y1,cols,rows,TILE,cols*32,rows*32,','.join('%.3f'%(v/255) for v in VOID)))
        f.write('-- pictures: t<pixels per 8192 units>_<column>_<row>.png, the finest first\nlevels={\n'+''.join('{px=%d,tiles={%s}},\n'%(px,','.join('{%d,%d}'%t for t in l)) for px,l in lev)+'},\nworlds={{id=0x00003c,cell=0x%06x,name="Cyrodiil"}},gates={},\n'%s.cellof)
        f.write('-- n name, x y where, k e=entrance l=named place, t in a town, r size of a city, a where fast travel leads (x, y, z, direction)\nlocations={\n'+''.join(map(line,P))+'}}\n')
    ex,route=s.ways_out()
    with open(o+'/interiors.lua','w',encoding='utf8',newline='\n') as f:
        f.write(warn+'-- north: direction of north in a room. exits: door x y, outside x y, 1. route: door x y and the next room on the way out\nreturn{north={\n'+''.join('[%s]=%.4f,\n'%(q(c.lower()),r) for c,r in sorted(s.north.items()) if abs(r)>1e-4))
        f.write('},exits={\n'+''.join('[%s]={%s},\n'%(q(c),','.join('{%d,%d,%d,%d,%d}'%e for e in v)) for c,v in sorted(ex.items()))+'},route={\n'+''.join('[%s]={%d,%d,%s},\n'%(q(c),x,y,q(b)) for c,(x,y,b) in sorted(route.items()))+'}}\n')
    old={'%06x'%i:n for i,n in s.at.items()} # the old map had the cities by name
    for n in s.towns:old.setdefault(re.sub('^City of |,.*','',n),n)
    old['Imperial City']=s.title(PALACE) if s.title(PALACE) in s.towns else next(n for n in sorted(s.towns) if n.startswith('Imperial City'))
    with open(B+'/scripts/cyrodiil/map_places.lua','w',encoding='utf8',newline='\n') as f:f.write("-- generated by tools/build_map.py: Oblivion's map markers, and the places of the map they stand for\nreturn{\n"+''.join('[%s]=%s,\n'%(q(i),q(n)) for i,n in sorted(old.items()))+'}\n')
    json.dump(hashlib.sha1('\n'.join(n+' '+hashlib.sha1(open(d+'/'+n,'rb').read()).hexdigest() for n in sorted(os.listdir(d))).encode()).hexdigest(),open(config.WORK+'/map.json','w'))
    if os.path.exists(B+'/scripts/cyrodiil/map_data.lua'):os.remove(B+'/scripts/cyrodiil/map_data.lua') # of the paper map, up to 0.7.7
    k=collections.Counter('town' if p.town else p.kind for p in P);print('places',len(P),dict(k),'with a landing',sum(bool(p.arrive) for p in P),'tiles',[(px,len(l)) for px,l in lev],'rooms with a way out',len(ex),len(route),'roads',len(paths));print('done in %.0f s'%(time.time()-t0))
if __name__=='__main__':main()
