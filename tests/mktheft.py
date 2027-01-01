"""python tests/mktheft.py: picks rooms for the test 'theft' out of the finished world: shops, homes, guild halls, inns and caves with loose things in them."""
import sys,struct,collections,re,random
sys.path.insert(0,'tools');sys.dont_write_bytecode=True
import tes4,config
from tes4 import z
R=tes4.load(config.BUILD+'/CyrodiilWorld.esm');B={r.id:r for r in R};u=lambda b:struct.unpack_from('<I',b)[0];s=open(config.BUILD+'/scripts/cyrodiil/objects_data.lua',encoding='utf8').read()
items=set(re.findall(r"\['(\w{6})'\]='",s[s.index('D.items={}'):s.index('D.boxes={}')]));sp={m[1]:m[2] for m in re.finditer(r"\['([0-9a-f]{6})'\]='([^']*)'",open(config.BUILD+'/scripts/cyrodiil/spawns.lua',encoding='utf8').read())}
C=collections.defaultdict(list);owned=collections.Counter();n=collections.Counter()
for r in R:
    if r.type!='REFR':continue
    d=r.d();b=u(d[b'NAME']);t=B.get(b);k=t.type if t else '?'
    if k in('CONT','FURN') or '%06x'%b in items:n[k if k in('CONT','FURN') else 'item']+=1;owned[k if k in('CONT','FURN') else 'item']+=b'XOWN' in d
    if r.world is None and '%06x'%b in items:C[r.cell].append((r.id,struct.unpack_from('<3f',d[b'DATA']),b'XOWN' in d))
print('with a mark of ownership',dict(owned),'of',dict(n));full=lambda c:z(B[c].d().get(b'FULL',b''));L=[]
def pick(kind,pat,count,own,people):
    l=sorted(c for c in C if re.search(pat,full(c)) and len(C[c])>3 and all(o==own for *_,o in C[c]) and(people is None or bool(re.search('CYP_(?!guard)',sp.get('%06x'%c,'')))==people));random.Random(kind).shuffle(l)
    for c in l[:count]:i,p,_=sorted(C[c])[len(C[c])//2];L.append("{'%s',0x%06x,'%s','%06x',%d,%d,%d},"%(kind,c,full(c).replace("'",''),i,*p))
pick('shop',r'Fighting Chance|First Edition|Best Defense$|Feed Bag$|Fair Deal|Mach-Na|Main Ingredient$|Morvayn',4,True,True);pick('guild',r'Mages Guild$|Fighters Guild$',2,True,True);pick('home, nobody in',r"(Basement|Private Quarters|House)$",3,True,False)
pick('new owner',r'West Weald Inn$|Two Sisters Lodge$|Summitmist Manor$|Glarthir.s House$',3,True,None);pick('cave',r'(Cave|Mine|Fort \w+)$',3,False,None);pick('abandoned',r'Benirus Manor|Abandoned|Kvatch Castle',3,False,None)
open('tests/theft/scripts/list.lua','w',newline='\n').write('return{\n'+'\n'.join(L)+'\n}\n');print('\n'.join(L))
