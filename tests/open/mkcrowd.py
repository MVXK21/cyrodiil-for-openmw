"""Does anybody appear before the player's eyes at the open passages of the Imperial City? python tests/open/mkcrowd.py writes tests/crowd0-2: run towards every passage from both sides, through it and on, and look
whether people who were not there a moment ago can be seen. tests/run.sh 300 crowd0 crowd1 crowd2"""
import sys,os,shutil,math;sys.path.insert(0,'tools')
import gates,open_cities as oc
w=oc.World(oc.FILE);pairs,_=gates.openings([(q[0],q[2][1],q[1]) for q in w.refs[0x3c] if q[2][1].startswith(gates.P)]);L=[]
for k,(a,b) in enumerate(pairs,1):
    for n,(p,q) in enumerate(((a,b),(b,a))):
        s=[p['at'][i]+p['way'][i]*1100 for i in(0,1)];m=[p['at'][i]+p['way'][i]*60 for i in(0,1)];g=[q['at'][i]+q['way'][i]*1500 for i in(0,1)];L.append("{'g%02d%s',{%.0f,%.0f,%.0f},{%.0f,%.0f},{%.0f,%.0f}},"%(k,'ab'[n],*s,p['floor']+60,*m,*g))
for k in range(3):
    n='crowd%d'%k;d='tests/'+n;shutil.rmtree(d,ignore_errors=True);os.makedirs(d+'/scripts');open(d+'/%s.omwscripts'%n,'w').write('GLOBAL: scripts/og_g.lua\nPLAYER: scripts/c_p.lua\nPLAYER: scripts/unpause.lua\n');shutil.copy('tests/hop/scripts/unpause.lua',d+'/scripts/')
    shutil.copy('tests/open/og_g.lua',d+'/scripts/');open(d+'/scripts/list.lua','w').write('return{\n'+'\n'.join(L[k::3])+'\n}\n')
    open(d+'/scripts/c_p.lua','w').write("""local core=require('openmw.core');local self=require('openmw.self');local types=require('openmw.types');local nearby=require('openmw.nearby');local util=require('openmw.util');local I=require('openmw.interfaces');local L=require('scripts.list')
local i,t,state,go,known,leg,late,most=0,-8,'next',false,{},1,0,0;local V=util.vector3
return{engineHandlers={onUpdate=function() types.Actor.stats.attributes.speed(self).base=100;if I.Controls then I.Controls.overrideMovementControls(true) end;self.controls.movement=go and 1 or 0;self.controls.run=true
 local e=L[i];if go and e then local g=e[leg+2];local w=math.atan2(g[1]-self.position.x,g[2]-self.position.y);self.controls.yawChange=(w-self.rotation:getYaw()+math.pi)%(2*math.pi)-math.pi end end,
onFrame=function() if I.UI.getMode() then I.UI.setMode() end;t=t+math.min(core.getRealFrameDuration(),.1);if t<0 then return end;local e=L[i];local p=self.position
 if state=='next' then i=i+1;e=L[i];if not e then print('GT late '..late..' most people awake '..most);print('GT finished');t=-1e9 return end
  core.sendGlobalEvent('OpAt',{e[2][1],e[2][2],e[2][3],math.atan2(e[3][1]-e[2][1],e[3][2]-e[2][2])});state='there';t=0 return end
 local now,n={},0;for _,a in ipairs(nearby.actors) do if a.type==types.NPC and a.recordId:find('^cyp_') and a.enabled~=false then now[a.id]=a;n=n+1 end end
 if state=='there' then known=now;if t>3.5 then go=true;leg=1;state='run';t=0 end return end
 most=math.max(most,n);local eye=p+V(0,0,115);local yaw=self.rotation:getYaw()
 for id,a in pairs(now) do if not known[id] then local d=a.position-p;local w=(math.atan2(d.x,d.y)-yaw+math.pi)%(2*math.pi)-math.pi
   if math.abs(w)<.9 then for _,h in ipairs({60,115}) do local r=nearby.castRay(eye,a.position+V(0,0,h),{ignore=self,collisionType=nearby.COLLISION_TYPE.World+nearby.COLLISION_TYPE.HeightMap});if not r.hit then late=late+1;print(('GT LATE %s %s at %d, player %d %d, after %.1f, turned %.1f'):format(e[1],a.recordId,d:length(),p.x,p.y,t,w)) break end end end end end
 known=now;local g=e[leg+2];local far=math.sqrt((g[1]-p.x)^2+(g[2]-p.y)^2);if far<80 and leg==1 then leg=2 elseif far<80 or t>9 then go=false;print(('GT run %s leg %d, left %d'):format(e[1],leg,far));state='next';t=0 end end}}
""")
