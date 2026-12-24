-- Doors into places that were left out must be plain objects now, normal doors must still lead somewhere, and the quest places must load.
local world=require('openmw.world');local util=require('openmw.util');local types=require('openmw.types');local t,i,pre=-6,0,nil
-- cell, x, y, z, shut doors (none: only visit)
local L={{'086af7',12096,3040,1248,{'086bd6'}},{'01fb1e',1370,-192,9834,{'03c95d','084a17','084a16'}},{'02d944',3872,2048,7008,{'02e035'}},{'04a252',-1,-973,138,{'04a980'}},
 {'005fc6',70512,-56496,2896,{'0920a8'},true},{'02c12f',24712,56496,3537,{'06bed2'},true},{'015e27',4576,1856,-448},{'08eea8',1638,-2633,3953,nil,true},{'093e8e',7175,1046,7527},{'025b2d',1737,-2606,688,nil,true},{'01bb41',773,3714,531,nil,true}}
return{engineHandlers={onUpdate=function(dt) t=t+dt;local p=world.players[1];if not p or t<2.5 then return end;t=0
 if not pre then for k=1,#world.cells do local x=world.cells[k];if x and tostring(x.id):find('FormId') then pre=tostring(x.id):gsub('%x%x%x%x%x%x$','');break end end end
 local h=L[i]
 if h then local c=p.cell;local n,to=0,0
  for _,o in ipairs(c:getAll(types.ESM4Door)) do n=n+1;if types.ESM4Door.isTeleport(o) then to=to+1;if not types.ESM4Door.destCell(o) then print('GT BAD door without destination',tostring(o.id)) end end end
  print('GT cell',i,h[1],'inside',tostring(c.id):sub(-8),'doors',n,'leading elsewhere',to,'height',math.floor(p.position.z-h[4]))
  for _,s in ipairs(h[5] or {}) do local kind='NOT FOUND'
   for name,ty in pairs({static=types.ESM4Static,DOOR=types.ESM4Door}) do for _,o in ipairs(c:getAll(ty)) do if tostring(o.id):lower():find(s,1,true) then kind=name end end end
   print('GT',kind=='static' and 'ok' or 'BAD','shut door',s,'is',kind) end end
 i=i+1;h=L[i]
 if h then local c=world.getCellById(pre..h[1]);if h[6] then c=world.getExteriorCell(math.floor(h[2]/4096),math.floor(h[3]/4096),c) end;p:teleport(c,util.vector3(h[2],h[3],h[4]+40),{onGround=true}) elseif i==#L+1 then print('GT finished') end end}}
