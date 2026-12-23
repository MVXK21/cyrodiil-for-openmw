-- Normal player camera: goes to each place, waits, and reports the frame rate of the last 10 of 35 seconds. The first place is Balmora, for comparison.
local core=require('openmw.core');local self=require('openmw.self');local nearby=require('openmw.nearby');local I=require('openmw.interfaces');local N=5;local t0,k,ts,fr=nil,0,0,{}
return{engineHandlers={onFrame=function() local now=core.getRealTime();t0=t0 or now;if I.UI.getMode() then I.UI.setMode() end
 if k==0 and now-t0<20 then return end
 if k==0 or now-ts>35 then if #fr>5 then table.sort(fr);print(string.format('FPS %d %s median %.0f slowest5%% %.0f actors %d',k,self.cell.name,1/fr[math.floor(#fr/2)],1/fr[math.max(1,math.floor(#fr*.95))],#nearby.actors)) end
  if k<N then k=k+1;ts=now;fr={};core.sendGlobalEvent('Fps',k) else ts=now+1e6 end return end
 if now-ts>25 then fr[#fr+1]=core.getRealFrameDuration() end end}}
