-- OpenMW shows Oblivion's chests, beds, plants and loose items but does nothing with them. This does.
-- An item that is taken is hidden and its twin (records "CYO_..." in CyrodiilNPCs.omwaddon) goes into the bag. A chest gets a hidden Morrowind-format
-- container, filled from Oblivion's loot lists when it is opened for the first time. Clothes, alchemy tools, soul gems and keys are not shown by
-- OpenMW at all, so their twins are placed when the player first comes near. What happened is kept in the save.
local world=require('openmw.world');local types=require('openmw.types');local util=require('openmw.util');local core=require('openmw.core');local async=require('openmw.async');local I=require('openmw.interfaces')
local D=require('scripts.cyrodiil.objects_data');local P=require('scripts.cyrodiil.places');local CITY=require('scripts.cyrodiil.cities').at;local fill=require('scripts.cyrodiil.loot')
local filled,rent,bedOf={},{},{};for id,i in pairs(P.inns) do for _,b in ipairs(i.beds) do bedOf[b]=id end end -- filled: when, and with what. rent: innkeeper -> until when
local REFILL=(core.getGMST('iMonthsToRespawn') or 4)*30*86400 -- as in Morrowind, only containers marked for it, after four months
local boxes,taken,picked,unlocked,dropped={},{},{},{},{} -- by the number of the placed object; taken by cell; dropped by cell
local hiddenIn,timer,ready={},1,types.Container.records['cyo_box_chest']~=nil
local OFF=types.Player.OFFENSE_TYPE;local RADIUS,REGROW=2,3*86400 -- plants bear again after three days
local function num(id) return ('000000'..(tostring(id):match('0x(%x+)') or '')):sub(-6):lower() end
local function where(o) -- the cell as the lists name it
  local c=o.cell;if not c.isExterior then return num(c.id) end
  return num(c.worldSpaceId)..':'..math.floor(o.position.x/4096)..':'..math.floor(o.position.y/4096)
end
local function say(p,text) p:sendEvent('CypSay',text) end
-- owners
local function owners(o) local k=num(o.id);local n=D.refowner[k] or (not o.cell.isExterior and D.cellowner[num(o.cell.id)]);return n and D.owners[n] end
local function present(set) for _,a in ipairs(world.activeActors) do for _,id in ipairs(set) do if a.recordId==id then return a end end end end
-- the owner that OpenMW gets to know: who of them is here, else the first who exists (a city does not have soldiers of every kind)
local function ownerOf(set) local a=present(set);if a then return a.recordId end;for _,id in ipairs(set) do if types.NPC.records[id] then return id end end end
local function own(o,set) local id=set and ownerOf(set);if id then o.owner.recordId=id end end
local function crime(p,set,kind,value) return I.Crimes.commitCrime(p,{type=kind,victim=present(set),arg=value}).wasCrimeSeen end
local function value(id)
  for _,t in ipairs({types.Miscellaneous,types.Ingredient,types.Potion,types.Book,types.Weapon,types.Armor,types.Clothing,types.Apparatus,types.Light}) do local r=t.records[id];if r then return r.value end end
  return 0
end
local function give(p,ids,n) local v=0;for id in ids:gmatch('[^+]+') do world.createObject(id,n):moveInto(types.Actor.inventory(p));v=v+value(id)*n end;return v end
local function hide(o) o.enabled=false;local w=where(o);taken[w]=taken[w] or {};taken[w][num(o.id)]=o end
-- What belongs to somebody is not handed out: its twin takes its place for a moment and is picked up like anything in Morrowind. So OpenMW sees to the rest: witnesses, bounty, and the note of what was
-- stolen from whom, by which guards take it back and the owner knows it again.
local passOn=async:registerTimerCallback('CypPassOn',function(a) if a[1]:isValid() and a[1].count>0 then a[1]:activateBy(a[2]) end end) -- later, because what is activated while another activation is handled gets lost
local function steal(p,o,ids,n,set)
  for id in ids:gmatch('[^+]+') do local t=world.createObject(id,n);own(t,set);t:teleport(o.cell,o.position,{rotation=o.rotation});async:newSimulationTimer(.05,passOn,{t,p}) end
end
-- locks. The odds are Morrowind's: security, agility and luck, the pick and how tired one is
local function unlock(o,l) unlocked[num(o.id)]=true;unlocked[l[3]]=true end
local function locked(o,p)
  local k=num(o.id);local l=D.locks[k];if not l or unlocked[k] then return false end
  local inv=types.Actor.inventory(p);local S,A=types.Actor.stats,types.Actor.stats.attributes
  if l[2]~='' and inv:countOf(l[2])>0 then unlock(o,l);core.sound.playSound3d('Open Lock',p);say(p,'Opened with a key.');return false end
  local spell=types.Actor.getSelectedSpell(p) -- an Open spell that is ready is cast on the lock
  if spell then for _,e in ipairs(spell.effects) do if e.id=='open' and S.dynamic.magicka(p).current>=spell.cost then
    S.dynamic.magicka(p).current=S.dynamic.magicka(p).current-spell.cost
    if e.magnitudeMax>=l[1] then unlock(o,l);core.sound.playSound3d('Open Lock',p);say(p,'Opened by magic.');return false end
    core.sound.playSound3d('Open Lock Fail',p);say(p,'The spell is too weak for this lock.');return true end end end
  local pick,q;for _,i in ipairs(inv:getAll(types.Lockpick)) do local r=types.Lockpick.record(i);if not q or r.quality>q then pick,q=i,r.quality end end
  if not pick then core.sound.playSound3d('LockedDoor',p);say(p,'Locked, level '..l[1]..'.'..(l[2]~='' and ' There is a key for it.' or '')..' You have no lockpick.');return true end
  local f=S.dynamic.fatigue(p);local tired=1.25-.5*(1-math.max(0,math.min(1,f.current/math.max(1,f.base))))
  local x=(A.agility(p).modified*.2+A.luck(p).modified*.1+types.NPC.stats.skills.security(p).modified)*q*tired-l[1]
  local set=owners(o);if set then crime(p,set,OFF.Trespassing) end
  if x<=0 then core.sound.playSound3d('Open Lock Fail',p);say(p,'Locked, level '..l[1]..': too complex for you.');return true end
  local one=pick.count>1 and pick:split(1) or pick;local data=types.Item.itemData(one);local left=(data.condition or types.Lockpick.record(one).maxCondition)-1
  if left<=0 then one:remove(1) else data.condition=left;if one~=pick then one:moveInto(inv) end end
  if math.random(0,99)<=x then unlock(o,l);core.sound.playSound3d('Open Lock',p);p:sendEvent('CypLockpicked');say(p,'Lock picked.');return false end
  core.sound.playSound3d('Open Lock Fail',p);say(p,'The lock holds. Try again.');return true
end
-- containers
local open=async:registerTimerCallback('CypOpenBox',function(a) a[1]:sendEvent('CypOpenBox',a[2]) end)
local function stock(box,b,p,k)
  local add={};for _,e in ipairs(b[2]) do fill(add,e[1],e[2],types.Actor.stats.level(p).current,0) end
  for id,n in pairs(add) do world.createObject(id,n):moveInto(types.Container.content(box)) end;filled[k]={world.getGameTime(),add}
end
local function newBox(o,p)
  local b,k=D.boxes[num(o.recordId)],num(o.id);local box=world.createObject(b[1],1);own(box,owners(o))
  box:teleport(o.cell,o.position-util.vector3(0,0,20000));boxes[k]=box;stock(box,b,p,k);return box
end
local function useBox(o,p)
  local b=D.boxes[num(o.recordId)];if not b or p.type~=types.Player then return end
  if locked(o,p) then return false end
  local k=num(o.id);local box=boxes[k]
  if box and box:isValid() then
    if b[3] and not filled[k] then filled[k]={world.getGameTime(),{}} -- from a save of an older release
    elseif b[3] and world.getGameTime()-filled[k][1]>=REFILL then -- what is left of the old filling goes; what the player put in stays
      for id,n in pairs(filled[k][2]) do for _,i in ipairs(types.Container.content(box):findAll(id)) do local m=math.min(n,i.count);if m>0 then i:remove(m);n=n-m end end end
      stock(box,b,p,k) end
    async:newSimulationTimer(.05,open,{p,box});return false end
  async:newSimulationTimer(.05,open,{p,newBox(o,p)});return false
end
-- for jail.lua: the twin of a chest that nobody needs to have opened yet
local function boxOf(cell,id,p)
  if boxes[id] and boxes[id]:isValid() then return boxes[id] end
  for _,o in ipairs(world.getCellById(core.getFormId('CyrodiilWorld.esm',cell)):getAll(types.ESM4Container)) do if num(o.id)==id then return newBox(o,p) end end
end
-- loose things
local function useItem(o,p)
  local ids=D.items[num(o.recordId)];if not ids or p.type~=types.Player or not o.enabled then return end
  local set,n=owners(o),math.max(1,o.count);hide(o);if set then steal(p,o,ids,n,set) else give(p,ids,n);core.sound.playSound3d('Item Misc Up',p) end
  return false
end
local openBook=async:registerTimerCallback('CypOpenBook',function(a) a[1]:sendEvent('CypOpenBook',a[2]) end)
local reading -- books open as their twin, so that the window's Take button works
local function useBook(o,p)
  local id=D.items[num(o.recordId)];if not id or p.type~=types.Player or not o.enabled then return end
  if reading and reading.twin:isValid() and reading.twin.count>0 then reading.twin:remove() end
  local b=world.createObject(id,1);own(b,owners(o))
  b:teleport(o.cell,o.position-util.vector3(0,0,20000));reading={book=o,twin=b,id=id,had=types.Actor.inventory(p):countOf(id)}
  async:newSimulationTimer(.05,openBook,{p,b});return false
end
local function closedBook(p)
  if not reading then return end
  local r=reading;reading=nil
  if types.Actor.inventory(p):countOf(r.id)>r.had then if owners(r.book) then core.sendGlobalEvent('CypStole',{[r.id]=1}) end;hide(r.book) elseif r.twin:isValid() and r.twin.count>0 then r.twin:remove() end
end
local function useBed(o,p)
  if not D.beds[num(o.recordId)] or p.type~=types.Player then return end
  local inn=bedOf[num(o.id)];if inn then
    if rent[inn] and rent[inn]>world.getGameTime() then p:sendEvent('CypBed',o) return false end
    say(p,'This bed is for paying guests. Ask '..types.NPC.record(inn).name..' to rent a room.') return false end
  local set=owners(o);if set and present(set) and crime(p,set,OFF.SleepingInOwnedBed) then say(p,'This bed belongs to somebody else.') return false end
  p:sendEvent('CypBed',o);return false
end
local function usePlant(o,p)
  local f=D.flora[num(o.recordId)];if not f or p.type~=types.Player then return end
  local k,now=num(o.id),world.getGameTime();if picked[k] and now-picked[k]<REGROW then say(p,'Nothing left to pick for now.') return false end
  picked[k]=now
  if math.random(0,99)<f[2] then local set=owners(o);if set then steal(p,o,f[1],1,set) else give(p,f[1],1);core.sound.playSound3d('Item Ingredient Up',p) end
  else say(p,'You found nothing useful.') end
  return false
end
-- Display cases are doors in Oblivion, and OpenMW cannot swing them. A case that is opened changes places with one of its kind that has the lid up, and back
local lids={} -- number of the case -> {the case, the open one}
local function openCase(o,p,id)
  local c=world.createObject(id,1);c:setScale(o.scale);c:teleport(o.cell,o.position,{rotation=o.rotation});lids[num(o.id)]={o,c};o.enabled=false;core.sound.playSound3d('chest open',p)
end
local function closeCase(c,p)
  for k,l in pairs(lids) do if l[2]==c then lids[k]=nil;l[1].enabled=true;c:remove();core.sound.playSound3d('chest close',p);return false end end
end
-- a portcullis sinks into the ground, is then hidden like something that was taken, and so stays open
local sinking={}
local function sinkGate(o,p,far)
  for _,s in ipairs(sinking) do if s.gate==o then return end end
  sinking[#sinking+1]={gate=o,from=o.position,far=far,t=0};local s=types.ESM4Door.record(o).openSound;if s and s~='' then core.sound.playSound3d(s,p) end
end
local function sink(dt)
  for i=#sinking,1,-1 do local s=sinking[i];s.t=s.t+dt
    if not s.gate:isValid() then table.remove(sinking,i)
    elseif s.t>=2 or s.gate.cell~=world.players[1].cell then s.gate:teleport(s.gate.cell,s.from,{rotation=s.gate.rotation});hide(s.gate);table.remove(sinking,i)
    else s.gate:teleport(s.gate.cell,s.from-util.vector3(0,0,s.far*s.t/2),{rotation=s.gate.rotation}) end end
end
local function useDoor(o,p)
  if p.type~=types.Player then return end
  local s=not types.ESM4Door.isTeleport(o) and D.still[num(o.id)]
  if s then -- a door that can neither swing nor lead anywhere: use the real one it belongs to
    local best,far;if s[1]~='' then for _,t in ipairs(o.cell:getAll(types.ESM4Door)) do if s[1]:find(num(t.id),1,true) and types.ESM4Door.isTeleport(t) then
      local n=(t.position-p.position):length();if not best or n<far then best,far=t,n end end end end
    if best then async:newSimulationTimer(.05,passOn,{best,p}) else core.sound.playSound3d('LockedDoor',p);say(p,s[2] and 'It leads nowhere.' or 'This door does not open.') end
    return false end
  if locked(o,p) then return false end
  local gate=D.gates and D.gates[num(o.recordId)];if gate then sinkGate(o,p,gate) return false end
  local case=D.cases[num(o.recordId)];if case then openCase(o,p,case) return false end
end
if ready then
  local on=I.Activation.addHandlerForType
  on(types.ESM4Container,useBox);on(types.ESM4Furniture,useBed);on(types.ESM4Flora,usePlant);on(types.ESM4Book,useBook);on(types.ESM4Door,useDoor)
  on(types.Activator,function(o,p) if p.type==types.Player and o.recordId:find('^cya_open_') then return closeCase(o,p) end end)
  for _,t in ipairs({'Miscellaneous','Ingredient','Potion','Armor','Weapon','Ammunition'}) do on(types['ESM4'..t],useItem) end
else print('CYP CyrodiilNPCs.omwaddon is missing or older than the scripts: objects stay as OpenMW has them') end
-- what OpenMW does not show or forgets
local function place(cell,list)
  for k,id,x,y,z,rx,ry,rz,s,n,whose in list:gmatch('([^,;]+),([^,]+),([^,]+),([^,]+),([^,]+),([^,]+),([^,]+),([^,]+),([^,]+),([^,]+),([^,;]+)') do
    for one in id:gmatch('[^+]+') do
      local ok,err=pcall(function()
        local o=world.createObject(one,tonumber(n));own(o,D.owners[tonumber(whose)])
        local T=util.transform;o:teleport(cell,util.vector3(tonumber(x),tonumber(y),tonumber(z)),{rotation=T.rotateX(tonumber(rx))*T.rotateY(tonumber(ry))*T.rotateZ(tonumber(rz))})
        if s~='1.00' then o:setScale(tonumber(s)) end
      end)
      if not ok then print('CYP cannot place',one,err) end
    end
  end
end
local function visit(key,cell)
  if taken[key] and not hiddenIn[key] then hiddenIn[key]=true;for _,o in pairs(taken[key]) do if o:isValid() and o.enabled then o.enabled=false end end end
  if D.drops[key] and not dropped[key] then dropped[key]=true;place(cell(),D.drops[key]) end
end
-- rooms: the conversation takes the money and sets a global variable to 1; from then on the guest doors are open for a day
local function rooms(p)
  local g=world.mwscript.getGlobalVariables(p);local now=world.getGameTime()
  for id,i in pairs(P.inns) do
    if rent[id] and rent[id]<=now then rent[id]=nil;g[i.room]=0;for _,d in ipairs(i.doors) do unlocked[d]=nil end
    elseif not rent[id] and g[i.room]==1 then rent[id]=now+86400;for _,d in ipairs(i.doors) do unlocked[d]=true end end
  end
end
local function onUpdate(dt)
  if #sinking>0 then sink(dt) end;timer=timer+dt;if not ready or timer<.5 then return end;timer=0
  local p=world.players[1];if p then rooms(p) end;local c=p and p.cell;if not c or not tostring(c.id):find('FormId') then if not c or not c.isExterior or not tostring(c.worldSpaceId):find('FormId') then return end end
  if not c.isExterior then visit(num(c.id),function() return c end) return end
  local w=num(c.worldSpaceId);local gx,gy=math.floor(p.position.x/4096),math.floor(p.position.y/4096)
  for x=gx-RADIUS,gx+RADIUS do for y=gy-RADIUS,gy+RADIUS do local cell=function() return world.getExteriorCell(x,y,c) end
    visit(w..':'..x..':'..y,cell);if w=='00003c' then for _,k in ipairs(CITY[x..':'..y] or {}) do visit(k,cell) end end end end
end
local function onSave()
  sink(9) -- none is saved half way
  local now=world.getGameTime();for k,t in pairs(picked) do if now-t>=REGROW then picked[k]=nil end end
  return{version=1,boxes=boxes,taken=taken,picked=picked,unlocked=unlocked,dropped=dropped,filled=filled,rent=rent,lids=lids}
end
local function onLoad(d) d=d or {};boxes,taken,picked,unlocked,dropped=d.boxes or {},d.taken or {},d.picked or {},d.unlocked or {},d.dropped or {};filled,rent=d.filled or {},d.rent or {};lids=d.lids or {};hiddenIn={};timer=1 end
return{interfaceName='CyrodiilObjects',interface={box=boxOf},engineHandlers={onUpdate=onUpdate,onSave=onSave,onLoad=onLoad},eventHandlers={CypClosedBook=closedBook}}
