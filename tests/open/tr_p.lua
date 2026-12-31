local core=require('openmw.core');local self=require('openmw.self');local types=require('openmw.types');local nearby=require('openmw.nearby');local util=require('openmw.util');local I=require('openmw.interfaces');local L=require('scripts.list')
local V=util.vector3;local MASK=nearby.COLLISION_TYPE.World+nearby.COLLISION_TYPE.HeightMap;local STAY=24;local i,t,state,roll,look=0,-8,'next',0,0;local T={}
local function sum() local n,far,slow,swim,sunk,w=0,0,0,0,0,0;for id,q in pairs(T) do n=n+1;w=w+q.way/math.max(q.time,.1);if q.time>8 and q.way/q.time<25 then slow=slow+1;print(('GT SLOW %s way %d in %.0f s at %d %d %d'):format(q.id,q.way,q.time,q.p.x,q.p.y,q.p.z)) end;if q.swim then swim=swim+1 end;if q.sunk then sunk=sunk+1 end end
 print(('GT %s: %d travelers, %.0f a second, slow %d, swam %d, sunk %d'):format(L[i][1],n,w/math.max(n,1),slow,swim,sunk)) end
return{eventHandlers={TrAre=function(l) for _,a in ipairs(l) do local q=T[a.id];local p=a.position
  if not q then T[a.id]={id=a.recordId..' '..types.NPC.record(a).name,p=p,way=0,time=0,at=core.getSimulationTime()} else local n=core.getSimulationTime();q.way=q.way+(p-q.p):length();q.time=q.time+n-q.at;q.at=n;q.p=p
   if types.Actor.isSwimming(a) then if not q.swim then print(('GT SWIMS %s at %d %d %d'):format(q.id,p.x,p.y,p.z)) end;q.swim=true end
   local r=nearby.castRay(p+V(0,0,100),p+V(0,0,15),{ignore=a,collisionType=MASK});if r.hit then q.n=(q.n or 0)+1;if q.n>2 then q.sunk=true end else q.n=0 end end end end},
 engineHandlers={onFrame=function() if I.UI.getMode() then I.UI.setMode() end;local d=math.min(core.getRealFrameDuration(),.1);t=t+d;if t<0 then return end
 if state=='next' then i=i+1;local e=L[i];if not e then print('GT finished');t=-1e9 return end;T={};core.sendGlobalEvent('OpAt',{e[2],e[3],e[4],0});state='stay';t=0;roll=2 return end
 roll=roll-d;look=look-d;if roll<0 and t<16 then roll=2;core.sendGlobalEvent('CypTravel_ForceRoll') end;if look<0 then look=.5;core.sendGlobalEvent('TrList') end
 if t>STAY then sum();state='next';t=0 end end}}
