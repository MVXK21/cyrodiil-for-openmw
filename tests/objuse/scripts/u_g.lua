local world=require('openmw.world');local types=require('openmw.types');local util=require('openmw.util');local D=require('scripts.cyrodiil.objects_data');local pre
local function num(id) return ('000000'..(tostring(id):match('0x(%x+)') or '')):sub(-6):lower() end
local function cell(id) if not pre then for k=1,#world.cells do local x=world.cells[k];if x and tostring(x.id):find('FormId') then pre=tostring(x.id):gsub('%x%x%x%x%x%x$','');break end end end;return world.getCellById(pre..id) end
local last,door
local function here(ty,ok) for _,o in ipairs(world.players[1].cell:getAll(types[ty])) do if o.enabled and (not ok or ok(o)) then return o end end end
local E={}
E.UGo=function(id) local c=cell(id);local o=c:getAll(types.ESM4Container)[1];world.players[1]:teleport(c,o.position+util.vector3(0,0,30),{onGround=true}) end
E.ULockDoor=function(key) -- a locked door that needs a key (or not), used from afar
 local p=world.players[1];for k=1,#world.cells do local c=world.cells[k];if c and tostring(c.id):find('FormId') and not c.isExterior then for _,o in ipairs(c:getAll(types.ESM4Door)) do local l=D.locks[num(o.id)];if l and types.ESM4Door.isTeleport(o) and l[1]>=30 and l[1]<=80 and (l[2]~='')==key and not types.ESM4Door.destCell(o).isExterior then door=o;print('GT locked door',num(o.id),l[1],l[2],'from',c.name);return end end end end end
E.UDoor=function(w) local p=world.players[1];local c=p.cell;door:activateBy(p);p:sendEvent('UWhere',w) end
E.UPicks=function(n) local p=world.players[1];world.createObject('pick_apprentice_01',n):moveInto(types.Actor.inventory(p)) end
E.UKey=function() local p=world.players[1];world.createObject(D.locks[num(door.id)][2],1):moveInto(types.Actor.inventory(p)) end
E.UBook=function() last=here('ESM4Book',function(o) return D.items[num(o.recordId)] end);print('GT book',last and D.items[num(last.recordId)]);if last then last:activateBy(world.players[1]) end end
E.UBookState=function(w) print('GT',w,'book still lying there',last.enabled) end
E.UPlant=function() for x=-6,6 do local c=world.getExteriorCell(18+x,-20,cell('005fc6'));for _,o in ipairs(c:getAll(types.ESM4Flora)) do local f=D.flora[num(o.recordId)];if f and f[1]~='' then for _=1,2 do o:activateBy(world.players[1]) end;pl=(pl or 0)+1;if pl==8 then print('GT plants tried',pl);return end end end end;print('GT BAD no plant') end
E.UBed=function() local b=here('ESM4Furniture',function(o) return D.beds[num(o.recordId)] end);print('GT bed',b and b.recordId);if b then b:activateBy(world.players[1]) end end
E.UDrops=function(w) local p=world.players[1];local k=num(p.cell.id);local want,have=0,0;for _ in (D.drops[k] or ''):gmatch('[^;]+') do want=want+1 end
 for _,n in ipairs({'Clothing','Apparatus','Miscellaneous','Armor'}) do for _,o in ipairs(p.cell:getAll(types[n])) do if o.recordId:find('^cyo_') then have=have+1 end end end;print('GT',w,'placed by the script',have,'of',want) end
E.URot=function() local n=0;for k=1,#world.cells do local c=world.cells[k];if c and tostring(c.id):find('FormId') and not c.isExterior then for _,o in ipairs(c:getAll(types.ESM4Miscellaneous)) do local z,y,x=o.rotation:getAnglesZYX();if math.abs(x)>.2 and math.abs(y)>.2 and math.abs(z)>.2 then n=n+1;print(string.format('GT turned %s %.3f %.3f %.3f',num(o.id),x,y,z));
 local T=util.transform;local a=T.rotateX(x)*T.rotateY(y)*T.rotateZ(z);local z2,y2,x2=a:getAnglesZYX();print(string.format('GT mine %.3f %.3f %.3f  other way %.3f',x2,y2,z2,(select(3,(T.rotateZ(z)*T.rotateY(y)*T.rotateX(x)):getAnglesZYX()))));if n>2 then return end end end end end end
return{eventHandlers=E}
