-- fight: attacks the player. weak: nearly dead, for a spell
local self=require('openmw.self');local types=require('openmw.types');local I=require('openmw.interfaces');local d,n=nil,0
return{engineHandlers={onInit=function(x) d=x end,onUpdate=function() n=n+1;if n~=3 or not d then return end;if d.what=='weak' then types.Actor.stats.dynamic.health(self).current=2 elseif d.what=='flee' then I.AI.removePackages() else self:enableAI(true);I.AI.startPackage({type='Combat',target=d.who}) end end}}
