local self=require('openmw.self');local anim=require('openmw.animation');local types=require('openmw.types');local nearby=require('openmw.nearby');local util=require('openmw.util');local core=require('openmw.core')
local I=require('openmw.interfaces');local t,n=0,0;local b=types.Actor.getPathfindingAgentBounds(self);print('DB',self.recordId,b.shapeType,b.halfExtents,self.scale);local id=self.id:gsub('[^%w]','');local f=0
return{engineHandlers={onUpdate=function(dt) if dt==0 then return end;t=t+dt;f=f+1;if t<.05 then return end;local d=t;t=0
 local p=self.position;local h=nearby.castRay(p+util.vector3(0,0,150),p-util.vector3(0,0,600),{ignore=self,collisionType=nearby.COLLISION_TYPE.World+nearby.COLLISION_TYPE.HeightMap})
 local g=anim.getActiveGroup(self,anim.BONE_GROUP.LowerBody) or '-';local c=anim.getCurrentTime(self,g) or -1
 print(string.format('DE;%s;%s;%.3f;%.4f;%.2f;%.2f;%.2f;%.3f;%s;%.3f;%.1f;%s;%.1f',id,self.recordId,core.getSimulationTime(),d/f,p.x,p.y,p.z,self.rotation:getYaw(),g,c,types.Actor.getCurrentSpeed(self),tostring(types.Actor.isOnGround(self)),h.hit and p.z-h.hitPos.z or -999));f=0 end}}
