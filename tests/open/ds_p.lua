local core=require('openmw.core');local self=require('openmw.self');local types=require('openmw.types');local nearby=require('openmw.nearby');local util=require('openmw.util');local I=require('openmw.interfaces');local L=require('scripts.ds_list')
local i,t,t0,go,good,over=0,0,nil,false,0,false
local function id(o) return ('000000'..tostring(o.id):match('%x+$')):sub(-6):lower() end
return{engineHandlers={onFrame=function(dt) if over then return end;if I.UI.getMode() then I.UI.setMode() end;local n=core.getRealTime();t0=t0 or n+8;if n<t0 then return end;t=t+math.min(dt,.1);local e=L[i]
 if e and t<.6 then return end
 if e then local d;for _,o in ipairs(nearby.doors) do if id(o)==e.id then d=o end end
  if not d then if t<6 then return end;print('GT BAD',e.id,'not there') else
  local b=d:getBoundingBox();if math.abs(b.center.x)>1e9 then b={center=util.vector3(e.door[1],e.door[2],e.door[3]),halfSize=util.vector3(0,0,150)} end;local eye=self.position+util.vector3(0,0,110);local aim=util.vector3(b.center.x,b.center.y,math.min(math.max(eye.z,b.center.z-b.halfSize.z*.6),b.center.z+b.halfSize.z*.6));local ignore={self.object}
  local h;for _=1,6 do h=nearby.castRay(eye,eye+(aim-eye)*1.3,{ignore=ignore});if h.hitObject and types.Actor.objectIsInstance(h.hitObject) then ignore[#ignore+1]=h.hitObject else break end end
  if not(h.hitObject and id(h.hitObject)==e.id) and t>=2.5 then local d=aim-eye;local side=util.vector3(-d.y,d.x,0):normalize();local n=0 -- the game goes by what is seen, and chapel doors have a post in the middle
   for a=-80,80,20 do for q=-80,80,20 do local r=nearby.castRenderingRay(eye,eye+(d+side*a+util.vector3(0,0,q))*1.6,{ignore=self});if r.hitObject and id(r.hitObject)==e.id then n=n+1;if n>=20 then h=r end end end end end
  local stand=util.vector3(e.stand[1],e.stand[2],e.stand[3])
  if h.hitObject and id(h.hitObject)==e.id then good=good+1 elseif t<2.5 then return
  else print('GT BAD',e.id,'meets',h.hitObject and (id(h.hitObject)..' '..tostring(h.hitObject.type)) or 'nothing',h.hitPos and math.floor((h.hitPos-eye):length()) or '-','door at',math.floor((aim-eye):length()),'stands off by',math.floor((self.position-stand):length()),e.stand[1],e.stand[2],e.stand[3]) end end end
 i=i+1;e=L[i];if not e then print('GT finished good',good,'of',#L);over=true;return end
 core.sendGlobalEvent('OpAt',{e.stand[1],e.stand[2],e.stand[3]+5,math.atan2(e.door[1]-e.stand[1],e.door[2]-e.stand[2])});t=0
end}}
