local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core')
return{eventHandlers={SkGo=function(d) local p=world.players[1]
 p:teleport(world.getExteriorCell(math.floor(d[1]/4096),math.floor(d[2]/4096),world.getCellById(core.getFormId('CyrodiilWorld.esm',0x023777))),util.vector3(d[1],d[2],d[3])) end}}
