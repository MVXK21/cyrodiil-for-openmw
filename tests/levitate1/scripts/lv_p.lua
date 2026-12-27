-- really levitates over city walls, out of a city and into one, then lets itself drop. pictures.ps1 -name levitate1 -secs 170
local core=require('openmw.core');local self=require('openmw.self');local types=require('openmw.types');local nearby=require('openmw.nearby');local util=require('openmw.util')
local I=require('openmw.interfaces');local S,t,i,t0={},8,1,nil;local fly,go,tick=false,false,0
local function at(d,f) S[#S+1]={t,f};t=t+d end
local function pic(n) at(1,function() print('TRY PICTURE '..n) end) end
local function flight(n,w,x,y,z,yaw,secs)
  at(9,function() print('TRY flight '..n);fly=true;go=false;core.sendGlobalEvent('LvAt',{w,x,y,z,yaw}) end);pic(n..'1')
  at(secs/2,function() go=true end);pic(n..'2');at(secs/2,function() end)
  at(1,function() go=false end);pic(n..'3');at(1,function() core.sendGlobalEvent('LvAt',{w,self.position.x,self.position.y,self.position.z,yaw+math.pi}) end);at(1,function() end);pic(n..'4')
  at(6,function() fly=false end);at(1,function() print('TRY landed '..n) end);pic(n..'5')
end
flight('marketout',0x02c108,33000,70500,6900,math.pi/2,12)
flight('marketin',0x3c,38500,70500,6900,-math.pi/2,12)
at(1,function() print('TRY over') end)
return{engineHandlers={onUpdate=function(dt)
  local e=types.Actor.activeEffects(self);local m=e:getEffect('levitate');m=m and m.magnitude or 0
  if fly and m<100 then e:modify(100,'levitate') elseif not fly and m>0 then e:modify(-m,'levitate') end
  types.Actor.stats.attributes.speed(self).base=100
  if I.Controls then I.Controls.overrideMovementControls(true) end;self.controls.movement=go and 1 or 0;self.controls.run=true
  tick=tick+dt;if tick<2 then return end;tick=0
  local p=self.position;local r=nearby.castRay(p-util.vector3(0,0,5),p-util.vector3(0,0,9000),{ignore=self})
  print(('TRY %s world %s  %d %d %d  ground %s %s  people %d levitate %d'):format(self.cell.name,tostring(self.cell.worldSpaceId),p.x,p.y,p.z,r.hit and math.floor(r.hitPos.z) or 'none',r.hitObject and tostring(r.hitObject.type) or 'terrain',#nearby.actors-1,m))
end,onFrame=function() local n=core.getRealTime();t0=t0 or n;while S[i] and n-t0>S[i][1] do S[i][2]();i=i+1 end end}}
