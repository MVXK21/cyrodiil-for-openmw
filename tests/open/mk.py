"""Tests for the open cities. python tests/open/mk.py writes tests/opengate0-2 (walk through every gate both ways, pictures from above; use pictures.ps1, 280 s)
and tests/opendoor0-5 (through every door of the cities, both ways; tests/run.sh 260 opendoor0 opendoor1 opendoor2)."""
import sys,os,struct,json,math,shutil;sys.path.insert(0,'tools')
import tes4,open_cities as oc;from tes4 import z
O=tes4.load();N=tes4.load('Cyrodiil/CyrodiilWorld.esm');W={z(r.d()[b'EDID']):r.id for r in O if r.type=='WRLD'};city={W[n]:c['lands'][0] for c in oc.CITY for n in c['lands']};walled={W[n] for c in oc.CITY for n in c['lands'] if not c.get('doors')}
ref={r.id:r for r in O if r.type=='REFR'};new={r.id:r for r in N if r.type=='REFR'};G=[];C={}
for r in ref.values():
    d=r.d()
    if r.world in city and b'NAME' in d and r.id in new:C.setdefault(city[r.world],[]).append(struct.unpack_from('<3f',d[b'DATA']))
    if b'XTEL' in d and r.world in walled:
        i,*out=struct.unpack_from('<I3f',d[b'XTEL']);t=ref.get(i)
        if t and t.world==0x3c:G.append((city[r.world],r.id,out,struct.unpack_from('<I3f',t.d()[b'XTEL'])[1:],struct.unpack_from('<3f',d[b'DATA'])))
G.sort();A=[]
for n,p in sorted(C.items()):
    x,y,h=(sorted(q[k] for q in p)[len(p)//2] for k in(0,1,2));A.append((n,x,y,h))
print(len(G),'gates')
for k in range(3):
    d='tests/opengate%d'%k;shutil.rmtree(d,ignore_errors=True);os.makedirs(d+'/scripts');open(d+'/opengate%d.omwscripts'%k,'w').write('GLOBAL: scripts/og_g.lua\nPLAYER: scripts/og_p.lua\n')
    shutil.copy('tests/open/og_g.lua',d+'/scripts/');shutil.copy('tests/open/og_p.lua',d+'/scripts/')
    names=[a[0] for a in A][k::3]
    with open(d+'/scripts/og_list.lua','w') as f:
        f.write('return{cities={\n'+''.join("{name='%s',x=%.0f,y=%.0f,z=%.0f},\n"%a for a in A if a[0] in names)+'},gates={\n'+''.join("{city='%s',id='%06x',o={%.0f,%.0f,%.0f},i={%.0f,%.0f,%.0f},d={%.0f,%.0f}},\n"%(g[0],g[1],*g[2],*g[3],*g[4][:2]) for g in G if g[0] in names)+'}}\n')
D=[]
for r in new.values():
    d=r.d()
    if b'XTEL' not in d:continue
    i,x,y,h=struct.unpack_from('<I3f',d[b'XTEL'])
    if not any(j in ref and ref[j].world in city for j in(r.id,i)):continue
    t=new.get(i);p=struct.unpack_from('<2f',d[b'DATA'])
    D.append("{door='%06x',cell='%06x',at=%s,to='%06x',x=%.0f,y=%.0f,z=%.0f,out=%s},"%(r.id,r.cell,'{%d,%d}'%tuple(int(v//4096) for v in p) if r.world else 'nil',t.cell if t else 0,x,y,h,'true' if t and t.world else 'false'))
    if not t:print('LEADS TO NOTHING %06x'%r.id)
D.sort(key=lambda s:("out=true" in s,s));print(len(D),'doors')
for k in range(6):
    d='tests/opendoor%d'%k;shutil.rmtree(d,ignore_errors=True);os.makedirs(d+'/scripts');shutil.copy('tests/hop/scripts/unpause.lua',d+'/scripts/');shutil.copy('tests/open/od_g.lua',d+'/scripts/');open(d+'/scripts/od_p.lua','w').write("require('openmw.types').NPC.stats.skills.security(require('openmw.self')).base=500\n")
    open(d+'/opendoor%d.omwscripts'%k,'w').write('GLOBAL: scripts/od_g.lua\nPLAYER: scripts/unpause.lua\nPLAYER: scripts/od_p.lua\n');open(d+'/scripts/list.lua','w').write('return{\n'+'\n'.join(D[k::6])+'}\n')
