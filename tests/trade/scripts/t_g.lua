-- Shops as the player sees them: windows, buying with clicks, restocking after three days, saving.
local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types');local E={}
local function find(id) for _,a in ipairs(world.activeActors) do if a.recordId==id then return a end end end
local function chests(a) local l={};for _,c in ipairs(a.cell:getAll(types.Container)) do if c.owner.recordId==a.recordId and c.position.z<a.position.z-9000 then l[#l+1]=c end end;return l end
E.Go=function(d) world.players[1]:teleport(world.getCellById(core.getFormId('CyrodiilWorld.esm',d[1])),util.vector3(d[2],d[3],d[4]),{onGround=true}) end
E.Gold=function() world.createObject('gold_001',5000):moveInto(types.Actor.inventory(world.players[1])) end
E.Ask=function(m) local a=find(m[2]);if not a then print('TRY BAD not here',m[2]) return end;local p=world.players[1];world.players[1]:sendEvent('Open',{m[1],a}) end
E.Count=function(d) local a=find(d[1]);local l=chests(a);local n,k=0,0;for _,c in ipairs(l) do for _,i in ipairs(types.Container.content(c):getAll()) do n=n+i.count;k=k+1 end end;print('TRY stock',d[2],'chests',#l,'goods',n,'kinds',k,'their gold',types.Actor.getBarterGold(a),'my gold',types.Actor.inventory(world.players[1]):countOf('gold_001')) end
E.Empty=function(id) for _,c in ipairs(chests(find(id))) do for _,i in ipairs(types.Container.content(c):getAll()) do i:remove() end end end
E.Wait=function(h) world.advanceTime(h) end
return{eventHandlers=E}
