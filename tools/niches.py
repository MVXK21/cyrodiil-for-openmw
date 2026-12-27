"""The doors between the districts of the Imperial City, and three of the gates that lead out of it, stand at the back of deep niches. In Oblivion each side had a land of its own. Side by side the two
niches run through each other: each door stood behind the back of the other niche, where one could neither see nor reach it, or went round in circles. So the niches are made less deep (press, for
build_assets.py), until they end back to back within the wall, and the doors come forward with them (doors, for open_cities.py), and the spots where one arrives, too."""
import math,struct
P='architecture\\imperialcity\\';C,S=.5,math.sqrt(3)/2
# where the door stands in the model, which way it looks, how far the mouth of the niche is before it, how deep the niche is from now on, up to which height it reaches, triangles of its back wall
NICHE={P+'icwall01.nif':((808,-9),(-C,-S),218,34,450),P+'icwall02.nif':((808,9),(-C,S),218,34,450),
 P+'icexteriorwall01.nif':((-978,0),(-1,0),218,143,250),P+'icouterwall01.nif':((-1084,0),(1,0),208,133,250),P+'icouterwall03.nif':((-784,-1281),(C,S),204,129,185)}
NEAR=60 # who arrives closer to a door than this gets stuck in it
STEP=100 # how much farther from the door one arrives: before, that was a step or two before the door, now it would be in the niche
def place(m,x,y):
    "How far before the door, and how far beside it"
    (a,b),(f,g),*_=NICHE[m];x-=a;y-=b;return x*f+y*g,-x*g+y*f
def way(m,s):
    "How far forward something moves that is s before the door"
    _,_,mouth,deep,_=NICHE[m];return (mouth-s)*(1-deep/mouth) if s<mouth else 0
def press(p,b):
    import obnif
    m=p.replace('meshes\\','',1);_,(f,g),mouth,deep,top=NICHE[m];bad=SystemExit(p+' looks different from the model that is known');at=[];was=obnif.tris(b,at)[0];new=bytearray(b);moved=0;back=0
    left=list(range(len(was)));want={}
    for _,_,raw in at:
        n=len(raw)//3;hit=None
        for i in left: # the shape these corners belong to: the same corners, set off by a fixed way
            V=was[i][0]
            if len(V)==n:
                o=[V[0][k]-raw[k] for k in range(3)]
                if all(abs(V[j][k]-raw[3*j+k]-o[k])<.05 for j in range(n) for k in range(3)):hit=i;break
        if hit is None:o=(0,0,0);V=[raw[j:j+3] for j in range(0,3*n,3)] # the simple shape that Oblivion itself walks against
        else:left.remove(hit)
        corners,V=V,[]
        for x,y,h in corners:
            s,t=place(m,x,y);w=way(m,s) if -25<s<mouth and (abs(t)<187 or abs(t)<199 and h<-180) and h<top else 0
            if w and hit is not None:moved+=1;back+=s<-4
            V.append((x+w*f,y+w*g,h))
        if hit is not None:want[hit]=V
        if V==[tuple(v) for v in corners]:continue
        old=struct.pack('<%df'%len(raw),*raw);q=b.find(old)
        if q<0 or b.find(old,q+1)>=0:raise bad
        flat=[v[k]-o[k] for v in V for k in range(3)];new[q:q+len(old)]=struct.pack('<%df'%len(flat),*flat);R=[flat[j:j+3] for j in range(0,len(flat),3)]
        c=[(min(v[k] for v in R)+max(v[k] for v in R))/2 for k in range(3)];e=q+12*n;nuv,hn=struct.unpack_from('<HB',b,e);e+=3+(12*n if hn else 0)+(24*n if hn and nuv&0xf000 else 0)
        struct.pack_into('<4f',new,e,*c,max(math.dist(c,v) for v in R)) # middle and size
    now=obnif.tris(bytes(new))[0]
    if left or back<17 or len(now)!=len(was) or any(a[1]!=c[1] or any(math.dist(x,y)>.05 for x,y in zip(c[0],want[i])) for i,(a,c) in enumerate(zip(was,now))):raise bad
    print('niche made less deep',m.split('\\')[-1],'corners',moved);return bytes(new)
def doors(walls,doors):
    """walls: [(model, (x,y,z,turns))], doors: {number: ((x,y,z,...), number of the other side, where one arrives there)}. Returns {number: way} for the doors, and the same for the spots where one arrives, by the number of the door
    that leads there"""
    go,arrive={},{}
    for m,p in walls:
        if m not in NICHE:continue
        c,s=math.cos(p[5]),math.sin(p[5]);f,g=NICHE[m][1]
        for i,(q,other,_) in doors.items():
            x,y=q[0]-p[0],q[1]-p[1];d,side=place(m,x*c-y*s,x*s+y*c)
            if abs(d)<15 and abs(side)<15:
                if i in go:raise SystemExit('two niches for door %06x'%i)
                w=way(m,d);h=(f*c+g*s,-f*s+g*c);go[i]=(h[0]*w,h[1]*w);arrive[other]=(h[0]*(w+STEP),h[1]*(w+STEP))
    for i,(q,other,_) in doors.items():
        if other in doors and i not in go:
            t=doors[other][2];f,g=-math.cos(q[5]),math.sin(q[5]);d=(t[0]-q[0])*f+(t[1]-q[1])*g
            if 0<d<NEAR:arrive[other]=(f*(NEAR-d),g*(NEAR-d))
    return go,arrive
