-- the ship's landing place at the Waterfront: the player and three followers must stand on the paving (272), with nothing above their heads, able to walk
local core=require('openmw.core');local self=require('openmw.self');local nearby=require('openmw.nearby');local util=require('openmw.util');local V=util.vector3
local I=require('openmw.interfaces');local t0,i,walk,from=nil,1,false,nil;local C=nearby.COLLISION_TYPE;local M=C.World+C.HeightMap+C.Door
local function look(n) return function() local p=self.position;local up=nearby.castRay(p+V(0,0,20),p+V(0,0,190),{collisionType=M,ignore=self})
  print('TRY '..n,p,'above',up.hit,up.hitObject and up.hitObject.recordId);core.sendGlobalEvent('Who') end end
local S={{10,function() core.sendGlobalEvent('Sail') end},{20,look('landed')},{20.5,function() print('TRY PICTURE landed') end},{22,function() from=self.position;I.Controls.overrideMovementControls(true);walk=true end},
 {23,function() walk=false;print('TRY walked',(self.position-from):length(),self.position,(self.position-from):length()>80 and self.position.z>265 and 'GOOD' or 'BAD') end},{24,function() print('TRY over') end}}
return{engineHandlers={onUpdate=function() self.controls.movement=walk and 1 or 0;if walk then self.controls.yawChange=0 end end,
 onFrame=function() local n=core.getRealTime();t0=t0 or n;while S[i] and n-t0>S[i][1] do local ok,e=pcall(S[i][2]);if not ok then print('TRY BAD',e) end;i=i+1 end end}}
