"""Which places can nobody get into? python tests/closed.py (half a minute; reads the finished mod, shares no rules with tools/locks.py).
Starts in the open country and goes through every door a player can open: a lock below 100 can be picked, one of level 100 needs a key that is lying, held or carried
in a place already reached. Lists what stays closed; doors inside of places too, except display cases. Ends with "closed 0" when all is well."""
import sys,json,re,struct,collections
sys.path.insert(0,'tools');import tes4,config
from tes4 import z
R=tes4.load(config.BUILD+'/CyrodiilWorld.esm');B={r.id:r for r in R};u=lambda b,o=0:struct.unpack_from('<I',b,o)[0]
def full(i):x=B[i].d();return z(x.get(b'FULL',b'')) or z(x.get(b'EDID',b''))
lua=lambda n:open(config.BUILD+'/scripts/cyrodiil/'+n,encoding='utf8').read()
s=lua('objects_data.lua');part=lambda a,b:s.split('D.%s={}'%a)[1].split('D.%s={}'%b)[0]
L={int(a,16):(int(l),k) for a,l,k in re.findall(r"\['(\w{6})'\]=\{(\d+),'([^']*)','\w{6}'\}",part('locks','still'))}
STILL={int(a,16) for a in re.findall(r"\['(\w{6})'\]=",part('still','owners'))}
lists={k:re.findall(r",'([^']*)',",b) for k,b in re.findall(r"\['([^']+)'\]=\{\d+,\d+,\{(.*?)\}\},\n",part('lists','beds'))}
boxes={int(a,16):re.findall(r"\{'([^']*)',",b) for a,b in re.findall(r"\['(\w{6})'\]=\{'[^']*',\{(.*?)\}(?:,1)?\},\n",part('boxes','lists'))}
def inside(x,seen=()):return {x.lower()}.union(*(inside(e,seen+(x,)) for e in lists.get(x,()) if e not in seen))
home=collections.defaultdict(set);who=collections.defaultdict(set)
for k,v in re.findall(r"\['([^']+)'\]='((?:[^'\\]|\\.)*)'",lua('spawns.lua')):
    for e in v.split(';'):
        e=e.split(',')
        if e[-1].startswith('n'):home[e[0].lower()].add(int(k.split(':')[0],16));who[int(k.split(':')[0],16)].add(e[0])
refs={r.id:r for r in R if r.type=='REFR'};node=lambda r:r.world or r.cell
where=collections.defaultdict(set)
for p,l in json.load(open(config.WORK+'/items.json'))['keys'].items():
    for k in l:where[k.lower()]|=home[p.lower()]
for k,v in re.findall(r"\['([^']+)'\]='([^']*)'",part('drops','shops')):
    for q in re.findall(r'cyo_[^,+;]*',v.lower()):where[q].add(int(k.split(':')[0],16))
for r in refs.values():
    for e in boxes.get(u(r.d()[b'NAME']),()):
        for q in inside(e):where[q].add(node(r))
way=[(node(r),node(refs[t]),r.id) for r in refs.values() if b'XTEL' in (x:=r.d()) and (t:=u(x[b'XTEL'])) in refs]
def reached(hard):
    seen={0x3c};more=True
    while more:
        more=False
        for a,b,i in way:
            if a in seen and b not in seen and (not hard or i not in L or L[i][0]<100 or L[i][1] and where[L[i][1].lower()]&seen):seen.add(b);more=True
    return seen
free,now=reached(False),reached(True);bad=0
for a,b,i in sorted(way,key=lambda e:e[2]):
    if a in now and b in free-now:print('place',full(b),'from',full(a),'%06x'%i,L[i]);bad+=1
through={i for _,_,i in way}
for i,(l,k) in sorted(L.items()):
    b=B[u(refs[i].d()[b'NAME'])]
    if b.type=='DOOR' and l>=100 and i not in through and i not in STILL and full(b.id)!='Display Case' and not(k and where[k.lower()]&now):print('door inside',full(node(refs[i])),full(b.id),'%06x'%i,k);bad+=1
print('places reached',len(now),'people behind closed doors',sum(len(who[c]) for c in free-now),'closed',bad)
