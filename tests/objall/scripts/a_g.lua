-- Every item record can be created, every kind of container can be opened, every thing the script places can be placed.
local world=require('openmw.world');local types=require('openmw.types');local util=require('openmw.util');local D=require('scripts.cyrodiil.objects_data')
local t,phase,pre,list,i=-6,0,nil,{},1;local bad=0;local T0
local function num(id) return ('000000'..(tostring(id):match('0x(%x+)') or '')):sub(-6):lower() end
local function err(...) bad=bad+1;if bad<40 then print('GT BAD',...) end end
return{engineHandlers={onUpdate=function(dt) t=t+dt;local p=world.players[1];if not p or t<0 or world.isWorldPaused() then return end
 if phase==0 then
  for k=1,#world.cells do local x=world.cells[k];if x and tostring(x.id):find('FormId') then pre=tostring(x.id):gsub('%x%x%x%x%x%x$','');break end end
  local ids,n={},0;local function add(s) for id in s:gmatch('[^+]+') do ids[id]=true end end
  for _,v in pairs(D.items) do add(v) end;for _,f in pairs(D.flora) do add(f[1]) end;for _,l in pairs(D.lists) do for _,e in ipairs(l[3]) do if e[2]:sub(1,1)~='*' then add(e[2]) elseif not D.lists[e[2]] then err('list missing',e[2]) end end end
  for _,s in pairs(D.drops) do for id in s:gmatch('(cyo_[^,]+),') do add(id) end end
  local kinds={};for id in pairs(ids) do local ok,o=pcall(world.createObject,id,1);if ok then n=n+1;kinds[tostring(o.type)]=(kinds[tostring(o.type)] or 0)+1;o:remove() else err('record',id) end end
  print('GT records created',n,'bad',bad);phase=1
  local per={};for k=1,#world.cells do local c=world.cells[k];if c and tostring(c.id):find('FormId') and not c.isExterior then for _,o in ipairs(c:getAll(types.ESM4Container)) do local b=num(o.recordId);if D.boxes[b] and not per[b] then per[b]=true;list[#list+1]=o end end end end
  print('GT kinds of containers found indoors',#list);T0=world.getSimulationTime();return end
 if phase==1 then
  t=-.08;for _=1,1 do local o=list[i];if not o then break end;i=i+1;local ok,e=pcall(function() o:activateBy(p) end);if not ok then err('container',o.recordId,e) end end
  if i>#list then phase=2;t=-1;i=0 end;return end
 if phase==2 then phase=3;local full,empty=0,0;local seen={};for k=1,#list do local c=list[k].cell;if not seen[c.id] then seen[c.id]=true;local found;for _,b in ipairs(c:getAll(types.Container)) do if b.recordId:find('^cyo_box') then found=true;if #types.Container.content(b):getAll()>0 then full=full+1 else empty=empty+1 end end end end end
  local lock,miss=0,0;for k=1,#list do local b=D.boxes[num(list[k].recordId)][1];local got;for _,x in ipairs(list[k].cell:getAll(types.Container)) do if x.recordId==b and (x.position-list[k].position-util.vector3(0,0,-20000)):length()<5 then got=true end end;if not got then if D.locks[num(list[k].id)] then lock=lock+1 else miss=miss+1;if miss<12 then print('GT not opened',num(list[k].id),b,list[k].cell.name,list[k].enabled) end end end end;print('GT not opened: locked',lock,'for another reason',miss)
  print('GT containers with something in them',full,'empty',empty,'bad',bad);print('GT finished') end end}}
