local I=require('openmw.interfaces');local core=require('openmw.core');local t0,n0
return{engineHandlers={onFrame=function() if I.UI.getMode() then I.UI.setMode() end;local n=core.getRealTime();t0=t0 or n;if n-t0<12 and math.floor(n*2)~=n0 then n0=math.floor(n*2);core.sendGlobalEvent('ReWake') end end},
eventHandlers={RePic=function(w) print('TRY PICTURE '..w) end,ReOver=function() print('TRY over') end}}
