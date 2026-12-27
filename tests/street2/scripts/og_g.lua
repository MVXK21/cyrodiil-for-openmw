local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types')
return{eventHandlers={OpAt=function(d) world.mwscript.getGlobalVariables(world.players[1]).gamehour=12
 world.players[1]:teleport(world.getExteriorCell(math.floor(d[1]/4096),math.floor(d[2]/4096),world.getCellById(core.getFormId('CyrodiilWorld.esm',0x023777))),util.vector3(d[1],d[2],d[3]),{rotation=util.transform.rotateZ(d[4])*util.transform.rotateX(d[5] or 0)}) end,
 OpClear=function(d) for _,a in ipairs(world.activeActors) do if a.type~=types.Player and (a.position-util.vector3(d[1],d[2],a.position.z)):length()<700 then a.enabled=false end end end}}
