"""The doors in the walls of the Imperial City, used as a player does. python tests/open/mkwall.py writes tests/walldoor0-2: walk up to every door, use the first door that is met
(not a certain one: opendoor* does that, and did not notice doors standing behind each other), arrive on the other side, walk on. Run: pictures.ps1 -name walldoor0 -secs 170 (three at once)."""
import sys,os,struct,math,shutil;sys.path.insert(0,'tools')
import tes4
R=tes4.load('Cyrodiil/CyrodiilWorld.esm');B={r.id:r for r in R if r.type=='DOOR'};D={}
for r in R:
    if r.type!='REFR' or r.world!=0x3c:continue
    d=r.d()
    if b'XTEL' in d and b'icwalldoor01' in B[struct.unpack('<I',d[b'NAME'])[0]].d().get(b'MODL',b'').lower():D[r.id]=(struct.unpack('<6f',d[b'DATA']),struct.unpack_from('<I3f',d[b'XTEL']))
L=[]
for i,(p,t) in sorted(D.items(),key=lambda e:(min(e[0],e[1][1][0]),e[0])):
    if t[0] not in D:print('other side elsewhere %06x'%i);continue
    s=D[t[0]][1][1:];o=D[t[0]][0];f=(-math.cos(p[5]),math.sin(p[5]));m=max(0,*((q[0]-s[0])*f[0]+(q[1]-s[1])*f[1] for q in(p,o))) if math.dist(p[:2],o[:2])<1000 else 0;L.append("{id='%06x',back=%.0f,door={%.0f,%.0f,%.0f},stand={%.0f,%.0f,%.0f},front={%.4f,%.4f},goal={%.0f,%.0f,%.0f}},"%(i,m+260,*p[:3],*s,-math.cos(p[5]),math.sin(p[5]),*t[1:]))
print(len(L),'doors')
for k in range(3):
    n='walldoor%d'%k;d='tests/'+n;shutil.rmtree(d,ignore_errors=True);os.makedirs(d+'/scripts');open(d+'/%s.omwscripts'%n,'w').write('GLOBAL: scripts/wd_g.lua\nPLAYER: scripts/wd_p.lua\n')
    shutil.copy('tests/open/og_g.lua',d+'/scripts/wd_g.lua')
    g=open(d+'/scripts/wd_g.lua').read().replace('return{eventHandlers={','return{eventHandlers={WdUse=function(o) o:activateBy(world.players[1]) end,Resume=function() for tag in pairs(world.getPausedTags()) do world.unpause(tag) end end,',1);open(d+'/scripts/wd_g.lua','w').write(g)
    shutil.copy('tests/open/wd_p.lua',d+'/scripts/');open(d+'/scripts/wd_list.lua','w').write('return{\n'+'\n'.join(L[k*12:k*12+12])+'\n}\n')
