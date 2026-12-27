local world=require('openmw.world');local types=require('openmw.types');local L=require('scripts.list');local picks,last,again;local i,t,pre,state,ok,bad=0,-8,nil,'next',0,0
local function id(o) return ('000000'..tostring(o.id):match('%x+$')):sub(-6):lower() end
local function result(w) bad=bad+1;print('GT BAD',L[i].door,w);state='next' end
return{engineHandlers={onUpdate=function(dt) t=t+dt;local p=world.players[1];if not p or t<0 then return end
 if not pre then for k=1,#world.cells do local x=world.cells[k];if x and tostring(x.id):find('FormId') then pre=tostring(x.id):gsub('%x%x%x%x%x%x$','');break end end end
 local e=L[i]
 if state=='next' then i=i+1;e=L[i];if not e then print('GT finished good',ok,'bad',bad);t=-1e9;return end
  local c=world.getCellById(pre..e.cell);if e.at then c=world.getExteriorCell(e.at[1],e.at[2],c) end
  local door;for _,o in ipairs(c:getAll(types.ESM4Door)) do if id(o)==e.door then door=o end end
  if not door then return result('door not found') end
  local good,err=pcall(function() if not picks then picks=true;world.createObject('pick_master',99):moveInto(types.Actor.inventory(p)) end;door:activateBy(p) end);if not good then return result(tostring(err)) end
  state='wait';t=0;last=door;again=0
 elseif state=='wait' and t>.35 then local v=p.position
  if e.out and p.cell.isExterior and math.abs(v.x-e.x)<300 and math.abs(v.y-e.y)<300 and math.abs(v.z-e.z)<150 or not e.out and id(p.cell)==e.to then ok=ok+1;state='next';if i%20==0 then print('GT at',i,'good',ok,'of',#L) end
  elseif t>1.5 and again<4 then again=again+1;t=.4;last:activateBy(p)
  elseif t>5 then result(('ended at %s %d %d %d wanted %d %d %d'):format(p.cell.name,v.x,v.y,v.z,e.x,e.y,e.z)) end end end}}
