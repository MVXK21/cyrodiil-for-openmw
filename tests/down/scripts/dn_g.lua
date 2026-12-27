local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local stop
return{eventHandlers={DnGo=function(e) local c=world.getCellById(core.getFormId('CyrodiilWorld.esm',e[4]));if c.isExterior then c=world.getExteriorCell(math.floor(e[1]/4096),math.floor(e[2]/4096),c) end
 world.players[1]:teleport(c,util.vector3(e[1],e[2],e[3]),{rotation=util.transform.rotateZ(e[5])}) end,DnRun=function(d) stop=core.getSimulationTime()+d;world.unpause('dn') end},
 engineHandlers={onUpdate=function() if stop and core.getSimulationTime()>=stop then stop=nil;world.pause('dn');print('GT stopped at',core.getSimulationTime());world.players[1]:sendEvent('DnStopped') end end}}
