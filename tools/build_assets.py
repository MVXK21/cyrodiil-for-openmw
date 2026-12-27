"""Copies the Oblivion models, textures and door/activator sounds the world needs into the mod folder, as loose files at their original paths.
The finished mod then needs neither Oblivion's Data folder nor its archives, and any mod loaded after it can replace a file."""
import struct,os,re,collections,time,hashlib,json
from concurrent.futures import ThreadPoolExecutor
import tes4,config,obnif
from tes4 import z
t0=time.time();arc=[obnif.Bsa(config.need(config.OBLIVION,'Oblivion - %s.bsa'%n)) for n in('Meshes','Textures - Compressed','Sounds')]
where={k:b for b in arc for k in b.ix}
def get(p):return where[p].read(p)
R=tes4.load(config.BUILD+'/CyrodiilWorld.esm');B={r.id:r for r in R}
# everything placed in the world, and every piece another modder could build with; no creatures, clothing or effects unless placed
KIT=('STAT','DOOR','ACTI','CONT','FURN','LIGH','FLOR','MISC','BOOK','KEYM')
placed={struct.unpack('<I',r.d()[b'NAME'])[0] for r in R if r.type=='REFR'}
models=set();snd=set()
for r in R:
    if r.type in KIT or r.id in placed:
        d=r.d()
        if b'MODL' in d:models.add('meshes\\'+z(d[b'MODL']).lower().replace('/','\\'))
        if r.type in('DOOR','ACTI','CONT'):
            for k in(b'SNAM',b'ANAM',b'BNAM',b'QNAM'):
                s=B.get(struct.unpack('<I',d[k])[0]) if len(d.get(k,b''))==4 else None
                if s and s.type=='SOUN' and b'FNAM' in s.d():snd.add('sound\\'+z(s.d()[b'FNAM']).lower().replace('/','\\'))
ITEMS=json.load(open(config.WORK+'/items.json'));models|=set(ITEMS['models']) # what the player can carry
own={m for m in models if m in where};other=models-own
def textures(m): # length-prefixed paths inside the model
    b=get(m);o=set()
    for q in re.finditer(rb'(?i)\.(?:dds|tga|bmp)',b):
        for l in range(5,200):
            i=q.end()-l
            if i<4:break
            if b[i-4:i]==struct.pack('<I',l):o.add(b[i:q.end()].decode('cp1252').lower().replace('/','\\'));break
    return o
pool=ThreadPoolExecutor(8);tex=set()
for s in pool.map(textures,sorted(own)):
    for t in s:
        t=t.lstrip('\\');i=t.find('textures\\');t=t[i:] if i>=0 else 'textures\\'+t;tex.add(re.sub(r'\.\w+$','.dds',t))
for r in R:
    if r.type=='LTEX' and b'ICON' in r.d():tex.add('textures\\landscape\\'+re.sub(r'\.\w+$','.dds',z(r.d()[b'ICON']).lower().replace('/','\\')))
stem=collections.defaultdict(list) # normal, glow and similar maps: name_n.dds, name_g.dds ...
for k in where:
    q=re.fullmatch(r'(textures\\.*)_\w\.dds',k)
    if q:stem[q[1]].append(k)
files=set(own)
for t in tex:
    if t in where:files.add(t)
    files.update(stem.get(t[:-4],()))
sounds=set()
for s in snd: # a sound record names a file, or a folder of variants
    hit=[s] if s in where else [k for k in where if k.startswith(s.rstrip('\\')+'\\')];sounds.update(hit)
files|=sounds|set(ITEMS['icons'])
# Repairs to models, because OpenMW ignores Oblivion's separate collision shapes: it makes the visible parts of a model solid, if the model carries a flag for it.
#  SOLID   the sterns of three ships have no flag, since in Oblivion an invisible shape of the hull carries whoever stands there. Everybody fell through.
#          "python tests/solid.py" lists the candidates
#  FLAMES  see moving(); chosen by what is in them
#  PASS    parts of a model one can walk through from now on: the canopies above the doors of the Bloated Float hang so low that nobody got up the stairs behind them
SHIPS='meshes\\architecture\\ships\\'
SOLID=(SHIPS+'bloatedfloatcabin01.nif',SHIPS+'shipcabin01.nif');PASS={SHIPS+'bloatedfloathouse01.nif':((4,345),(18,204))} # number of the part, and its triangles to make sure
def extend(p,b,kind,make):
    "Adds blocks of a new kind at the end of a model. make(number of the first new block, parts of the root node) returns the blocks and may change the parts."
    bad=SystemExit(p+' looks different from the model that is known');ver,T,q=obnif.types(b);h=b.index(b'\n')+1;n,v=struct.unpack_from('<II',b,h+9);t=h+13
    if ver!=0x14000004 or n!=len(T) or T[0] not in('NiNode','NiBillboardNode') or kind in T or b[-8:]!=struct.pack('<Ii',1,0):raise bad
    if 0<v<=11: # who exported the file, in three short texts
        t+=4
        for _ in range(3):t+=1+b[t]
    k=struct.unpack_from('<H',b,t)[0];L=struct.unpack_from('<I',b,q+4)[0];x=q+8+L
    def refs(o):
        c=struct.unpack_from('<I',b,o)[0]
        if c>999:raise bad
        return list(struct.unpack_from('<%di'%c,b,o+4)),o+4+4*c
    extra,x1=refs(x);props,x2=refs(x1+58);kids,x3=refs(x2+4) # between them: controller, flags and transform; the collision object
    root={'extra':extra,'kids':kids};new=make(n,root);pack=lambda l:struct.pack('<I%di'%len(l),len(l),*l);i=q-2*n # i: the list that gives every block its type
    o=b[:h+9]+struct.pack('<I',n+len(new))+b[h+13:t]+struct.pack('<H',k+1)+b[t+2:i]+struct.pack('<I',len(kind))+kind.encode()+b[i:q]+struct.pack('<H',k)*len(new)
    o+=b[q:x]+pack(root['extra'])+b[x1:x2+4]+pack(root['kids'])+b[x3:-8]+b''.join(new)+b[-8:]
    if obnif.types(o)[1]!=T+[kind]*len(new):raise bad
    return o
def solid(p,b):
    def make(n,root):root['extra'].append(n);return[struct.pack('<I3sI',3,b'BSX',2)] # 2: has collision
    return extend(p,b,'BSXFlags',make)
def passable(p,b):
    T=obnif.types(b)[1];parts=obnif.tris(b)[0]
    def make(n,root): # NiCollisionSwitch: a node whose flags, 0 here, say whether what hangs below it is solid
        shapes=[c for c in root['kids'] if c>=0 and T[c] in obnif.SHAPE];new=[]
        for part,size in PASS[p]:
            if len(shapes)!=len(parts) or len(parts[part][1])!=size:raise SystemExit(p+' has other parts than the model that is known')
            root['kids'][root['kids'].index(shapes[part])]=n+len(new)
            new.append(struct.pack('<IIiH13fIiIiI',0,0,-1,0,0,0,0,1,0,0,0,1,0,0,0,1,1,0,-1,1,shapes[part],0))
        return new
    return extend(p,b,'NiCollisionSwitch',make)
def moving(p,b):
    "Flames are pictures that change several times a second. OpenMW only starts that by itself below a node of this kind, as Morrowind's models have it; without it they stand still."
    def make(n,root):
        kids=root['kids'];root['kids']=[n] # everything below the root moves below the new node, whose flags, 32, mean: starts by itself
        return[struct.pack('<IIiH13fIiI%diI'%len(kids),0,0,-1,32,0,0,0,1,0,0,0,1,0,0,0,1,1,0,-1,len(kids),*kids,0)]
    return extend(p,b,'NiBSAnimationNode',make)
def flame(p,b):return re.match(r'meshes\\(fire|dungeons\\misc\\fx)\\',p) and b'NiFlipController' in b
if not own.issuperset(SOLID+tuple(PASS)):raise SystemExit('the ships whose models are repaired are gone')
def one(p):
    b=get(ITEMS['icons'].get(p,p));b=solid(p,b) if p in SOLID else passable(p,b) if p in PASS else moving(p,b) if flame(p,b) else b;fn=config.BUILD+'/'+p.replace('\\','/');h=hashlib.sha1(b).hexdigest()
    if not(os.path.exists(fn) and os.path.getsize(fn)==len(b) and open(fn,'rb').read()==b):
        os.makedirs(os.path.dirname(fn),exist_ok=True)
        with open(fn,'wb') as f:f.write(b)
    return p,len(b),h
done=sorted(pool.map(one,sorted(files)));print('flames that move',sum(1 for f in files if f.endswith('.nif') and f in own and flame(f,get(f))));keep={p for p,_,_ in done}
for top in('meshes','textures','sound','icons'): # leftovers of an earlier build
    for d,_,fs in os.walk(config.BUILD+'/'+top):
        for f in fs:
            p=os.path.relpath(os.path.join(d,f),config.BUILD).lower()
            if p not in keep:os.remove(os.path.join(d,f))
    for d,_,_ in os.walk(config.BUILD+'/'+top,topdown=False):
        if not os.listdir(d):os.rmdir(d) # and the folders they leave empty
json.dump(hashlib.sha1('\n'.join('%s %s'%(p,h) for p,_,h in done).encode()).hexdigest(),open(config.WORK+'/assets.json','w'))
size=collections.Counter()
for p,n,_ in done:size[p.split('\\')[0]]+=n
print('files',len(done),{k:'%.0f MB'%(v/1e6) for k,v in size.items()},'%.0f s'%(time.time()-t0))
print('models from Tamriel Data or not in the archive',len(other));print('sounds',len(snd),'files',len(sounds))
