local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core')
return{eventHandlers={FlGo=function(e) local c=world.getCellById(core.getFormId('CyrodiilWorld.esm',e[4]));if c.isExterior then c=world.getExteriorCell(math.floor(e[1]/4096),math.floor(e[2]/4096),c) end
 world.players[1]:teleport(c,util.vector3(e[1],e[2],e[3]),{rotation=util.transform.rotateZ(e[5])}) end}}
