"""Independent check of a finished mod folder. Reads the files itself and shares no code with the converter, so it cannot repeat a mistake of tools/.
python tests/audit.py MOD_FOLDER TAMRIEL_DATA_FOLDER CYR_MAIN_FOLDER MORROWIND_DATA_FOLDER [MOD.zip]      ends with an error if something is wrong"""
import sys,os,struct,zlib,re,collections,math,zipfile,hashlib
mod,td,pc,mw=sys.argv[1:5];bad=collections.OrderedDict();u32=lambda b,o=0:struct.unpack_from('<I',b,o)[0];txt=lambda b:b.split(b'\0')[0].decode('cp1252')
def wrong(k,x):bad.setdefault(k,[]).append(x)
def say(*a):print(*a,flush=True)
# --- the world
d=open(mod+'/CyrodiilWorld.esm','rb').read();rec={};count=[0];depth=collections.Counter()
def fields(b):
    p=0;big=None;o=[]
    while p<len(b):
        t=b[p:p+4];n=struct.unpack_from('<H',b,p+4)[0];p+=6
        if t==b'XXXX':big=u32(b,p);p+=n;continue
        if big is not None:n,big=big,None
        if p+n>len(b):raise ValueError('field %s runs out of its record'%t)
        o.append((t,b[p:p+n]));p+=n
    return o
def walk(p,e,path):
    while p<e:
        t=d[p:p+4];n=u32(d,p+4)
        if t==b'GRUP':
            if n<20 or p+n>e:wrong('group longer than its parent',p);return
            count[0]+=1;walk(p+20,p+n,path+((u32(d,p+8),struct.unpack_from('<i',d,p+12)[0]),));p+=n
        else:
            f,i=struct.unpack_from('<II',d,p+8)
            if p+20+n>e:wrong('record longer than its group',hex(i));return
            if i in rec:wrong('number used twice',hex(i))
            count[0]+=1;rec[i]=(t.decode(),f,p+20,n,path);p+=20+n
    if p!=e:wrong('group does not end where it should',p)
def data(i):
    t,f,p,n,_=rec[i];b=d[p:p+n]
    return fields(zlib.decompress(b[4:]) if f&0x40000 else b)
hn=u32(d,4);head=fields(d[20:20+hn]);walk(20+hn,len(d),());said=struct.unpack_from('<fI',dict(head)[b'HEDR'])[1]
kinds=collections.Counter(r[0] for r in rec.values());say('world: %d records %s'%(len(rec),dict(kinds.most_common(8))));say('  the header says',said,'records and groups, there are',len(rec),'records and',count[0]-len(rec),'groups')
say('  description:',txt(dict(head).get(b'SNAM',b'')));
if said!=count[0]:wrong('the header counts other records',(said,count[0]))
if b'MAST' in dict(head):wrong('the world has a master',txt(dict(head)[b'MAST']))
have={os.path.relpath(os.path.join(a,f),mod).replace('\\','/').lower():os.path.getsize(os.path.join(a,f)) for a,_,fs in os.walk(mod) for f in fs}
loose=set()
for base in(td,pc):
    for a,_,fs in os.walk(base+'/meshes'):loose.update(os.path.relpath(os.path.join(a,f),base).replace('\\','/').lower() for f in fs)
for n in('Morrowind.bsa','Tribunal.bsa','Bloodmoon.bsa'):
    with open(mw+'/'+n,'rb') as f:
        _,h,k=struct.unpack('<3I',f.read(12));f.seek(12*k,1);loose.update(x.decode('cp1252').lower().replace('\\','/') for x in f.read(h-12*k).split(b'\0') if x)
model={};edid=collections.defaultdict(list);nomodel=collections.Counter();links=0;doors={};placed=collections.Counter()
PLACED=('REFR',)
for i,(t,f,p,n,path) in rec.items():
    if t=='LAND':continue
    try:x=data(i)
    except Exception as e:wrong('record cannot be read',(hex(i),t,str(e)));continue
    k=dict(reversed(x))
    if t in PLACED:
        b=u32(k[b'NAME']);placed[b]+=1
        if b not in rec:wrong('object of a kind that does not exist',(hex(i),hex(b)))
        v=struct.unpack('<6f',k[b'DATA'])
        if not all(math.isfinite(q) and abs(q)<1e6 for q in v):wrong('object at an impossible place',(hex(i),v))
        if b'XSCL' in k and not .0099<struct.unpack('<f',k[b'XSCL'])[0]<20:wrong('impossible size',hex(i))
        if not any(g[1] in(8,9,10) for g in path) or path[-1][0] not in rec or rec[path[-1][0]][0]!='CELL':wrong('object outside of any cell',hex(i))
        if b'XTEL' in k:doors[i]=u32(k[b'XTEL'])
    else:
        if b'EDID' in k:edid[t,txt(k[b'EDID']).lower()].append(i)
        if b'MODL' in k:model[i]=txt(k[b'MODL']).replace('\\','/').lower()
for (t,e),l in edid.items():
    if len(l)>1 and t!='CELL':wrong('editor ID used twice',(t,e,[hex(q) for q in l]))
for i,m in model.items():
    if m.endswith('.spt'):
        if placed[i]:wrong('SpeedTree, which nobody can see',(hex(i),m,placed[i]))
        continue
    if m and 'meshes/'+m not in have and 'meshes/'+m not in loose:(wrong('a placed object has no model',(hex(i),m,placed[i])) if placed[i] else nomodel.update([rec[i][0]]))
for i,t in doors.items():
    if t not in rec:wrong('door leads to nothing',hex(i))
    elif t not in doors:wrong('door leads to something that is no door back',(hex(i),hex(t)))
say('  objects placed',sum(placed.values()),'doors that lead somewhere',len(doors),'models used',len({model[b] for b in placed if b in model}),'| kinds kept for modders without a model',dict(nomodel))
# --- people and items
def tes3(fn):
    b=open(fn,'rb').read();p=0;o=[]
    while p<len(b):
        t=b[p:p+4].decode();n=u32(b,p+4);e=p+16+n;q=p+16;s=[]
        if e>len(b):raise ValueError(fn+' is cut off')
        while q<e:m=u32(b,q+4);s.append((b[q:q+4].decode('latin1'),b[q+8:q+8+m]));q+=8+m
        if q!=e:raise ValueError('record does not add up')
        o.append((t,s));p=e
    return o
ids=collections.defaultdict(set);own=tes3(mod+'/CyrodiilNPCs.omwaddon');M=[(mw,'Morrowind.esm'),(mw,'Tribunal.esm'),(mw,'Bloodmoon.esm'),(td,'Tamriel_Data.esm'),(pc,'Cyr_Main.ESM')];want=[txt(b) for k,b in own[0][1] if k=='MAST'];say('people: masters',want)
if [x.lower() for x in want]!=[x[1].lower() for x in M]:wrong('unexpected masters',want)
sizes=[struct.unpack('<Q',b)[0] for k,b in own[0][1] if k=='DATA']
for (folder,f),s in zip(M,sizes):
    if os.path.getsize(folder+'/'+f)!=s:wrong('master has another size than noted',(f,s))
for fn in [a+'/'+b for a,b in M]+[None]:
    for t,s in(own if fn is None else tes3(fn)):
        k=dict(reversed(s))
        if 'NAME' in k and t not in('INFO','CELL','LAND','PGRD'):ids[t].add(txt(k['NAME']).lower())
        elif t=='SCPT':ids[t].add(txt(k['SCHD'][:32]).lower())
if struct.unpack_from('<I',own[0][1][0][1],296)[0]!=len(own)-1:wrong('people: header counts other records',(struct.unpack_from('<I',own[0][1][0][1],296)[0],len(own)-1))
items=set().union(*(ids[t] for t in('WEAP','ARMO','CLOT','MISC','BOOK','ALCH','INGR','LIGH','APPA','LOCK','PROB','REPA','LEVI')));mine=[(t,s) for t,s in own if t=='NPC_'];once=collections.Counter()
for t,s in own[1:]:
    k=dict(reversed(s))
    if 'NAME' in k and t not in('INFO','DIAL','CELL'):once[t,txt(k['NAME']).lower()]+=1
    if t=='NPC_':
        w=txt(k['NAME'])
        for a,q in(('RNAM','RACE'),('CNAM','CLAS'),('ANAM','FACT'),('BNAM','BODY'),('KNAM','BODY'),('SCRI','SCPT')):
            v=txt(k.get(a,b'')).lower()
            if v and v not in ids[q]:wrong('person with an unknown '+q,(w,v))
        for a,b in s:
            if a=='NPCO' and txt(b[4:]).lower() not in items:wrong('person carries something unknown',(w,txt(b[4:])))
            if a=='NPCS' and txt(b).lower() not in ids['SPEL']:wrong('person knows an unknown spell',(w,txt(b)))
    if 'MODL' in k and t!='NPC_' and txt(k['MODL']):
        m='meshes/'+txt(k['MODL']).replace('\\','/').lower()
        if m not in have and m not in loose:wrong('item without a model',(txt(k['NAME']),m))
for k,n in once.items():
    if n>1:wrong('made twice',k)
names=collections.Counter(txt(dict(reversed(s)).get('FNAM',b'')) for _,s in mine if not txt(dict(reversed(s))['NAME']).lower().startswith('cyp_guard'));say('  people',len(mine),'items and more',len(own)-1-len(mine),'| names used more than once',{k:v for k,v in names.items() if v>1})
# --- scripts
who=ids['NPC_']|ids['CREA']|ids['LEVC'];sp=open(mod+'/scripts/cyrodiil/spawns.lua',encoding='utf8').read();used=collections.Counter(x.lower() for x in re.findall(r"(?<![\w])((?:CYP|PC|T|Sky)_\w+)",sp));miss=[x for x in used if x.startswith('cyp_') and x not in who];say('  placed by script:',sum(used.values()),'of',len(used),'kinds with a known beginning; unknown',len(miss))
for x in miss:wrong('script places somebody unknown',x)
for sfile in('Cyrodiil.omwscripts','CyrodiilWeather.omwscripts'):
    for l in open(mod+'/'+sfile,encoding='utf8'):
        m=re.match(r'\s*[A-Z, ]+:\s*(\S+)',l)
        if m and m[1].lower() not in have:wrong('script is missing',m[1])
# --- files
empty=[f for f,n in have.items() if not n]
if empty:wrong('empty files',empty[:5])
say('files:',len(have),'%.2f GB'%(sum(have.values())/1e9),dict(collections.Counter(f.split('/')[0] if '/' in f else 'top' for f in have)))
if len(sys.argv)>5:
    z=zipfile.ZipFile(sys.argv[5]);inside={i.filename for i in z.infolist() if not i.is_dir()};real={os.path.relpath(os.path.join(a,f),os.path.dirname(os.path.abspath(mod))).replace('\\','/') for a,_,fs in os.walk(os.path.abspath(mod)) for f in fs}
    if inside!=real:wrong('zip and folder hold different files',list(inside^real)[:5])
    for i in z.infolist():
        f=os.path.join(os.path.dirname(os.path.abspath(mod)),i.filename)
        if os.path.exists(f):
            with open(f,'rb') as q:
                if zlib.crc32(q.read())!=i.CRC:wrong('zip holds another version of',i.filename)
    say('zip:',len(inside),'files compared with the folder')
for k,l in bad.items():print('WRONG:',k,len(l),l[:6])
print('nothing wrong found' if not bad else 'PROBLEMS: %d kinds'%len(bad));sys.exit(bool(bad))
