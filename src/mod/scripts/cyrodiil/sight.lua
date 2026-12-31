-- Which of the people crowd.lua asks about can the player see, or could in a moment? A few rays per frame, from the camera and from spots
-- where it may be within the next three seconds. Whoever can be seen is reported at once; whoever cannot, after four full looks.
local core=require('openmw.core');local self=require('openmw.self');local nearby=require('openmw.nearby');local util=require('openmw.util');local camera=require('openmw.camera');local V=util.vector3;local GATES=require('scripts.cyrodiil.cities').gates
local MASK=nearby.COLLISION_TYPE.World+nearby.COLLISION_TYPE.HeightMap;local RAYS,STEP=4500,450 -- rays per second, of about 10 millionths of a second each
local list,wanted,at,spot,miss={},nil,1,1,{} -- miss: id -> looks without seeing them
local last,way,E=nil,V(0,0,0),nil
local function standing(q) local r=nearby.castRay(q+V(0,0,40),q-V(0,0,500),{ignore=self,collisionType=MASK});return r.hit and r.hitPos+V(0,0,118) or q end
local function eyes() -- strewn at random over the ground ahead, because gaps between houses are narrow; the next look tries other spots. And from the far end of a passage close by: behind it another district opens all at once
  local e=camera.getPosition();local w=way;local slow=w:length()<30
  if slow then w=self.rotation*V(0,150,0);w=V(w.x,w.y,0) end
  local s=w:normalize();s=V(s.y,-s.x,0);local o={e}
  for _,g in ipairs(GATES) do local a,b=V(g[1],g[2],g[5]+118),V(g[3],g[4],g[6]+118);if (a-e):length()>(b-e):length() then a,b=b,a end -- a: the near end
    local d=(b-e):length();if d<1500 then local f=(b-a):normalize();f=V(f.x,f.y,0);o[#o+1]=b+f*(math.random()*500-60);if d<800 then o[#o+1]=a+(b-a)*math.random() end end end
  for k=1,7 do o[#o+1]=standing(e+w*(slow and math.random()*5-1.5 or (k-math.random())*.4)+s*((math.random()*2-1)*(k%2==1 and 120 or STEP))) end
  return o
end
local function onUpdate(dt)
  if dt<=0 then return end;local p=self.position
  if last then local w=(p-last)/dt;w=V(w.x,w.y,0);if w:length()<1500 then way=way*.7+w*.3 else way=V(0,0,0);miss={} end end;last=p
  if at>#list then if not wanted then return end;list,wanted,at,spot=wanted,nil,1,1 end
  if at==1 or not E then E=eyes() end;local seen,gone={},{}
  for _=1,math.min(200,math.ceil(RAYS*dt)) do local e=list[at];if not e then break end
    local q=e.at or e.who:isValid() and e.who.position -- a resting person's place, or somebody who may be walking
    if not q then at,spot=at+1,1
    else local r=nearby.castRay(E[spot],q+V(0,0,spot%2==1 and 120 or 75),{ignore=self,collisionType=MASK})
      if not r.hit then miss[e[1]]=nil;seen[#seen+1]=e[1];at,spot=at+1,1
      elseif spot<#E then spot=spot+1
      else local n=(miss[e[1]] or 0)+1;miss[e[1]]=n;if n>=4 then gone[#gone+1]=e[1] end;at,spot=at+1,1 end end end
  if #seen>0 or #gone>0 then core.sendGlobalEvent('CypSaw',{seen=seen,gone=gone}) end
end
return{engineHandlers={onUpdate=onUpdate},eventHandlers={CypLook=function(l) wanted=l end}}
