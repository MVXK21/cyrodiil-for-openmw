local self=require('openmw.self');local I=require('openmw.interfaces')
return{eventHandlers={FoLevel=function(n) self.type.stats.level(self).current=n end},engineHandlers={onFrame=function() if I.UI.getMode() then I.UI.setMode() end end}}
