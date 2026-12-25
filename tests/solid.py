"""python tests/solid.py [world.esm]: placed Oblivion models that OpenMW lets everybody walk through although they look as if one could stand on them.
OpenMW makes the visible parts of such a model solid if it is flagged for collision (BSXFlags, bit 2) and ignores Oblivion's separate collision shapes. In Oblivion
a piece without a shape can still be solid, because the shape of its neighbour covers it (the stern cabin of the Bloated Float).
Prints: area one could stand on, how often placed, kind, size, model."""
import sys,struct,collections,math,multiprocessing as mp
sys.path.insert(0,'tools');sys.dont_write_bytecode=True
import obnif
def look(m):
    global A
    try:A
    except NameError:A=obnif.Bsa()
    b=A.get(m)
    if not b:return m,None
    try:ver,T,p=obnif.types(b)
    except (struct.error,IndexError,UnicodeDecodeError):return m,('old layout',hex(struct.unpack_from('<I',b,b.index(b'\n')+1)[0]))
    havok=any(t.startswith('bhk') and 'Coll' in t for t in T);flag=None
    i=b.find(b'\3\0\0\0BSX',p)
    if i>=0:flag=struct.unpack_from('<I',b,i+7)[0]
    if flag is not None and flag&2:return m,('solid',havok,flag)
    o,e=obnif.tris(b)
    if o is None:return m,('unreadable',havok,flag)
    up=0;pts=[]
    for P,tr in o:
        for t in tr:
            u,v,w=(P[k] for k in t);a=[v[k]-u[k] for k in range(3)];c=[w[k]-u[k] for k in range(3)]
            n=(a[1]*c[2]-a[2]*c[1],a[2]*c[0]-a[0]*c[2],a[0]*c[1]-a[1]*c[0]);l=math.sqrt(sum(x*x for x in n))
            if l and abs(n[2])/l>.7:up+=l/2
        pts+=P
    size=[round(max(q[k] for q in pts)-min(q[k] for q in pts)) for k in range(3)] if pts else [0,0,0]
    return m,('air',havok,flag,round(up),size)
if __name__=='__main__':
    import tes4;from tes4 import z
    R=tes4.load(sys.argv[1] if len(sys.argv)>1 else 'Cyrodiil/CyrodiilWorld.esm');M={};use=collections.Counter()
    for r in R:
        if r.type in('STAT','DOOR','ACTI','FURN','CONT','LIGH','MISC','FLOR','TREE','GRAS'):
            d=r.d()
            if b'MODL' in d:M[r.id]=(r.type,z(d[b'MODL']).replace('/','\\'))
    for r in R:
        if r.type=='REFR':
            i=struct.unpack('<I',r.d()[b'NAME'])[0]
            if i in M:use[M[i]]+=1
    ms=sorted({m for t,m in use if m.lower().endswith('.nif') and t in('STAT','ACTI','DOOR','FURN','CONT')})
    with mp.Pool(6) as p:L=dict(p.map(look,ms,chunksize=40))
    print('models',len(ms),collections.Counter(v[0] if v else 'not in Oblivion' for v in L.values()))
    print('has a collision shape, but no flag:',[(m,v) for m,v in L.items() if v and v[0] in('air','unreadable') and v[1]][:60])
    print('old layout',[(m,v[1]) for m,v in L.items() if v and v[0]=='old layout'])
    print('unreadable',[m for m,v in L.items() if v and v[0]=='unreadable'])
    q=[(v[3],sum(n for (t,k),n in use.items() if k==m),{t for t,k in use if k==m},v[4],m) for m,v in L.items() if v and v[0]=='air' and v[3]>1500]
    print('air',sum(1 for v in L.values() if v and v[0]=='air'),'of these with room to stand',len(q))
    for x in sorted(q,reverse=True):print(*x)
