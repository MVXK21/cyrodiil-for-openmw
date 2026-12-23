local world=require('openmw.world');local util=require('openmw.util');local L=require('scripts.ints');local t,i,pre=0,0,nil
return{engineHandlers={onUpdate=function(dt) t=t+dt;local p=world.players[1];if not p or t<3.5 then return end;t=0
 if not pre then for k=1,#world.cells do local x=world.cells[k];if x and tostring(x.id):find('FormId') then pre=tostring(x.id):gsub('%x%x%x%x%x%x$','');break end end end
 if i>0 and L[i] then local low=0;local s={};for _,a in ipairs(world.activeActors) do s[#s+1]=a.recordId;if a.position.z<-20000 then low=low+1 end end;print('INT',L[i][2],'expected',L[i][3],'got',#s-1,'fell',low,table.concat(s,' ',1,math.min(5,#s))) end
 i=i+1;local h=L[i];if h then p:teleport(world.getCellById(pre..h[1]),util.vector3(h[4],h[5],h[6]+20)) end end}}
