local core=require('openmw.core');local I=require('openmw.interfaces');local t0,i=nil,1;local S,t={},0;local function add(d,f) t=t+d;S[#S+1]={t,f} end
local function pic(n) return function() local s='';for _,w in ipairs({'Map','Inventory','Magic','Stats'}) do s=s..' '..w..'='..tostring(I.UI.isWindowVisible(w)) end;print('TRY '..n,I.UI.getMode(),s,'other map open',I.OtherMap.open());print('TRY PICTURE '..n) end end
local function mode(m,o) return function() I.UI.setMode(m,o) end end
add(9,pic('start'));add(.5,mode('Interface'));add(1.2,pic('morrowind'));add(.5,mode());add(.3,function() core.sendGlobalEvent('Stop') end)
for k=1,3 do add(k==1 and 12 or .6,mode('Interface'));add(1.2,pic('all'..k));add(.6,mode()) end
add(.6,mode('Interface',{windows={'Map'}}));add(1.2,pic('alone'));add(.6,mode());add(.6,pic('closed'));add(.6,mode('Interface'));add(1.2,pic('after'));add(.6,function() I.CyrodiilMap.enable(false);I.UI.setMode() end);add(.6,mode('Interface'));add(1.2,pic('switchedoff'));add(.6,function() print('TRY over') end)
return{engineHandlers={onFrame=function() local n=core.getRealTime();t0=t0 or n;while S[i] and n-t0>S[i][1] do local ok,e=pcall(S[i][2]);if not ok then print('TRY BAD',e) end;i=i+1 end end}}
