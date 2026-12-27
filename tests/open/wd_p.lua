local core=require('openmw.core');local self=require('openmw.self');local types=require('openmw.types');local nearby=require('openmw.nearby');local util=require('openmw.util');local I=require('openmw.interfaces');local L=require('scripts.wd_list')
local i,state,t,t0,go,start,yaw,hit,from,good=0,'wait',0,nil,false,nil,0,nil,nil,0
local turn -- some mods of a big list keep the old direction after a short hop
local asked,told,far,mark
local function id(o) return ('000000'..tostring(o.id):match('%x+$')):sub(-6):lower() end
local function look(a) local d=util.vector3(math.sin(a),math.cos(a),0);local e=self.position+util.vector3(0,0,115);local h=nearby.castRay(e,e+d*230,{ignore=self});return h end
local function say(ok,w) if ok then good=good+1 end;print('TRY door '..(ok and 'OK ' or 'BAD ')..L[i].id..' '..w);state='next';go=false end
local function step(n) state=n;t=0 end
return{engineHandlers={onUpdate=function(dt) types.Actor.stats.attributes.speed(self).base=60;if I.Controls then I.Controls.overrideMovementControls(true) end;self.controls.movement=go and 1 or 0;self.controls.run=true
 if turn then local d=(turn-self.rotation:getYaw()+math.pi)%(2*math.pi)-math.pi;self.controls.yawChange=d end end,
onFrame=function(dt) if I.UI.getMode() then I.UI.setMode() end;local n=core.getRealTime();t0=t0 or n;t=t+math.min(core.getRealFrameDuration(),.1);if core.isWorldPaused() then if n-t0>6 and not asked then asked=true;print('TRY CLICK 640 375 resume') elseif n-t0>13 then core.sendGlobalEvent('Resume') end elseif asked and not told then told=true;print('TRY DONE resume') end;if n-t0<14 then return end
 local e=L[i];local p=self.position
 if state=='wait' or state=='next' then i=i+1;e=L[i];if not e then print('TRY good '..good..' of '..#L);print('TRY over');state='end';return end
  yaw=math.atan2(-e.front[1],-e.front[2]);start={e.stand[1]+e.front[1]*e.back,e.stand[2]+e.front[2]*e.back,e.stand[3]+70};core.sendGlobalEvent('OpAt',{start[1],start[2],start[3],yaw});turn=yaw;step('there')
 elseif state=='there' and t>2.2 then core.sendGlobalEvent('OpClear',e.door);print('TRY PICTURE d'..e.id);step('pic')
 elseif state=='pic' and t>1 then go=true;far=nil;step('walk')
 elseif state=='walk' and t>.7 and t<9 and (not far or (p-far):length()>25) then if not mark or t-mark>.5 or t<mark then mark=t;far=p end
 elseif state=='walk' and t>.7 and mark and t-mark<.45 and t<9 then return
 elseif state=='walk' and t>.7 then go=false;mark=nil;local h=look(yaw);from=self.position
  if not h.hitObject then return say(false,('walked %d and stands before nothing, %d %d %d'):format((from-util.vector3(start[1],start[2],from.z)):length(),from.x,from.y,from.z)) end
  if h.hitObject.type~=types.ESM4Door then return say(false,('stands before %s at %d %d %d'):format(tostring(h.hitObject.recordId),from.x,from.y,from.z)) end
  turn=nil;hit=id(h.hitObject);core.sendGlobalEvent('WdUse',h.hitObject);step('used')
 elseif state=='used' and t>2 then local g=util.vector3(e.goal[1],e.goal[2],p.z)-util.vector3(e.stand[1],e.stand[2],p.z);local d=-(p.x-e.door[1])*e.front[1]-(p.y-e.door[2])*e.front[2] -- how far beyond the door
  hit=hit..(' met, %d beyond'):format(d);print('TRY PICTURE a'..e.id);from=p;yaw=self.rotation:getYaw();step('look')
 elseif state=='look' and t>.8 then core.sendGlobalEvent('OpClear',{p.x,p.y});go=true;step('on')
 elseif state=='on' and t>2 then go=false;local d=-(p.x-e.door[1])*e.front[1]-(p.y-e.door[2])*e.front[2];local w=(p-from):length()
  say(d>150 and w>120,('%s, walked on %d to %d beyond, height %d'):format(hit,w,d,p.z)) end end}}
