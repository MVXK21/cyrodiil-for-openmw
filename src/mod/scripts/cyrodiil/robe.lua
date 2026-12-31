-- Puts on a robe (and an amulet) that spawner.lua or council.lua has given to somebody from an older save
local self=require('openmw.self');local types=require('openmw.types');local robe,amulet,t=nil,nil,0
local SLOT=types.Actor.EQUIPMENT_SLOT
return{engineHandlers={onInit=function(d) robe,amulet=d and d.robe,d and d.amulet end,onUpdate=function(dt)
  t=t+dt;if not robe or t<.2 then return end
  local e=types.Actor.getEquipment(self);local bag=types.Actor.inventory(self);local i=bag:find(robe);local a=amulet and bag:find(amulet)
  if i then e[SLOT.Robe]=i;if a then e[SLOT.Amulet]=a end;types.Actor.setEquipment(self,e);robe=nil elseif t>5 then robe=nil end end,
 onSave=function() return{robe=robe,amulet=amulet} end,onLoad=function(d) robe,amulet=d and d.robe,d and d.amulet end}}
