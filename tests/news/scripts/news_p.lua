local core=require('openmw.core');local self=require('openmw.self');local I=require('openmw.interfaces');local types=require('openmw.types');local t0,i=nil,1;local go=false
local G=function(n,a) return function() core.sendGlobalEvent(n,a) end end;local pic=function(n) return function() print('TRY PICTURE '..n) end end
local S,t={},9;local function add(d,f) t=t+d;S[#S+1]={t,f} end
for _,h in ipairs({{'anvil',0x2d068},{'bravil',0x2ca2f},{'council',0x2c17a},{'chironasium',0x2c175},{'archives',0x2c177}}) do add(.5,G('NGo',{h[2]}));add(3.5,G('NRobes',h[1]));add(1.2,pic('robe_'..h[1])) end
for n=1,4 do add(1,G('NCase',{0x2c177,n}));add(1.5,pic('case'..n..'_closed'));add(.6,G('NState','before'));add(.1,G('NUse','open'));add(.8,G('NState','after opening'));add(.1,pic('case'..n..'_open'));add(.8,G('NUse','close'));add(.5,G('NState','after closing')) end
add(1,G('NGo',{0x30425,1628,2225,6875,math.pi}));add(2.5,pic('stairs'));add(.6,function() go=true end);add(1.2,pic('stairs_down'));add(2,function() go=false;print(('TRY stairs %s: %d %d height %d, wanted below 6690'):format(self.position.z<6690 and 'OK' or 'BAD',self.position.x,self.position.y,self.position.z)) end)
add(.2,function() go=true;self.controls.yawChange=math.pi end);add(2.5,function() go=false;print(('TRY stairs up %s height %d, wanted above 6860'):format(self.position.z>6860 and 'OK' or 'BAD',self.position.z)) end)
add(1,function() print('TRY over') end)
return{engineHandlers={onUpdate=function() if I.Controls then I.Controls.overrideMovementControls(true) end;self.controls.movement=go and 1 or 0;self.controls.run=false end,
 onFrame=function() if I.UI.getMode() then I.UI.setMode() end;local n=core.getRealTime();t0=t0 or n;while S[i] and n-t0>S[i][1] do local ok,e=pcall(S[i][2]);if not ok then print('TRY BAD',e) end;i=i+1 end end}}
