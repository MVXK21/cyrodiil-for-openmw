-- Nobody stands in the ground. OpenMW sets people down when their own square of the land loads; if the paving under them belongs to a square that comes a moment later, they sink to the
-- bare earth and stay there, at every approach anew. So a few people per frame are looked at: whoever has a floor through the body is set on top of it (spawner.lua does the lifting).
local core=require('openmw.core');local self=require('openmw.self');local types=require('openmw.types');local nearby=require('openmw.nearby');local util=require('openmw.util');local V=util.vector3
local MASK=nearby.COLLISION_TYPE.World+nearby.COLLISION_TYPE.HeightMap;local PER_FRAME,TIMES,DEEP=3,4,320
local list,at,lifted={},0,{} -- lifted: id -> how often; whom it does not help is left alone
local function look(a)
  if not a:isValid() or a==self.object or a.type==types.Player or a.enabled==false or (lifted[a.id] or 0)>=TIMES or types.Actor.isDead(a) or types.Actor.isSwimming(a) then return end
  local tall=types.Actor.getPathfindingAgentBounds(a).halfExtents.z*2;if tall<40 then return end
  local p=a.position;local r=nearby.castRay(p+V(0,0,tall*.75),p+V(0,0,15),{ignore=a,collisionType=MASK});local under=false
  if not r.hit then -- nothing through the body; but is somebody wholly below a floor? Only the list of places can tell that from an arch overhead
    if not a.recordId:find('^cyp_') then return end
    r=nearby.castRay(p+V(0,0,DEEP),p+V(0,0,tall*.75),{ignore=a,collisionType=MASK});under=true end
  if r.hit and r.hitNormal.z>.6 then
    if not under then lifted[a.id]=(lifted[a.id] or 0)+1 end
    core.sendGlobalEvent('CypLift',{actor=a,rise=r.hitPos.z-p.z+2,under=under}) end
end
local function onUpdate(dt)
  if dt<=0 then return end;local c=self.cell;if not c or not c.isExterior or not tostring(c.id):find('FormId') then list,at={},0 return end
  if at>=#list then list,at={},0;for _,a in ipairs(nearby.actors) do list[#list+1]=a end end
  for _=1,math.min(PER_FRAME,#list-at) do at=at+1;look(list[at]) end
end
return{engineHandlers={onUpdate=onUpdate}}
