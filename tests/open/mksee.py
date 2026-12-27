"""Is each outdoor door of the open cities the first thing one meets there? python tests/open/mksee.py writes tests/doorsee0-2: stands where one comes out of the door, turns round, looks at it. tests/run.sh 200 doorsee0 doorsee1 doorsee2"""
import sys,os,struct,math,shutil;sys.path.insert(0,'tools')
import tes4,open_cities as oc;from tes4 import z
O=tes4.load();W={z(r.d()[b'EDID']):r.id for r in O if r.type=='WRLD'};city={W[n] for c in oc.CITY for n in c['lands']};was={r.id:r.world for r in O if r.type=='REFR'}
N={r.id:r for r in tes4.load('Cyrodiil/CyrodiilWorld.esm') if r.type=='REFR'};A=tes4.load('Cyrodiil/CyrodiilWorld.esm');NOT={r.id for r in A if r.type=='DOOR' and (b'marker' in r.d().get(b'MODL',b'').lower() or b'trapdoor' in r.d().get(b'MODL',b'').lower())} # nothing to see, or in the floor
X={i:struct.unpack_from('<I3f',r.d()[b'XTEL']) for i,r in N.items() if b'XTEL' in r.d()};L=[]
for i,t in X.items():
    r=N[i]
    if struct.unpack('<I',r.d()[b'NAME'])[0] in NOT:continue
    if r.world!=0x3c or t[0] not in X or not(was.get(i) in city or was.get(t[0]) in city):continue
    p=struct.unpack_from('<3f',r.d()[b'DATA']);L.append((p[0]//8192,p[1]//8192,"{id='%06x',door={%.0f,%.0f,%.0f},stand={%.0f,%.0f,%.0f}},"%(i,*p,*X[t[0]][1:])))
L.sort();n=len(L)//3+1;print(len(L),'doors')
for k in range(3):
    m='doorsee%d'%k;d='tests/'+m;shutil.rmtree(d,ignore_errors=True);os.makedirs(d+'/scripts');open(d+'/%s.omwscripts'%m,'w').write('GLOBAL: scripts/ds_g.lua\nPLAYER: scripts/ds_p.lua\n')
    shutil.copy('tests/open/og_g.lua',d+'/scripts/ds_g.lua');shutil.copy('tests/open/ds_p.lua',d+'/scripts/');open(d+'/scripts/ds_list.lua','w').write('return{\n'+'\n'.join(l[2] for l in L[k*n:k*n+n])+'\n}\n')
