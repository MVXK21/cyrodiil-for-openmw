local I=require('openmw.interfaces');local core=require('openmw.core');local self=require('openmw.self')
local n=0
return{engineHandlers={onFrame=function() n=n+1;if n%10==0 and I.UI and I.UI.getMode() then I.UI.setMode() end end}}
