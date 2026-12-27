local core=require('openmw.core');local I=require('openmw.interfaces')
local start,asked;local function resume() -- a save in the big list waits for a click on "Ready to resume?"
  local n=core.getRealTime();start=start or n
  if core.isWorldPaused() then if n-start>8 and not asked then asked=true;print('TRY CLICK 640 375 resume') end;if n-start>25 then core.sendGlobalEvent('Resume') end elseif asked then asked=nil;start=1e9;print('TRY DONE resume') end end
return{engineHandlers={onFrame=function() resume();if I.UI.getMode() then I.UI.setMode() end end}}
