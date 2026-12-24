local world=require('openmw.world');local util=require('openmw.util');local pre
local function fmt() for k=1,#world.cells do local x=world.cells[k];if x and tostring(x.id):find('FormId') then return (tostring(x.id):gsub('%x%x%x%x%x%x$','')) end end end
return{eventHandlers={QCount=function() local n=0;for _,a in ipairs(world.activeActors) do if a.recordId=='cyx_wades_softly' then n=n+1 end end;print('QUEST Wades-Softly is here',n,'time(s)');print('QUEST over') end,
 QGo=function() local p=world.players[1];pre=pre or fmt();local x,y=92500,-143900
 p:teleport(world.getExteriorCell(math.floor(x/4096),math.floor(y/4096),world.getCellById(pre..'00615d')),util.vector3(x,y,300),{onGround=true}) end,
 QNear=function(id) for _,a in ipairs(world.activeActors) do if a.recordId==id then local p=world.players[1];p:teleport(a.cell,a.position+util.vector3(70,0,10));p:sendEvent('QTalk',a);return end end;print('QUEST BAD not there',id) end}}
