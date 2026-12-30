"""Stairs that a tall person cannot use upright. python tests/headroom.py [MOD FOLDER] looks at every sloping path of Oblivion's people indoors and measures the room above it as OpenMW does: the body is a
box 58 wide that rides on the highest step below it. Prints where less than NEED is left, and by how much. The old release shows the stairs of Cheydinhal's Fighters Guild."""
import sys,struct,math,collections,os;sys.path.insert(0,'tools')
import tes4,obnif,collide
from tes4 import z
MOD=sys.argv[1] if len(sys.argv)>1 else 'Cyrodiil';NEED=143;H=29;G=64
def cellwork(a):
    name,refs,edges=a;TR=collections.defaultdict(list);bad=[]
    P=[p for e in edges for p in e];box=[f(p[k] for p in P)+s for k in(0,1) for f,s in((min,-60),(max,60))]
    for m,x,s in refs:
        t=tris(m)
        if not t:continue
        M=collide.rot(*x[3:])
        for V,F in t:
            W=[tuple(sum(M[k][j]*v[j]*s for j in range(3))+x[k] for k in range(3)) for v in V]
            for f in F:
                q=[W[i] for i in f];x0,x1=min(p[0] for p in q),max(p[0] for p in q);y0,y1=min(p[1] for p in q),max(p[1] for p in q)
                if x1<box[0] or x0>box[1] or y1<box[2] or y0>box[3]:continue
                for i in range(int(max(x0,box[0])//G),int(min(x1,box[1])//G)+1):
                    for j in range(int(max(y0,box[2])//G),int(min(y1,box[3])//G)+1):TR[i,j].append(q)
    memo={}
    def column(x,y):
        k=(round(x/6),round(y/6))
        if k not in memo:
            x,y=k[0]*6+.13,k[1]*6+.17;o=[]
            for a,b,c in TR.get((int(x//G),int(y//G)),()):
                d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
                if abs(d)<1e-6:continue
                u=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/d;v=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/d
                if u>=0 and v>=0 and u+v<=1:o.append(a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]))
            memo[k]=sorted(o)
        return memo[k]
    for a,b in edges:
        l=math.dist(a[:2],b[:2]);n=max(2,int(l/12));worst=None
        for i in range(n+1):
            f=i/n;x,y,q=(a[k]+(b[k]-a[k])*f for k in range(3));C=[column(x+u,y+v) for u in(-H,0,H) for v in(-H,0,H)]
            mid=[h for h in C[4] if h<q+60]
            if not mid:continue
            base=mid[-1];feet=max([h for c in C for h in c if base-5<h<base+50]+[base]);roof=min([h for c in C for h in c if h>feet+36]+[9e9])
            if roof-feet<NEED and(worst is None or roof-feet<worst[0]):worst=(roof-feet,(round(x),round(y),round(feet)))
        if worst:bad.append(worst)
    return name,len(edges),sorted(bad)
BSA=None;T={}
def tris(m):
    global BSA
    if m not in T:
        fn=MOD+'/meshes/'+m.replace('\\','/');b=open(fn,'rb').read() if os.path.exists(fn) else None
        try:T[m]=obnif.tris(b)[0] or [] if b and b[:20]==b'Gamebryo File Format' else []
        except Exception:T[m]=[]
    return T[m]
if __name__=='__main__':
    from multiprocessing import Pool
    R=tes4.load(MOD+'/CyrodiilWorld.esm');B={r.id:r for r in R if r.world is None and r.cell is None and r.type in('STAT','DOOR','ACTI','FURN','CONT')};mod={i:z(r.d().get(b'MODL',b'')).lower().replace('/','\\') for i,r in B.items()}
    C={r.id:r for r in R if r.type=='CELL' and r.world is None};refs=collections.defaultdict(list);jobs=[]
    for r in R:
        if r.type=='REFR' and r.world is None and r.cell in C:
            d=r.d();n=struct.unpack('<I',d[b'NAME'])[0]
            if n in B and B[n].type in('STAT','FURN','CONT') and mod[n]:refs[r.cell].append((mod[n],struct.unpack('<6f',d[b'DATA']),struct.unpack('<f',d[b'XSCL'])[0] if b'XSCL' in d else 1))
    for r in tes4.load():
        if r.type=='PGRD' and r.cell in refs:
            d=r.d();p=d.get(b'PGRP',b'');P=[struct.unpack_from('<3fB',p,o) for o in range(0,len(p)-15,16)];c=struct.unpack('<%dh'%(len(d.get(b'PGRR',b''))//2),d.get(b'PGRR',b''));k=0;E=set()
            for i,q in enumerate(P):
                for j in c[k:k+q[3]]:
                    if 0<=j<len(P) and abs(P[j][2]-q[2])>40 and math.dist(P[j][:2],q[:2])>30:E.add((min(i,j),max(i,j)))
                k+=q[3]
            if E:jobs.append(((z(C[r.cell].d().get(b'FULL',b'')) or '?')+' %06x'%r.cell,refs[r.cell],[(P[i][:3],P[j][:3]) for i,j in sorted(E)]))
    jobs.sort(key=lambda j:-len(j[1]));n=0
    with Pool(6) as p:
        for name,e,bad in p.imap_unordered(cellwork,jobs):
            n+=e
            if bad:print(name,'|',len(bad),'of',e,'| least',[(round(a),q) for a,q in bad[:4]])
    print('rooms',len(jobs),'sloping paths',n)
