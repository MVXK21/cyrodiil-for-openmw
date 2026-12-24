-- Opens and closes the inventory over and over in Cyrodiil, in every way the game knows, and looks which windows are there.
local core=require('openmw.core');local self=require('openmw.self');local I=require('openmw.interfaces');local t0,s,n,due,bad=nil,0,0,0,0
return{engineHandlers={onFrame=function() local now=core.getRealTime();t0=t0 or now;local t=now-t0
 if s==0 and t>9 then s=1;core.sendGlobalEvent('Stop');due=t+12 end
 if s==1 and t>due then n=n+1;if n>120 then s=3;print('GT opened',n-1,'bad',bad);print('GT finished') return end
  if n%3==0 then I.UI.setMode('Journal') elseif n%3==1 then I.UI.setMode('Dialogue') I.UI.setMode() end
  I.UI.setMode('Interface');s=2;due=t+.05+(n%7)*.03 return end
 if s==2 and t>due then local v=I.UI.isWindowVisible;if v('Map') or not(v('Inventory') and v('Magic') and v('Stats')) then bad=bad+1;if bad<6 then print('GT BAD',n,'Map',v('Map'),'Inventory',v('Inventory'),'Magic',v('Magic'),'Stats',v('Stats'),I.UI.getMode()) end end
  I.UI.setMode();s=1;due=t+.02+(n%5)*.04 end end}}
