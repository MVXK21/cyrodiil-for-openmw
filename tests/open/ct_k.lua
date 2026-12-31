local self=require('openmw.self');local types=require('openmw.types');local n=0
return{engineHandlers={onUpdate=function() n=n+1;if n==3 then types.Actor.stats.dynamic.health(self).current=0 end end}}
