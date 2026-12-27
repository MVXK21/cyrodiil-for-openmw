local core=require('openmw.core');local self=require('openmw.self');local types=require('openmw.types');local I=require('openmw.interfaces');local fly,go=false,false
return{eventHandlers={CypReady=function() core.sendGlobalEvent('PiReady') end,PiFly=function(v) fly=v end,PiGo=function(v) go=v end},engineHandlers={onUpdate=function()
 if I.UI.getMode() then I.UI.setMode() end;local e=types.Actor.activeEffects(self);local m=e:getEffect('levitate');m=m and m.magnitude or 0;if fly and m<200 then e:modify(200,'levitate') end
 types.Actor.stats.attributes.speed(self).base=fly and 150 or 60;if I.Controls then I.Controls.overrideMovementControls(true) end;self.controls.movement=go and 1 or 0;self.controls.run=true end}}
