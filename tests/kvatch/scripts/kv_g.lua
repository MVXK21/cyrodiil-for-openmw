local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core')
return{eventHandlers={KvGo=function(e) local c=world.getCellById(core.getFormId('CyrodiilWorld.esm',e[4]));world.players[1]:teleport(world.getExteriorCell(math.floor(e[1]/4096),math.floor(e[2]/4096),c),util.vector3(e[1],e[2],e[3])) end,
 KvWho=function(n) local l={};for _,a in ipairs(world.activeActors) do l[#l+1]=a.recordId end;print('GT '..n,#l,table.concat(l,' ')) end}}
