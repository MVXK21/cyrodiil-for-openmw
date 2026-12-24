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
def one(p):
    b=get(ITEMS['icons'].get(p,p));fn=config.BUILD+'/'+p.replace('\\','/');h=hashlib.sha1(b).hexdigest()
    if not(os.path.exists(fn) and os.path.getsize(fn)==len(b) and open(fn,'rb').read()==b):
        os.makedirs(os.path.dirname(fn),exist_ok=True)
        with open(fn,'wb') as f:f.write(b)
    return p,len(b),h
done=sorted(pool.map(one,sorted(files)));keep={p for p,_,_ in done}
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
