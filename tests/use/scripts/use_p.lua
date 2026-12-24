local I=require('openmw.interfaces');local self=require('openmw.self');local types=require('openmw.types');local core=require('openmw.core');local last='none'
return{engineHandlers={onFrame=function() local m=I.UI.getMode();if m then last=tostring(m);I.UI.setMode() end end},
 eventHandlers={UReset=function() last='none' end,ULook=function(what) core.sendGlobalEvent('USaw',{what,last,#types.Actor.inventory(self):getAll()});last='none' end}}
