-- Screenshot tour. The static camera is only engaged once the player has arrived: moving it early crashes 0.51's distant terrain.
local I=require('openmw.interfaces');local core=require('openmw.core');local cam=require('openmw.camera');local util=require('openmw.util');local nearby=require('openmw.nearby');local self=require('openmw.self')
local S=require('scripts.tour_stops')
local Z={c=0,l=0}
local n,k,t0,ts,fr=0,0,nil,0,{}
local gap,last=0,nil -- longest single frame after a teleport, i.e. the load
local function report() if k>0 and gap>0.3 then print(string.format('TOUR %d load %.1fs',k,gap));gap=0 end;if k>0 and #fr>5 then table.sort(fr);print(string.format('TOUR %d fps median %.0f slowest5%% %.0f actors %d',k,1/fr[math.floor(#fr/2)],1/fr[math.floor(#fr*.95)],#nearby.actors)) end end
return{eventHandlers={TourZ=function(d) Z=d end},engineHandlers={onFrame=function()
  n=n+1;if I.UI.getMode() then I.UI.setMode() end
  local now=core.getRealTime();t0=t0 or now;if last and k>0 then gap=math.max(gap,now-last) end;last=now
  if n==5 then pcall(function() I.UI.setHudVisibility(false) end) end
  if now-t0<1 then return end
  if (k==0 or now-ts>S.hold) and k<#S then
    report();if k>0 then cam.setMode(cam.MODE.FirstPerson) end
    k=k+1;ts=now;fr={};local s=S[k];core.sendGlobalEvent('TourGo',{ws=s.ws,x=s.p[1],y=s.p[2],z=s.p[3],hour=s.hour,c=s.c,l=s.l});return
  end
  if k==#S and now-ts>S.hold and #fr>0 then report();fr={} end
  local s=S[k];if now-ts<2.5 or tostring(self.cell.worldSpaceId):sub(-5)~=s.ws then return end
  if s.who then
    if not s.eye then
      local types=require('openmw.types');local best,bd
      for _,o in ipairs(nearby.actors) do if o~=self.object and o.recordId:find(s.who) then
        local d=0;for _,q in ipairs(nearby.actors) do if q~=self.object and (q.position-o.position):length()<700 then d=d-1 end end
        local f=o.rotation*util.vector3(0,1,0);for _,ang in ipairs{0.35,-0.5,1.1} do local e=o.position+util.transform.rotateZ(ang)*f*(s.dist or 230)+util.vector3(0,0,105)
          local hit=nearby.castRay(o.position+util.vector3(0,0,90),e,{ignore=o});if not hit.hit and (not bd or d<bd) then best,bd=o,d;s.eye=e;s.obj=o;s.off=e-o.position;s.at=o.position+util.vector3(0,0,85) end end end end
      if not s.eye then print('TOUR nobody for',s.who);s.eye=self.position+util.vector3(0,0,120);s.at=s.eye+util.vector3(1,0,0) else print('TOUR framing',best.recordId) end
    end
    if s.obj and s.obj:isValid() then s.eye=s.obj.position+s.off;s.at=s.obj.position+util.vector3(0,0,80) end
    local d=s.at-s.eye;cam.setMode(cam.MODE.Static);cam.setStaticPosition(s.eye);cam.setYaw(math.atan2(d.x,d.y));cam.setPitch(-math.atan2(d.z,math.sqrt(d.x*d.x+d.y*d.y)))
    if now-ts>S.hold*.6 then fr[#fr+1]=core.getRealFrameDuration() end
    return
  end
  local a=util.vector3(s.c[1],s.c[2],s.c[3]+Z.c);local d=util.vector3(s.l[1],s.l[2],s.l[3]+Z.l)-a
  cam.setMode(cam.MODE.Static);cam.setStaticPosition(a);cam.setYaw(math.atan2(d.x,d.y));cam.setPitch(-math.atan2(d.z,math.sqrt(d.x*d.x+d.y*d.y)))
  if now-ts>S.hold*.6 then fr[#fr+1]=core.getRealFrameDuration() end
end}}
