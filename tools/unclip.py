"""Which plants run through something that was built? Takes the drawn triangles of every plant and of every building piece, wall, sign or piece of furniture near it and looks
where they cross. The planting itself (collide.py) only compares samples and lets a few leaves through; this is exact, but too slow for the build. Developer tool:
  python unclip.py ../Cyrodiil/CyrodiilWorld.esm        lists what clips in a finished world
  python unclip.py ../Cyrodiil/CyrodiilWorld.esm -fix   also finds a cure for each and adds it to data/unclip.json, which build_trees.py reads
Cures, in this order: turn the plant, make it a little smaller, put a slimmer one from the neighbourhood in its place, leave it out. The user likes Bruma as it is: there, too, turning comes first.
Number and spot of a plant never change. If the planting itself changes, the build says so in work/build.log: empty data/unclip.json, build, run this again, build again."""
import collections,json,math,os,re,struct,sys,time
from multiprocessing import Pool
import collide,config,obnif,plantnif
CELL=96;TIP=SEEN=1 # units: whatever reaches further into a wall is cured, until nothing does (user, 25 December: no clipping left)
NOT=re.compile(r'rocks|plants|landscape|trees|effects|marker|fire|creatures|oblivion|water|fx|sky|clutter\\(books|sack)|.*(collisionbox|blacksap|blackwood(sap|pump))') # nature, and what is not drawn. The mouths of caves count as built; the pipes of the Blackwood Company are meant to go into their tree
_b=None;_M={};_P={}
def building(m):
    "Triangles of a model by cubes of its own space, and its box."
    global _b
    if m not in _M:
        _b=_b or obnif.Bsa();b=_b.get(m);G=collections.defaultdict(list);P=[];R3=(0,1,2)
        for v,t in (obnif.tris(b)[0] or ()) if b else ():
            P+=v
            for i,j,k in t:
                a,b_,c=v[i],v[j],v[k];u=[b_[x]-a[x] for x in R3];w=[c[x]-a[x] for x in R3];n=(u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]);l=math.sqrt(sum(x*x for x in n))
                if l<1e-6:continue
                n=tuple(x/l for x in n);uu,uv,vv=(sum(p[x]*q[x] for x in R3) for p,q in((u,u),(u,w),(w,w)));dd=uu*vv-uv*uv
                if dd<1e-9:continue
                T=(a,u,w,n,uu,uv,vv,dd);r=[range(int(min(a[x],b_[x],c[x])//CELL),int(max(a[x],b_[x],c[x])//CELL)+1) for x in R3];e=CELL*.5*sum(map(abs,n))+1
                for x in r[0]:
                    for y in r[1]:
                        for z in r[2]:
                            if abs(n[0]*((x+.5)*CELL-a[0])+n[1]*((y+.5)*CELL-a[1])+n[2]*((z+.5)*CELL-a[2]))<=e:G[x,y,z].append(T)
        _M[m]=(dict(G),[min(p[k] for p in P) for k in R3],[max(p[k] for p in P) for k in R3]) if P else None
    return _M[m]
def plant(m):
    "(points, edges with the part they belong to, points of each part, reach, bottom, top). A part is what hangs together: one frond, the trunk."
    if m not in _P:
        S=plantnif.triangles(m)
        if not S:raise SystemExit('cannot be read: '+m)
        V={};pts=[];up=[];E=set()
        def f(i):
            while up[i]!=i:up[i]=up[up[i]];i=up[i]
            return i
        for P,tr in S:
            ix=[]
            for p in P:
                k=tuple(round(x,1) for x in p)
                if k not in V:V[k]=len(pts);pts.append(p);up.append(V[k])
                ix.append(V[k])
            for t in tr:
                a,b,c=(ix[i] for i in t)
                for u,w in((a,b),(b,c),(a,c)):
                    if u!=w:E.add((min(u,w),max(u,w)));up[f(u)]=f(w)
        part=collections.defaultdict(list)
        for i in range(len(pts)):part[f(i)].append(i)
        _P[m]=pts,[(a,b,f(a)) for a,b in sorted(E)],dict(part),max(math.hypot(p[0],p[1]) for p in pts),min(p[2] for p in pts),max(p[2] for p in pts)
    return _P[m]
def depth(m,p,s,near,grass=False,limit=1e9):
    """How far a part of the plant reaches through a wall, at worst (0 = clear), and through which model; stops looking once over the limit. What happens near the foot does
    not count: roots go into paving, planters and steps."""
    pts,E,part,_,lo,_=plant(m);c0,s0=math.cos(p[5]),math.sin(p[5]);worst=0,None
    if p[3] or p[4]:R=collide.rot(*p[3:]);W=[tuple(sum(R[a][k]*v[k] for k in(0,1,2))*s+p[a] for a in(0,1,2)) for v in pts]
    else:W=[(p[0]+s*(c0*v[0]+s0*v[1]),p[1]+s*(c0*v[1]-s0*v[0]),p[2]+s*v[2]) for v in pts]
    foot=p[2]+lo*s
    for _,bm,o,bs in near:
        g=building(bm)
        if not g:continue
        G,L,H=g;M=collide.rot(*o[3:]);(a0,a1,a2),(b0,b1,b2),(c_0,c1,c2)=M;ox,oy,oz=o[:3]
        X=[((a0*(a-ox)+b0*(b-oy)+c_0*(c-oz))/bs,(a1*(a-ox)+b1*(b-oy)+c1*(c-oz))/bs,(a2*(a-ox)+b2*(b-oy)+c2*(c-oz))/bs) for a,b,c in W]
        if any(max(x[k] for x in X)<L[k] or min(x[k] for x in X)>H[k] for k in(0,1,2)):continue
        done=set()
        for a,b,c in E:
            A,B=X[a],X[b]
            if (A[0]<L[0] and B[0]<L[0]) or (A[0]>H[0] and B[0]>H[0]) or (A[1]<L[1] and B[1]<L[1]) or (A[1]>H[1] and B[1]>H[1]) or (A[2]<L[2] and B[2]<L[2]) or (A[2]>H[2] and B[2]>H[2]):continue
            D=(B[0]-A[0],B[1]-A[1],B[2]-A[2]);seen=set();r=[range(int(min(A[k],B[k])//CELL),int(max(A[k],B[k])//CELL)+1) for k in(0,1,2)]
            for i in r[0]:
                for j in r[1]:
                    for l in r[2]:
                        for T in G.get((i,j,l),()):
                            if id(T) in seen:continue
                            seen.add(id(T));O,u,w,n,uu,uv,vv,dd=T;dn=D[0]*n[0]+D[1]*n[1]+D[2]*n[2]
                            if abs(dn)<1e-6 or (c,id(T)) in done:continue
                            t=((O[0]-A[0])*n[0]+(O[1]-A[1])*n[1]+(O[2]-A[2])*n[2])/dn
                            if not 0<=t<=1:continue
                            h=(A[0]+D[0]*t-O[0],A[1]+D[1]*t-O[1],A[2]+D[2]*t-O[2]);hu=h[0]*u[0]+h[1]*u[1]+h[2]*u[2];hv=h[0]*w[0]+h[1]*w[1]+h[2]*w[2];e=(vv*hu-uv*hv)/dd;f=(uu*hv-uv*hu)/dd
                            if e<0 or f<0 or e+f>1:continue
                            z=W[a][2]+(W[b][2]-W[a][2])*t-foot;flat=abs(n[0]*c_0+n[1]*c1+n[2]*c2)>.6
                            if (z<10 or flat) if grass else z<(100 if flat else 40):continue
                            done.add((c,id(T)));q=[(X[k][0]-O[0])*n[0]+(X[k][1]-O[1])*n[1]+(X[k][2]-O[2])*n[2] for k in part[c]];q=min(max(q),-min(q))*bs
                            if q>worst[0]:
                                worst=q,bm
                                if q>limit:return worst
    return worst
def look(js):return [(j[0],*depth(*j[1:])) for j in js]
def cure(job):
    "(number, cure or None for leaving it out, how)"
    i,m,p,s,near,name,lift,others=job;full=2*math.pi;turn=lambda n:sorted((full*k/n for k in range(1,n)),key=lambda a:min(a,full-a))
    at=lambda m2,s2,a:((m2,(p[0],p[1],p[2]-lift[name[m]]*s+lift[name[m2]]*s2,0,0,(p[5]+a)%full),s2,near))
    pack=lambda m2,s2,a:[name[m2],round((p[5]+a)%full,4),round(s2,3)]
    for q,n in((1,24),(.9,12),(.8,12)):
        for a in turn(n) if q==1 else (0,*turn(n)):
            if depth(*at(m,s*q,a),limit=TIP)[0]<=TIP:return i,pack(m,s*q,a),'turned' if q==1 else 'made smaller'
    for m2,s2 in others:
        for a in(0,*turn(8)):
            if depth(*at(m2,s2,a),limit=TIP)[0]<=TIP:return i,pack(m2,s2,a),'replaced by a neighbour'
    return i,None,'left out'
if __name__=='__main__':
    import tes4;from tes4 import z;t0=time.time();FIX='-fix' in sys.argv
    R=tes4.load(sys.argv[1]);B={r.id:r for r in R};WN={r.id:z(r.d()[b'EDID']) for r in R if r.type=='WRLD'};LIFT=json.load(open(config.DATA+'/treelift.json'))
    M={i:z(r.d().get(b'MODL',b'')).lower() for i,r in B.items() if r.type in('STAT','DOOR','ACTI','FURN','CONT','LIGH')};E={i:z(B[i].d().get(b'EDID',b'')) for i in M};P=[];built=[]
    ours={i for i,e in E.items() if e.startswith('PCT_')};planted={r.world or r.cell for r in R if r.type=='REFR' and struct.unpack('<I',r.d()[b'NAME'])[0] in ours};WN.update({i:z(B[i].d().get(b'EDID',b'')) for i in planted if i not in WN}) # rooms count as worlds of their own
    for r in R:
        if r.type!='REFR' or (w:=r.world or r.cell) not in planted:continue
        d=r.d();n=struct.unpack('<I',d[b'NAME'])[0];m=M.get(n)
        if not m:continue
        p=struct.unpack('<6f',d[b'DATA']);s=struct.unpack('<f',d[b'XSCL'])[0] if b'XSCL' in d else 1.
        if E[n].startswith('PCT_'):P.append((r.id,w,m,p,s,r.id>=0xD00000,E[n][4:]))
        elif not NOT.match(m):built.append((r.id,w,m,p,s))
    G=collections.defaultdict(list);D=collide.voxels([]);_b=obnif.Bsa()
    for i,w,m,p,s in built:
        if D.get(m):lo,hi=D[m][1:]
        elif g:=building(m):lo,hi=g[1:]
        else:continue # only an effect
        A=collide.rot(*p[3:]);c=[[sum(A[a][k]*q[k] for k in range(3))*s+p[a] for a in range(3)] for q in((x,y,h) for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for h in(lo[2],hi[2]))];L,H=([f(q[a] for q in c) for a in range(3)] for f in(min,max))
        for a in range(int(L[0]//1024),int(H[0]//1024)+1):
            for b in range(int(L[1]//1024),int(H[1]//1024)+1):G[w,a,b].append((L,H,(i,m,p,s)))
    J=[];around=collections.defaultdict(list);info={}
    for i,w,m,p,s,grass,e in sorted(P,key=lambda o:(o[1],int(o[3][0]//4096),int(o[3][1]//4096),o[0])):
        _,_,_,r,lo,hi=plant(m);r*=s;N={}
        if p[3] or p[4]:r=max(r,hi*s)
        for a in range(int((p[0]-r)//1024),int((p[0]+r)//1024)+1):
            for b in range(int((p[1]-r)//1024),int((p[1]+r)//1024)+1):
                for L,H,x in G.get((w,a,b),()):
                    if L[0]<p[0]+r and H[0]>p[0]-r and L[1]<p[1]+r and H[1]>p[1]-r and L[2]<p[2]+max(hi*s,r*grass) and H[2]>p[2]+lo*s-20:N[x[0]]=x
        if N:J.append((i,m,p,s,list(N.values()),grass));info[i]=w,e
        if not grass:around[w,int(p[0]//4096),int(p[1]//4096)].append((i,m,p,s,r))
    print('plants',len(P),'of them near something built',len(J),'%.0f s'%(time.time()-t0),flush=True);name={o[2]:o[6] for o in P}
    pool=Pool(max(1,min(9,(os.cpu_count() or 2)-2)));bad={i:(q,b) for l in pool.imap_unordered(look,[J[k:k+50] for k in range(0,len(J),50)]) for i,q,b in l if q>=SEEN}
    print('through something built',len(bad),'%.0f s'%(time.time()-t0),dict(collections.Counter(WN[info[i][0]] for i in bad).most_common()),flush=True);F=[]
    for i,m,p,s,near,grass in J:
        if i not in bad:continue
        if '-l' in sys.argv:print('%06x'%i,WN[info[i][0]],info[i][1],[round(v) for v in p[:3]],'%.2f'%s,'reaches %.0f through'%bad[i][0],bad[i][1])
        if grass:F.append((i,None,'grass left out'));continue
        w,a,b=info[i][0],int(p[0]//4096),int(p[1]//4096);l=[];size=lambda m2,s2:(plant(m2)[5]-plant(m2)[4])*s2
        for j,m2,p2,s2,r2 in sorted((o for x in(-1,0,1) for y in(-1,0,1) for o in around[w,a+x,b+y]),key=lambda o:(math.dist(o[2][:2],p[:2]),o[0])):
            if j not in bad and m2!=m and r2<plant(m)[3]*s*.85 and size(m2,s2)>.3*min(size(m,s),1200) and m2 not in{x[0] for x in l}:l.append((m2,s2))
            if len(l)==6:break
        F.append((i,m,p,s,near,name,LIFT,l))
    if FIX:
        fn=config.DATA+'/unclip.json';old=json.load(open(fn)) if os.path.exists(fn) else {};C=collections.Counter();pos={o[0]:o[3] for o in P}
        for i,c,how in [f for f in F if len(f)==3]+list(pool.imap_unordered(cure,[f for f in F if len(f)>3],4)):
            C[how]+=1
            x=pos[i];old['%06x'%i]=[round(x[0]),round(x[1])]+(c or [])
        with open(fn,'w',newline='\n') as f:f.write('{\n'+',\n'.join('"%s": %s'%(k,json.dumps(v)) for k,v in sorted(old.items()))+'\n}\n')
        print(dict(C),'in the list now',len(old),'%.0f s'%(time.time()-t0))
    pool.close()
