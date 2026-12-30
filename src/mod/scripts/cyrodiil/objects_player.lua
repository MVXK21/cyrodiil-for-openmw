-- Windows and messages for objects.lua, and a place to stand for travel.lua.
local nearby=require('openmw.nearby');local util=require('openmw.util')
local I=require('openmw.interfaces');local ui=require('openmw.ui');local core=require('openmw.core');local self=require('openmw.self');local types=require('openmw.types');local reading=false
-- a free spot a few steps from where ships land, on the same level
local ROOM=90
local function findSpot(d)
  local best;for k=0,7 do local a=k*math.pi/4
    local q=nearby.findNearestNavMeshPosition(d.near+util.vector3(math.cos(a)*220,math.sin(a)*220,-60),{searchAreaHalfExtents=util.vector3(60,60,90),includeFlags=nearby.NAVIGATOR_FLAGS.Walk})
    if q and q.z>0 then local h=nearby.castRay(q+util.vector3(0,0,150),q-util.vector3(0,0,40));local free=h.hit and h.hitPos.z-q.z<30
      if free then for _,a in ipairs(nearby.actors) do if a~=self.object and (a.position-q):length()<ROOM then free=false;break end end end -- somebody stands there already
      if free and (not best or math.abs(q.z-d.near.z+70)<math.abs(best.z-d.near.z+70)-5) then best=q end end end
  if not best and d.last then best=d.near end
  if best then local v=d.near-best;core.sendGlobalEvent('CypSpot',{pos=best+util.vector3(0,0,15),yaw=math.atan2(v.x,v.y)}) end
end
return{eventHandlers={
  CypFindSpot=findSpot,
  CypSay=function(text) ui.showMessage(text) end,
  CypOpenBox=function(box) if box:isValid() then I.UI.setMode('Container',{target=box}) end end,
  CypBed=function(bed) I.UI.setMode('Rest',{target=bed}) end,
  CypOpenBook=function(book) if book:isValid() then reading=true;I.UI.addMode(types.Book.record(book).isScroll and 'Scroll' or 'Book',{target=book}) end end,
  CypLockpicked=function() I.SkillProgression.skillUsed('security',{useType=I.SkillProgression.SKILL_USE_TYPES.Security_PickLock}) end,
  UiModeChanged=function(d) if reading and (d.oldMode=='Book' or d.oldMode=='Scroll') then reading=false;core.sendGlobalEvent('CypClosedBook',self.object) end end}}
