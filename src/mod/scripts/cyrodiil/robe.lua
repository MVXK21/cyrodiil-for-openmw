-- Puts on a robe that spawner.lua has given to somebody from an older save
local self=require('openmw.self');local types=require('openmw.types');local robe,t=nil,0
return{engineHandlers={onInit=function(d) robe=d and d.robe end,onUpdate=function(dt)
  t=t+dt;if not robe or t<.2 then return end
  local e=types.Actor.getEquipment(self);local i=types.Actor.inventory(self):find(robe);if i then e[types.Actor.EQUIPMENT_SLOT.Robe]=i;types.Actor.setEquipment(self,e);robe=nil elseif t>5 then robe=nil end end,
 onSave=function() return{robe=robe} end,onLoad=function(d) robe=d and d.robe end}}
