"""python tests/shapes.py MODEL (path below meshes, as in Oblivion): the parts of an Oblivion model with their size, and its blocks."""
import sys,re,collections
sys.path.insert(0,'tools');sys.dont_write_bytecode=True
import obnif
b=obnif.Bsa().get(sys.argv[1].replace('/','\\'));ver,T,p=obnif.types(b)
print(sys.argv[1],hex(ver),len(b),dict(collections.Counter(T)))
o,e=obnif.tris(b)
if e:print('unreadable',e)
for P,tr in o or []:print(len(P),'points',len(tr),'triangles',[(round(min(q[k] for q in P)),round(max(q[k] for q in P))) for k in range(3)])
print([(i,t) for i,t in enumerate(T) if t in obnif.NODES or 'Coll' in t or 'Extra' in t or 'Flags' in t or t.startswith('bhk')])
print([m.group().decode() for m in re.finditer(rb'[ -~]{4,}',b[p:])][:80])
