local world=require('openmw.world');local core=require('openmw.core');local t=0
return{engineHandlers={onUpdate=function(dt) t=t+dt;if t<5 then return end;t=0;local p=world.players[1];local a,b=core.weather.getCurrent(p.cell),core.weather.getNext(p.cell);print('WX',p.cell.name,a and a.recordId,b and b.recordId,'actors',#world.activeActors);world.advanceTime(3) end}}
