local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core')
return{eventHandlers={Resume=function() for tag in pairs(world.getPausedTags()) do world.unpause(tag) end end,
 At=function(d) world.mwscript.getGlobalVariables(world.players[1]).gamehour=12;world.players[1]:teleport(world.getExteriorCell(math.floor(d[1]/4096),math.floor(d[2]/4096),world.getCellById(core.getFormId('CyrodiilWorld.esm',d[5]))),util.vector3(d[1],d[2],d[3]),{rotation=util.transform.rotateZ(d[4]),onGround=true}) end}}
