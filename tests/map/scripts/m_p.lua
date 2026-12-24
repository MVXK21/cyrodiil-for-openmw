-- The map window: places, large size, zoom, interiors, saving.
local core=require('openmw.core');local self=require('openmw.self');local I=require('openmw.interfaces');local t0,i=nil,1
local function pic(n) return function() local s='';for _,w in ipairs({'Map','Inventory','Magic','Stats'}) do s=s..' '..w..'='..tostring(I.UI.isWindowVisible(w)) end;print('TRY',n,s,self.cell.name,self.position,'pitch',self.rotation:getPitch());print('TRY PICTURE '..n) end end
local function mode(m,o) return function() I.UI.setMode(m,o) end end
local S,t={},0;local function add(d,f) t=t+d;S[#S+1]={t,f} end
add(9,function() core.sendGlobalEvent('Stop') end);add(12,pic('quay'));add(1,mode('Interface'));add(1.5,pic('small'))
add(1,function() print('TRY CLICK 1235 24 large') end);add(4,pic('large'));add(1,mode());add(1,mode('Interface'));add(1,pic('again'));add(1,mode())
add(1,function() print('TRY','names',(function() local s='';for k,v in pairs(I.UI.getWindowsForMode('Interface')) do s=s..tostring(k)..':'..tostring(v)..' ' end;return s end)()) end);add(1,function() print('TRY over') end)
return{engineHandlers={onFrame=function() local n=core.getRealTime();t0=t0 or n;while S[i] and n-t0>S[i][1] do local ok,e=pcall(S[i][2]);if not ok then print('TRY BAD',e) end;i=i+1 end end}}
