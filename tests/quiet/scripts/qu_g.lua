local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core')
return{eventHandlers={Resume=function() for tag in pairs(world.getPausedTags()) do world.unpause(tag) end end,
 QuGo=function(e) local c=type(e[4])=='string' and world.getCellByName(e[4]) or world.getExteriorCell(math.floor(e[1]/4096),math.floor(e[2]/4096),world.getCellById(core.getFormId('CyrodiilWorld.esm',e[4])));world.players[1]:teleport(c,util.vector3(e[1],e[2],e[3]),{onGround=e[5],rotation=util.transform.rotateZ(e[6] or 0)}) end}}
