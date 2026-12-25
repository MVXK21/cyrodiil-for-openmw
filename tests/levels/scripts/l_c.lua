local self=require('openmw.self');return{eventHandlers={Die=function() self.type.stats.dynamic.health(self).current=0 end}}
