local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core')
return{eventHandlers={At=function(s) local c=world.getCellById(core.getFormId('CyrodiilWorld.esm',tonumber(s[2],16)));world.players[1]:teleport(c,util.vector3(s[4],s[5],s[6]),{rotation=util.transform.rotateZ(math.atan2(s[7]-s[4],s[8]-s[5]))}) end}}
