local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types');local E={}
local function cell(e) if type(e[4])=='string' then return world.getCellByName(e[4]) end;if e[4]==0 then return world.getExteriorCell(math.floor(e[1]/8192),math.floor(e[2]/8192)) end
 local c=world.getCellById(core.getFormId('CyrodiilWorld.esm',e[4]));return e[5] and c or world.getExteriorCell(math.floor(e[1]/4096),math.floor(e[2]/4096),c) end
E.TeGo=function(e) world.players[1]:teleport(cell(e),util.vector3(e[1],e[2],e[3])) end
E.TeGive=function(id) world.createObject(id,3):moveInto(types.Actor.inventory(world.players[1])) end
E.Resume=function() for tag in pairs(world.getPausedTags()) do world.unpause(tag) end end
return{eventHandlers=E}
