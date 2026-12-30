local core=require('openmw.core');local self=require('openmw.self');local I=require('openmw.interfaces');local t0,i=nil,1;local go=false;local asked,told,n0
local G=function(n,a) return function() core.sendGlobalEvent(n,a) end end;local pic=function(n) return function() print('TRY PICTURE '..n) end end
local S,t={},6;local function add(d,f) t=t+d;S[#S+1]={t,f} end;local frames,since=0,0
local where=function(w) return function() local p=self.position;print(('TRY %s at %d %d %d'):format(w,p.x,p.y,p.z)) end end
add(1,pic('u_stairs'));add(.6,G('UIn',{0x30425,1628,2225,6875,math.pi}));add(2.5,function() go=true end);add(3.5,function() go=false end);add(.1,where('stairs, wanted below 6690'))
add(.5,G('UIn',{0x2c177,-99,-46,-235,0}));add(5,G('URobes','archives'));add(.2,pic('u_archives'))
add(.5,G('UVvar',{21400,-101500,130,1.2}));add(8,G('UCap','early'));add(6,G('UCap','late'));add(3,pic('u_captain'));add(1,G('UCap','later'))
add(.5,G('UOut',{28640,71300,3690,math.pi}));add(9,pic('u_gate'));add(.3,function() frames=0;since=core.getRealTime() end);add(6,function() print(('TRY frames %.1f'):format(frames/(core.getRealTime()-since))) end)
add(.2,function() go=true end);add(5,function() go=false end);add(.1,where('after the gate, wanted y below 70700'));add(.2,pic('u_gate2'))
add(1.5,function() print('TRY over') end)
return{engineHandlers={onUpdate=function() if I.Controls then I.Controls.overrideMovementControls(true) end;self.controls.movement=go and 1 or 0;self.controls.run=false end,
 onFrame=function() frames=frames+1;local n=core.getRealTime();n0=n0 or n
  if core.isWorldPaused() then if n-n0>6 and not asked then asked=true;print('TRY CLICK 640 375 resume') elseif n-n0>14 and not told then told=true;core.sendGlobalEvent('Resume') end return end
  if asked and not told then told=true;print('TRY DONE resume') end
  if I.UI.getMode() then I.UI.setMode() end;t0=(t0 or 0)+math.min(core.getRealFrameDuration(),.12);while S[i] and t0>S[i][1] do local ok,e=pcall(S[i][2]);if not ok then print('TRY BAD',e) end;i=i+1 end end}}
