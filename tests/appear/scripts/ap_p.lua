local core=require('openmw.core');local I=require('openmw.interfaces');local t
local start,asked;local function resume() -- a save in the big list waits for a click on "Ready to resume?"
  local n=core.getRealTime();start=start or n
  if core.isWorldPaused() then if n-start>8 and not asked then asked=true;print('TRY CLICK 640 375 resume') end elseif asked then asked=nil;start=1e9;print('TRY DONE resume') end end
return{engineHandlers={onFrame=function() resume();if I.UI.getMode() then I.UI.setMode() end;if t then t=t+core.getRealFrameDuration();if t>3 then print('TRY PICTURE black');print('GT picture of the black screen');t=-1e9 end;if t<-1e8 and t>-1e9+1 then print('TRY over');t=nil end end end},
 eventHandlers={CypReady=function() core.sendGlobalEvent('ApReady') end,ApHold=function() t=0 end}}
