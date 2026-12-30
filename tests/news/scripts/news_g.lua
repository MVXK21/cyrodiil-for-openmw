-- The news of 0.7.3: robes of the mages, display cases, the stairs in Cheydinhal. pictures.ps1 -name news -secs 150
local world=require('openmw.world');local types=require('openmw.types');local util=require('openmw.util');local core=require('openmw.core');local D=require('scripts.cyrodiil.objects_data');local P=require('scripts.cyrodiil.places')
local V=util.vector3;local function num(id) return ('000000'..(tostring(id):match('0x(%x+)') or '')):sub(-6):lower() end
local function cell(n) return world.getCellById(core.getFormId('CyrodiilWorld.esm',n)) end
local case,E={},{}
local function look(p,c,at,from) local d=at-from;local yaw=math.atan2(d.x,d.y);local pitch=-math.atan2(d.z,math.sqrt(d.x*d.x+d.y*d.y));p:teleport(c,from-V(0,0,115),{rotation=util.transform.rotateZ(yaw)*util.transform.rotateX(pitch)}) end
E.NGo=function(d) local p=world.players[1];local c=cell(d[1]);local at=d[2] and V(d[2],d[3],d[4]);if not at then for _,o in ipairs(c:getAll(types.ESM4Door)) do if types.ESM4Door.isTeleport(o) then local t=types.ESM4Door.destDoor and nil;at=o.position end end end
  p:teleport(c,at,{rotation=util.transform.rotateZ(d[5] or 0),onGround=not d[2]}) end
E.NRobes=function(w) local n,ok=0,0;local face;for _,a in ipairs(world.activeActors) do local r=P.robes[a.recordId];if r then n=n+1;local e=types.Actor.getEquipment(a,types.Actor.EQUIPMENT_SLOT.Robe);if e and e.recordId==r then ok=ok+1;face=face or a else print('TRY BAD no robe',a.recordId,e and e.recordId) end
   for s,i in pairs(types.Actor.getEquipment(a)) do if types.Armor.objectIsInstance(i) then print('TRY armor',a.recordId,i.recordId) end end end end
  print(('TRY %s robes %d of %d'):format(w,ok,n));if face then local f=face.rotation*V(0,130,0);look(world.players[1],face.cell,face.position+V(0,0,75),face.position+f+V(0,0,100)) end end
E.NCase=function(d) local p=world.players[1];local c=cell(d[1]);case={};for _,o in ipairs(c:getAll(types.ESM4Door)) do if D.cases[num(o.recordId)] then case[#case+1]=o end end;print('TRY cases',#case,'locked',(function() local n=0;for _,o in ipairs(case) do if D.locks[num(o.id)] then n=n+1 end end;return n end)())
  local o=case[d[2] or 1];case.one=o;local f=o.rotation*V(75,0,0);look(p,c,o.position+V(0,0,35),o.position+f+V(0,0,110)) end
E.NUse=function(w) local p=world.players[1];local o=case.one;if not o.enabled then for _,a in ipairs(o.cell:getAll(types.Activator)) do if a.recordId==D.cases[num(o.recordId)] and (a.position-o.position):length()<1 then o=a end end end;print('TRY use',w,o.recordId);o:activateBy(p) end
E.NState=function(w) local o=case.one;local n=0;for _,a in ipairs(o.cell:getAll(types.Activator)) do if a.recordId:find('^cya_open') and a.count>0 and a.enabled then n=n+1 end end;print('TRY case',w,'closed one there',o.enabled,'open ones there',n) end
return{eventHandlers=E}
