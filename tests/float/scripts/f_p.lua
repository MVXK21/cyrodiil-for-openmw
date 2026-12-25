-- the sterns of the Bloated Float and of the two ships at Anvil: is what one sees also solid? Then a walk up onto the stern of the Float and around on it.
local core=require('openmw.core');local self=require('openmw.self');local nearby=require('openmw.nearby');local util=require('openmw.util');local I=require('openmw.interfaces');local V=util.vector3
local t0,i=nil,1;local C=nearby.COLLISION_TYPE;local M=C.World+C.HeightMap+C.Door
local function at(x,y,z,a) return function() core.sendGlobalEvent('At',{x,y,z,a}) end end
local function check(n,X,Y,top) return function() local holes,all=0,0
  for a=-210,210,15 do for b=-210,210,15 do local x,y=X+a,Y+b
    local q=nearby.castRenderingRay(V(x,y,top),V(x,y,-300));local r=nearby.castRay(V(x,y,top),V(x,y,-300),{collisionType=M})
    if q.hit then all=all+1;if not r.hit or r.hitPos.z<q.hitPos.z-25 then holes=holes+1 end end end end
  print('TRY '..n,'rays',all,'holes',holes,holes<=all*.02 and 'GOOD' or 'BAD') end end
local function pic(n) return function() print('TRY PICTURE '..n) end end
local function go(yaw,m) return function() I.Controls.overrideMovementControls(true);self.controls.yawChange=util.normalizeAngle(yaw-self.rotation:getYaw());self.controls.movement=m or 1 end end
local function stop(n) return function() self.controls.movement=0;print('TRY '..n,self.position,self.cell and self.cell.gridX,self.cell.gridY) end end
local ox,oy=math.sin(-2.056),math.cos(-2.056)
local function p(d,o,z) return V(20497+ox*d+oy*o,45073+oy*d-ox*o,z) end
local function to(d,o,z) local v=p(d,o,z);return at(v.x,v.y,z,-2.056) end
-- the stairs from the door up to the stern, at different distances from their middle; then across the deck and round on it, and down again
local S={{10,to(0,8,376)},{16,check('float',20187,44917,480)}};local t=16.5
for _,o in ipairs({8,4,12,0,16}) do S[#S+1]={t,to(0,o,376)};S[#S+1]={t+.6,go(-2.056)};S[#S+1]={t+2.4,function() self.controls.movement=0;print('TRY stairs '..(o-8)..' off the middle',self.position.z,self.position.z>420 and 'UP' or 'STUCK') end};t=t+2.6 end
S[#S+1]={t,to(150,8,440)};S[#S+1]={t+.5,pic('after')};S[#S+1]={t+.9,go(-2.056+math.pi)};S[#S+1]={t+2.6,function() self.controls.movement=0;print('TRY down again',self.position.z,self.position.z<400 and 'GOOD' or 'STUCK') end};t=t+2.8
S[#S+1]={t,at(20130,44900,435,0)};for k=0,7 do S[#S+1]={t+.6+k*.5,go(k*.785)} end
S[#S+1]={t+4.8,stop('deck')}
S[#S+1]={t+5,at(-193400,-33300,620,0)};S[#S+1]={t+12,check('anvil1',-193525,-33507,480)};S[#S+1]={t+12.5,at(-190800,-35600,620,0)};S[#S+1]={t+18,check('anvil2',-190896,-35725,480)};S[#S+1]={t+18.5,function() print('TRY over') end}
return{engineHandlers={onFrame=function() local n=core.getRealTime();t0=t0 or n;while S[i] and n-t0>S[i][1] do local ok,e=pcall(S[i][2]);if not ok then print('TRY BAD',e) end;i=i+1 end end}}
