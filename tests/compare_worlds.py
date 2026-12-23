# Run from tools/: what changed between a backup world and the current one, per world. Edit the first path.
import sys;sys.path.insert(0,'.')
import tes4,struct,collections,hashlib
from tes4 import z
D=lambda f:tes4.load(f)
O=D('../backup/before_v8/CyrodiilWorld.esm');N=D('../Cyrodiil/CyrodiilWorld.esm')
o={r.id:r for r in O};n={r.id:r for r in N};assert len(n)==len(N),'duplicate ids'
W={r.id:z(r.d()[b'EDID']) for r in O if r.type=='WRLD'}
c=collections.Counter()
for i in o.keys()|n.keys():
    a,b=o.get(i),n.get(i)
    if i>=0x800000:continue
    if a and b and a.raw==b.raw and (a.world,a.cell)==(b.world,b.cell):continue
    r=a or b;c[r.type,W.get(r.world,r.world) if r.type!='CELL' else 'any','gone' if not b else 'new' if not a else 'changed']+=1
for k,v in sorted(c.items(),key=str):print(k,v)
def pos(R,ids):
    s={r.id:z(r.d().get(b'MODL',b'')) for r in R if r.type=='STAT'};out=collections.defaultdict(set)
    for r in R:
        if r.type=='REFR' and 0x800000<=r.id<0x1000000:d=r.d();out[W.get(r.world)].add((s[struct.unpack('<I',d[b'NAME'])[0]],d[b'DATA'],d.get(b'XSCL')))
    return out
a,b=pos(O,o),pos(N,n)
for w in a:
    G=lambda q:{x for x in q if 'grass' in x[0].lower()}
    print(w,len(a[w]),'removed',len(a[w]-b[w]),'added',len(b[w]-a[w]),'| grass removed',len(G(a[w])-G(b[w])),'added',len(G(b[w])-G(a[w])))
for r in N:
    if r.type=='CELL':
        d=r.d();e=z(d.get(b'EDID',b''))
        if e in('Bruma','Leyawiin') or 'Holding' in e:print(e,W.get(r.world),d.get(b'FULL'),struct.unpack_from('<ii',d.get(b'XCLC',b'\0'*8)))
M={}
for K,R in(('o',O),('n',N)):M[K]={r.id:z(r.d().get(b'MODL',b'')) for r in R if r.type in('STAT','TREE')}
q=collections.Counter();ex=[]
for i in o.keys()&n.keys():
    if i>=0x800000 or o[i].type!='REFR' or o[i].raw==n[i].raw:continue
    da,db=o[i].d(),n[i].d();ma,mb=(M[k].get(struct.unpack('<I',d[b'NAME'])[0]) for k,d in(('o',da),('n',db)))
    if (ma,da[b'DATA'],da.get(b'XSCL'))!=(mb,db[b'DATA'],db.get(b'XSCL')):
        w=W.get(o[i].world);gy=int(struct.unpack_from('<2f',da[b'DATA'])[1]//4096);q[w,'row>26' if gy>26 else 'row<=26']+=1
        if gy<=26 or w!='Tamriel':ex.append((w,ma[-25:],mb[-25:],gy))
print('really changed plants',dict(q),ex[:12])
print([ (z(r.d()[b'EDID']),z(r.d().get(b'FULL',b''))) for r in N if r.type=='WRLD'][:1])
