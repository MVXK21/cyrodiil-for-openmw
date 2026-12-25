local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core')
return{eventHandlers={At=function(d) world.players[1]:teleport(world.getExteriorCell(math.floor(d[1]/4096),math.floor(d[2]/4096),world.getCellById(core.getFormId('CyrodiilWorld.esm',0x003497))),util.vector3(d[1],d[2],d[3]),{rotation=util.transform.rotateZ(d[4])}) end}}
