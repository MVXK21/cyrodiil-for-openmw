"""What changed between two builds, and did every record keep its number?
python tests/compare_worlds.py OLD_FOLDER NEW_FOLDER [--old]   (folders with CyrodiilWorld.esm and, if there, CyrodiilNPCs.omwaddon)
A thing is recognised by what it is (editor ID, cell position, place of a plant), then its numbers in the two builds are compared.
Grass has no permanent numbers and is only compared by place. --old: the old build is from before 0.3.0, when numbers were not permanent. Otherwise ends with an error if a permanent number changed or now means something else."""
import sys,os,struct,collections,re,math;sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/tools')
import tes4,tes3,numbering
from tes4 import z
from concurrent.futures import ProcessPoolExecutor
def load(d):
    R=tes4.load(d+'/CyrodiilWorld.esm');n=len(R);W={r.id:z(r.d()[b'EDID']) for r in R if r.type=='WRLD'};S={r.id:z(r.d().get(b'MODL',b'')).lower() for r in R if r.type in('STAT','TREE','DOOR')} # doors by their look: their type only says where they lead
    own={};look={};top=collections.Counter();added={};grass=collections.Counter();missing=[]
    ids={r.id for r in R};assert len(ids)==n,'duplicate numbers'
    for r in R:
        if r.world is None and r.cell is None:top[r.type]+=1
        if r.type=='REFR':
            q=r.d();b=struct.unpack('<I',q[b'NAME'])[0];x=struct.unpack('<6f',q[b'DATA']);s=q.get(b'XSCL',b'');w=W.get(r.world,r.cell)
            if b not in ids:missing.append(r.id)
            if b'XTEL' in q and struct.unpack_from('<I',q[b'XTEL'])[0] not in ids:missing.append(r.id)
            if r.id<numbering.STATIC or r.id>=numbering.END:look[r.id]=(w,S.get(b,b),x,s)
            elif r.id>=numbering.GRASS or re.search('grass|reed|eleph',S[b]):grass[w,round(x[0]),round(x[1])]+=1
            else:added[r.id]=(w,round(x[0]),round(x[1]));look[r.id]=(w,S[b],x,s)
        elif r.id>=numbering.STATIC and r.id<numbering.END:added[r.id]=('door type' if r.type=='DOOR' else 'object',z(r.d()[b'EDID'])) if r.type in('STAT','DOOR') else ('cell',W[r.world],*struct.unpack_from('<ii',r.d()[b'XCLC']))
        elif r.type in('CELL','WRLD','LAND'):own[r.id]=r.raw
    f=d+'/CyrodiilNPCs.omwaddon';P={tes3.z(dict(s)['NAME']):hash(str(s)) for t,s in tes3.load(f,('NPC_',))} if os.path.exists(f) else {}
    return dict(own=own,look=look,top=top,added=added,grass=grass,missing=missing,people=set(P),names=W)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as p:a,b=p.map(load,sys.argv[1:3])
    print('records in the new build that point to something missing',len(b['missing']),'(old: %d)'%len(a['missing']))
    print('worlds gone',sorted(set(a['names'].values())-set(b['names'].values())));print('base records, old and new',{t:(n,b['top'][t]) for t,n in sorted(a['top'].items()) if n!=b['top'][t]})
    keep=set(b['names'].values())
    for k in('own','look'):
        o,n=({i:v for i,v in x[k].items() if i<numbering.STATIC} for x in(a,b));both=o.keys()&n.keys();c=[i for i in both if o[i]!=n[i]]
        gone=[i for i in o.keys()-n.keys()]
        print("Oblivion's own",{'own':'worlds, cells and land:','look':'placed objects:'}[k],'same',len(both)-len(c),'changed',len(c),c[:5] and [(hex(i),o[i],n[i]) for i in c[:3]] if k=='look' else '','gone',len(gone),'new',len(n.keys()-o.keys()))
        if k=='look':print('  gone by world, interiors as one',collections.Counter(o[i][0] if isinstance(o[i][0],str) else 'interiors' for i in gone).most_common(8),'| of those in worlds that were kept',sum(o[i][0] in keep for i in gone if isinstance(o[i][0],str)))
    A,B={},{}
    for x,D in((a,A),(b,B)):
        for i,k in sorted(x['added'].items(),key=lambda e:(str(e[1]),str(x['look'].get(e[0])))): # Oblivion has a few trees twice in one spot: tell them apart by looks
            n=0
            while (*k,n) in D:n+=1
            D[(*k,n)]=i;x['added'][i]=(*k,n)
    kind=lambda k:k[0] if k[0] in('object','cell','door type') else 'plant';c=collections.Counter()
    for k in A.keys()|B.keys():c[kind(k),'gone' if k not in B else 'new' if k not in A else 'same number' if A[k]==B[k] else 'OTHER NUMBER']+=1
    reused=[(hex(i),a['added'][i],b['added'][i]) for i in a['added'].keys()&b['added'].keys() if a['added'][i]!=b['added'][i]]
    print('added records:');print(*('  %-7s %-13s %d'%(*k,n) for k,n in sorted(c.items())),sep='\n')
    moved=[(k,a['look'][A[k]],b['look'][B[k]]) for k in A.keys()&B.keys() if kind(k)=='plant' and a['look'][A[k]]!=b['look'][B[k]]]
    real=[m for m in moved if m[1][1]!=m[2][1] or m[1][3]!=m[2][3] or math.dist(m[1][2],m[2][2])>.05]
    print('plants at the same place that look different',len(real),real[:2],'| only differently rounded',len(moved)-len(real));print('numbers that now mean something else',len(reused),reused[:3])
    print('grass: same place',sum((a['grass']&b['grass']).values()),'only old',sum((a['grass']-b['grass']).values()),'only new',sum((b['grass']-a['grass']).values()))
    print('people: same name',len(a['people']&b['people']),'gone',len(a['people']-b['people']),'new',len(b['people']-a['people']))
    if '--old' in sys.argv:raise SystemExit # 0.2.0 and before had no permanent numbers
    if reused or any(k[1]=='OTHER NUMBER' for k in c):raise SystemExit('PERMANENT NUMBERS CHANGED')
    print('every record that is in both builds kept its number')
