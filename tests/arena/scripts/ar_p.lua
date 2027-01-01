-- the Arena: nobody there, the floor holds on a round over all of it, the gates open and stay open
local core=require('openmw.core');local self=require('openmw.self');local I=require('openmw.interfaces');local C=0x01c60f
local L={{'go',{C,10,-195,10,3.11}},{'look','start'},{'walk',3,'south from the ring'},{'pic','floor'}}
for _,c in ipairs({{C,0,0},{0x091b46,2047,2131}}) do local z=c[1]==C and 20 or 5760
 for k=0,7 do local a=k*math.pi/4;L[#L+1]={'go',{c[1],c[2]+320*math.sin(a),c[3]+320*math.cos(a),z,a}};L[#L+1]={'walk',1.6,'out '..k} end;L[#L+1]={'look','round'} end
for _,x in ipairs({{C,10,-780,10,3.14,'027315'},{C,10,780,10,0,'027359'},{0x091b46,2050,1350,5770,3.14,'091b7e'}}) do
 L[#L+1]={'go',x};L[#L+1]={'pic','shut'..x[6]};L[#L+1]={'gate',x[6]};L[#L+1]={'wait',1};L[#L+1]={'pic','half'..x[6]};L[#L+1]={'wait',7};L[#L+1]={'look','after gate'};L[#L+1]={'walk',2.5,'through the gate'};L[#L+1]={'pic','open'..x[6]} end
local wl;local i,t,w,from,low=0,nil,nil,nil,0
local function step(n) i=i+1;local e=L[i];if not e then print('TRY over');t=1e18 return end;local k=e[1];t=n+.6
 if k=='go' then core.sendGlobalEvent('ArGo',e[2]);t=n+2.2 elseif k=='look' then core.sendGlobalEvent('ArLook',e[2]) elseif k=='pic' then print('TRY PICTURE '..e[2]);t=n+.8
 elseif k=='gate' then core.sendGlobalEvent('ArGate',e[2]) elseif k=='wait' then t=n+e[2] elseif k=='walk' then w=e[3];from=self.position;low=self.position.z;t=n+e[2] end end
return{engineHandlers={onFrame=function() if I.UI.getMode() then I.UI.setMode() end;local n=core.getRealTime();if not t then t=n+14 end;if i==0 and math.floor(n*2)~=wl then wl=math.floor(n*2);core.sendGlobalEvent('ArWake') end;I.Controls.overrideMovementControls(true)
 if w then low=math.min(low,self.position.z);self.controls.movement=1;self.controls.run=true end
 if n<t then return end
 if w then self.controls.movement=0;local d=self.position-from;print('GT walk',w,'went',math.floor(math.sqrt(d.x*d.x+d.y*d.y)),'z from',math.floor(from.z),'lowest',math.floor(low),'to',math.floor(self.position.z),d.z>60 and 'THROWN UP' or low<from.z-150 and 'FELL' or 'ok');w=nil end
 step(n) end}}
