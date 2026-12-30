"""Can one get up and down every staircase upright? python tests/mkstairs.py writes tests/stairs0-2 from work/headroom.txt (python tests/headroom.py > work/headroom.txt first): in every room where that check
finds little room above a sloping path, the game is asked for a way between the two ends of it, for a body of the player's size. tests/run.sh 420 stairs0 stairs1 stairs2, then look for GT NOWAY."""
import sys,re,os,shutil,struct,math;sys.path.insert(0,'tools')
import tes4;from tes4 import z
hits=[re.match(r'(.*?) ([0-9a-f]{6}) \| ',l) for l in open('work/headroom.txt',encoding='utf8',errors='replace')];cells={int(m[2],16):m[1] for m in hits if m};L=[]
for r in tes4.load():
    if r.type=='PGRD' and r.cell in cells:
        d=r.d();p=d.get(b'PGRP',b'');P=[struct.unpack_from('<3fB',p,o) for o in range(0,len(p)-15,16)];c=struct.unpack('<%dh'%(len(d.get(b'PGRR',b''))//2),d.get(b'PGRR',b''));k=0;E=set()
        for i,q in enumerate(P):
            for j in c[k:k+q[3]]:
                if 0<=j<len(P) and abs(P[j][2]-q[2])>70 and math.dist(P[j][:2],q[:2])>30:E.add((min(i,j),max(i,j)))
            k+=q[3]
        if E:L.append("{cell=0x%06x,name=%s,ways={%s}},"%(r.cell,"'%s'"%re.sub("[^ -&(-~]","",cells[r.cell]),','.join('{%.0f,%.0f,%.0f,%.0f,%.0f,%.0f}'%(*P[i][:3],*P[j][:3]) for i,j in sorted(E)[:16])))
print(len(L),'rooms')
for k in range(3):
    n='stairs%d'%k;d='tests/'+n;shutil.rmtree(d,ignore_errors=True);os.makedirs(d+'/scripts');open(d+'/%s.omwscripts'%n,'w').write('GLOBAL: scripts/s_g.lua\nPLAYER: scripts/s_p.lua\nPLAYER: scripts/unpause.lua\n');shutil.copy('tests/hop/scripts/unpause.lua',d+'/scripts/')
    open(d+'/scripts/list.lua','w').write('return{\n'+'\n'.join(L[k::3])+'\n}\n')
    open(d+'/scripts/s_g.lua','w').write("""local world=require('openmw.world');local core=require('openmw.core');local util=require('openmw.util')
return{eventHandlers={SGo=function(d) local p=world.players[1];p:teleport(world.getCellById(core.getFormId('CyrodiilWorld.esm',d[1])),util.vector3(d[2],d[3],d[4]+20)) end}}
""")
    open(d+'/scripts/s_p.lua','w').write("""local core=require('openmw.core');local self=require('openmw.self');local nearby=require('openmw.nearby');local util=require('openmw.util');local types=require('openmw.types');local I=require('openmw.interfaces');local L=require('scripts.list')
local i,t,ok,all,wait,tries=0,-6,0,0,false,0;local V=util.vector3
return{engineHandlers={onFrame=function() if I.UI.getMode() then I.UI.setMode() end;t=t+math.min(core.getRealFrameDuration(),.2);if t<(wait and 1.1 or 0) then return end;t=0
 if not wait then i=i+1;tries=0;local e=L[i];if not e then print('GT ways '..ok..' of '..all);print('GT finished');t=-1e9 return end;core.sendGlobalEvent('SGo',{e.cell,unpack(e.ways[1])});wait=true return end
 local e=L[i];local B=types.Actor.getPathfindingAgentBounds(self);local bad={}
 for _,w in ipairs(e.ways) do local good=false
  for k=1,2 do local a,b=V(w[1],w[2],w[3]),V(w[4],w[5],w[6]);if k==2 then a,b=b,a end
   local st,l=nearby.findPath(a,b,{agentBounds=B,destinationTolerance=40});local len=0;for n=2,#l do len=len+(l[n]-l[n-1]):length() end
   if st==nearby.FIND_PATH_STATUS.Success and #l>0 and (l[#l]-b):length()<90 then good=true end end
  if not good then bad[#bad+1]=('%d %d %d to %d %d %d'):format(unpack(w)) end end
 if #bad>0 and tries<4 then tries=tries+1 return end
 all=all+#e.ways;ok=ok+#e.ways-#bad;for _,b in ipairs(bad) do print('GT NOWAY '..e.name..' | '..b) end;wait=false end}}
""")
