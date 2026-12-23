local world=require('openmw.world');local util=require('openmw.util');local L=require('scripts.hops');local t,i,pre=0,0,nil
return{engineHandlers={onUpdate=function(dt) t=t+dt;local p=world.players[1];if not p or t<2.5 then return end;t=0
 if not pre then for k=1,#world.cells do local x=world.cells[k];if x and tostring(x.id):find('FormId') then pre=tostring(x.id):gsub('%x%x%x%x%x%x$','');break end end end
 print('HOP done',i,p.cell.name,tostring(p.cell.worldSpaceId):sub(-5),'actors',#world.activeActors);i=i+1;local h=L[(i-1)%#L+1]
 local c=world.getExteriorCell(math.floor(h[1]/4096),math.floor(h[2]/4096),world.getCellById(pre..h[4]));p:teleport(c,util.vector3(h[1],h[2],h[3]),{onGround=true}) end}}
