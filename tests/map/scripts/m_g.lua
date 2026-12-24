local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core')
return{eventHandlers={Stop=function() world.players[1]:teleport('Imperial City Waterfront',util.vector3(0,0,0)) end,
 City=function(d) world.players[1]:teleport(world.getExteriorCell(math.floor(d[2]/4096),math.floor(d[3]/4096),world.getCellById(core.getFormId('CyrodiilWorld.esm',d[1]))),util.vector3(d[2],d[3],d[4]),{onGround=true}) end}}
