-- What happens when the player uses Oblivion's own chests, beds, books and items? Three of each kind in the Bravil and Leyawiin guild halls and houses.
local world=require('openmw.world');local types=require('openmw.types');local t,step,pre=-6,0,nil;local todo={}
return{engineHandlers={onUpdate=function(dt) t=t+dt;local p=world.players[1];if not p or t<0 then return end;t=-.4
 if not pre then
  for k=1,#world.cells do local x=world.cells[k];if x and tostring(x.id):find('FormId') then pre=tostring(x.id):gsub('%x%x%x%x%x%x$','');break end end
  local c=world.getCellById(pre..'030531');p:teleport(c,require('openmw.util').vector3(4,-218,20));t=-3;return end
 if #todo==0 and step==0 then local n={}
  for name,ty in pairs(types) do if name:find('^ESM4') then local ok,l=pcall(function() return p.cell:getAll(ty) end);if ok then for _,o in ipairs(l) do n[name]=(n[name] or 0)+1;if n[name]<=3 and name~='ESM4Static' and name~='ESM4Door' and name~='ESM4Light' then todo[#todo+1]={name,o} end end end end end
  for k,v in pairs(n) do print('GT in the room',k,v) end end
 if step>0 and todo[step] and not todo[step][4] then todo[step][4]=true;p:sendEvent('ULook',step);return end
 step=step+1;if step==1 then p:sendEvent('UReset') end;local e=todo[step];if not e then if step==#todo+1 then print('GT finished') end;return end
 local ok,err=pcall(function() e[2]:activateBy(p) end);if not ok then print('GT',e[1],'error',err) end
 e[3]=e[2].count end},
 eventHandlers={USaw=function(a) local e=todo[a[1]];print('GT used',e[1],tostring(e[2].recordId),'window',a[2],'things carried',a[3],'still there',e[2]:isValid() and e[2].count) end}}
