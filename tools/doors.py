"""Which doors stand behind the wall of their own building? Many of Oblivion's houses have a door carved into the wall, with the real one a little behind it. Oblivion
aims at its separate collision shapes, which leave the opening free; OpenMW aims at what is drawn, hits the wall first and offers no way to open the door.
Developer tool: python doors.py looks from the front at every door that leads somewhere and writes data/doors.json, which build_trees.py reads:
  shift   door -> how it moves (x, y, z) to stand just in front of the wall that hides it
  webs    cobwebs that hang across a door. They cannot be walked into but stop the aim just like a wall
With the name of a finished world behind it, the tool only prints what is still covered there: python doors.py ../Cyrodiil/CyrodiilWorld.esm"""
import struct,collections,math,sys,json
from multiprocessing import Pool
import obnif,collide,config
from tes4 import z
FAR=45;AHEAD=lambda gap:round(min(1.5,.4+gap/2),3);N=5 # a wall more than FAR units in front of a door is something else, a porch or a railing. AHEAD: how far in front of the wall the door
# comes to stand; less where the two nearly touch, or it would swallow a notice nailed to it
_b=None;_m={}
def mesh(m):
    "Points and triangles of a model, or None."
    global _b
    if m not in _m:
        _b=_b or obnif.Bsa();d=_b.get(m);g=None
        if d:
            try:g,_=obnif.tris(d)
            except Exception:g=None
        _m[m]=g and ([p for v,_ in g for p in v],[tuple(i+o for i in t) for (v,tr),o in zip(g,offsets(g)) for t in tr])
    return _m[m]
def offsets(g):
    n=0
    for v,_ in g:yield n;n+=len(v)
def bounds(m):
    g=mesh(m)
    return m,g and g[0] and (tuple(min(p[a] for p in g[0]) for a in range(3)),tuple(max(p[a] for p in g[0]) for a in range(3)))
def cross(tri,u,h):
    "Where a line along the depth axis through (u,h) meets a triangle given as three (u,h,depth): the depth, or None."
    (a,b,c),(d,e,f),(g,i,j)=tri;w=(e-i)*(a-g)+(g-d)*(b-i)
    if abs(w)<1e-6:return None
    p=((e-i)*(u-g)+(g-d)*(h-i))/w;q=((i-b)*(u-g)+(a-g)*(h-i))/w;r=1-p-q
    return p*c+q*f+r*j if p>=-1e-6 and q>=-1e-6 and r>=-1e-6 else None
def one(job):
    """(door, for each side looked from: (side, share of the rays that a close wall stops, greatest gap between wall and door)).
    Depth runs from the door towards whoever looks."""
    door,m,(x,y,h,rx,ry,rz),sc,sides,around=job;_,box=bounds(m)
    if not box:return door,None
    lo,hi=box;t=0 if hi[0]-lo[0]<hi[1]-lo[1] else 1;w=1-t # thin axis of the leaf, and the wide one
    if hi[2]-lo[2]<60 or hi[w]-lo[w]<30 or hi[t]-lo[t]>90:return door,None # trap doors, ladders, whole porches
    M=collide.rot(rx,ry,rz);out=[]
    U=[lo[w]+(hi[w]-lo[w])*(k+1)/(N+1) for k in range(N)];H=[lo[2]+(hi[2]-lo[2])*(k+1)/(N+1) for k in range(N)]
    def local(m2,pos,s2): # triangles of another object in the door's own space, as far as they are near its leaf
        g=mesh(m2)
        if not g:return []
        A=collide.rot(*pos[3:]);d=[pos[a]-(x,y,h)[a] for a in range(3)]
        X=[[sum(M[k][i]*A[k][j] for k in range(3))*s2/sc for j in range(3)] for i in range(3)];D=[sum(M[k][i]*d[k] for k in range(3))/sc for i in range(3)]
        lo2,hi2=bounds(m2)[1];mid=[(lo2[i]+hi2[i])/2 for i in range(3)];half=[(hi2[i]-lo2[i])/2 for i in range(3)]
        for i,a0,a1 in((w,lo[w],hi[w]),(2,lo[2],hi[2]),(t,lo[t]-FAR-5,hi[t]+FAR+5)):
            c=sum(X[i][j]*mid[j] for j in range(3))+D[i];e=sum(abs(X[i][j])*half[j] for j in range(3))
            if c-e>a1 or c+e<a0:return []
        P=[tuple(X[i][0]*p[0]+X[i][1]*p[1]+X[i][2]*p[2]+D[i] for i in (w,2,t)) for p in g[0]];r=[]
        for a,b,c in g[1]:
            q=(P[a],P[b],P[c])
            if min(v[0] for v in q)<=hi[w] and max(v[0] for v in q)>=lo[w] and min(v[1] for v in q)<=hi[2] and max(v[1] for v in q)>=lo[2] and min(v[2] for v in q)<=hi[t]+FAR+5 and max(v[2] for v in q)>=lo[t]-FAR-5:r.append(q)
        return r
    g=mesh(m);leaf=[tuple((g[0][i][w],g[0][i][2],g[0][i][t]) for i in q) for q in g[1]];walls=[(q,(m2,i)) for i,m2,pos,s2 in around for q in local(m2,pos,s2)]
    for side in sides:
        n=k=0;gap=0;who=collections.Counter()
        for u in U:
            for v in H:
                a=[side*c for c in (cross(q,u,v) for q in leaf) if c is not None]
                if not a:continue
                front=max(a);n+=1;b=[(side*c-front,m2) for c,m2 in ((cross(q,u,v),m2) for q,m2 in walls) if c is not None];b=[c for c in b if -.02<c[0]<=FAR]
                if b:k+=1;gap=max(gap,max(b)[0]);who[max(b)[1]]+=1
        out.append((side,k/n if n else 0,gap*sc,who.most_common(1)[0][0] if who else ('',0),tuple(side*M[a][t] for a in range(3))))
    return door,(t,out)
G=1024
def covered(R,procs=6):
    """door -> (thin axis, what one() found) for all doors among the records R. Swinging doors are only looked at for cobwebs: they are out of the way once open,
    and nearly all others of that kind are shams."""
    B={r.id:r for r in R};model={r.id:z(r.d().get(b'MODL',b'')).lower() for r in R if r.type in('STAT','DOOR','ACTI','CONT','FURN','LIGH')};refs=collections.defaultdict(list);doors=[];front={}
    for r in R:
        if r.type!='REFR':continue
        d=r.d();i=struct.unpack('<I',d[b'NAME'])[0]
        if b'XTEL' in d:v=struct.unpack_from('<I6f',d[b'XTEL']);front[v[0]]=v[1:4]
        m=model.get(i)
        if not m or m.startswith(('marker','flora','trees','plants')) or 'marker' in m:continue
        e=(r.id,m,struct.unpack('<6f',d[b'DATA']),struct.unpack('<f',d[b'XSCL'])[0] if b'XSCL' in d else 1);refs[r.world or r.cell].append(e)
        if B[i].type=='DOOR':doors.append((r.world or r.cell,e,b'XTEL' in d))
    doors.sort(key=lambda x:(x[0],x[1][2][0]//G,x[1][2][1]//G,x[1][0]))
    places={w for w,_,_ in doors};names=sorted({e[1] for w in places for e in refs[w]});jobs=[]
    with Pool(procs) as pool:
        size=dict(pool.imap_unordered(bounds,names,16));at=collections.defaultdict(list)
        for w,e,tel in doors:at[w,int(e[2][0]//G),int(e[2][1]//G)].append((e,[],tel))
        around={}
        for (w,_,_),l in at.items():
            for e,a,_ in l:around[e[0]]=a
        for w in places:
            for e in refs[w]:
                b=size.get(e[1])
                if not b:continue
                rad=math.sqrt(sum(max(abs(b[0][a]),abs(b[1][a]))**2 for a in range(3)))*e[3]+170;p=e[2]
                for i in range(int((p[0]-rad)//G),int((p[0]+rad)//G)+1):
                    for j in range(int((p[1]-rad)//G),int((p[1]+rad)//G)+1):
                        for f,a,tel in at.get((w,i,j),()):
                            if f[0]!=e[0] and (tel or 'cobweb' in e[1]) and math.dist(f[2][:3],p[:3])<rad:a.append(e)
        for w,e,tel in doors:
            b=size.get(e[1])
            if not b or not around[e[0]]:continue
            sides=(1,-1)
            if e[0] in front: # whoever uses it stands where its other side leads to
                M=collide.rot(*e[2][3:]);t=0 if b[1][0]-b[0][0]<b[1][1]-b[0][1] else 1;s=sum(M[a][t]*(front[e[0]][a]-e[2][a]) for a in range(3));sides=(1 if s>0 else -1,)
            jobs.append((e[0],e[1],e[2],e[3],sides,around[e[0]]))
        return {i:v for i,v in pool.imap_unordered(one,jobs,24) if v},len(doors)
if __name__=='__main__':
    import tes4,hidden,reach;old=len(sys.argv)>1;R=tes4.load(*sys.argv[1:2]);B={r.id:r for r in R}
    if not old:
        HID=hidden.hidden(R);INTS,WORLDS=reach.reach(R,HID)[2:];L=[r for r in R if r.type!='REFR' or r.id not in HID and (r.world in WORLDS or r.cell in INTS)]
    C,n=covered(R if old else L);shift={};webs=set();print('doors',n,'looked at',len(C))
    for i,(_,v) in sorted(C.items()):
        q,gap,(m,k),way=max(x[1:] for x in v);r=B[i];b=B[struct.unpack('<I',r.d()[b'NAME'])[0]].d();me=z(b[b'EDID']);tel=b'XTEL' in r.d();todo=''
        if 'cobweb' in m:
            if q>=.3:webs.add(k);todo='web goes'
        elif q<.5 or not tel:continue
        elif 'ladder' in z(b[b'MODL']).lower():todo='ladder, can be seen between the rungs'
        elif me=='MQ09GhostDoorBase':todo='hidden on purpose'
        elif 'door' in m.split('\\')[-1] and k and B[struct.unpack('<I',B[k].d()[b'NAME'])[0]].type=='DOOR':todo='another door stands in front'
        else:shift['%06x'%i]=[round(c*(gap+AHEAD(gap)),3) for c in way];todo='moves'
        if todo:print('%06x'%i,todo,'%.2f'%q,'%.2f'%gap,m.split('\\')[-1],me,z(B[r.world].d()[b'EDID']) if r.world else z(B[r.cell].d().get(b'EDID',b'')))
    print('to move',len(shift),'webs',len(webs))
    if not old:json.dump({'shift':shift,'webs':['%06x'%w for w in sorted(webs)]},open(config.DATA+'/doors.json','w',newline='\n'),indent=0,sort_keys=True)
