local core=require('openmw.core');local self=require('openmw.self');local types=require('openmw.types');local nearby=require('openmw.nearby');local util=require('openmw.util');local I=require('openmw.interfaces');local L=require('scripts.list')
local i,state,t,go,good,paths,yaw,mid=0,'next',-8,false,0,0,0,false
local V=util.vector3
return{engineHandlers={onUpdate=function() types.Actor.stats.attributes.speed(self).base=50;if I.Controls then I.Controls.overrideMovementControls(true) end;self.controls.movement=go and 1 or 0;self.controls.run=true end,
onFrame=function() if I.UI.getMode() then I.UI.setMode() end;t=t+math.min(core.getRealFrameDuration(),.1);if t<0 then return end;local e=L[i];local p=self.position
 if state=='next' then i=i+1;e=L[i];if not e then print('TRY walked '..good..' of '..#L..', paths '..paths);print('TRY over');state='end';return end
  yaw=math.atan2(e.g[1]-e.s[1],e.g[2]-e.s[2]);core.sendGlobalEvent('OpAt',{e.s[1],e.s[2],e.s[3],yaw});state='there';t=0
 elseif state=='there' and t>2.5 then print('TRY PICTURE '..e.name);state='pic';t=0
 elseif state=='pic' and t>.8 then
  local st,l=nearby.findPath(p,V(e.g[1],e.g[2],e.g[3]),{agentBounds=types.Actor.getPathfindingAgentBounds(self)});local ok=st==nearby.FIND_PATH_STATUS.Success;local len=0;for k=2,#l do len=len+(l[k]-l[k-1]):length() end
  local far=(V(e.g[1],e.g[2],0)-V(p.x,p.y,0)):length();if ok and len<far*1.6 then paths=paths+1 else print(('TRY path %s status %s length %d of %d'):format(e.name,tostring(st),len,far)) end
  core.sendGlobalEvent('OpClear',{p.x,p.y});go=true;mid=false;state='walk';t=0
 elseif state=='walk' then local far=(V(e.g[1],e.g[2],0)-V(p.x,p.y,0)):length()
  if not mid and t>.9 then mid=true;print('TRY PICTURE '..e.name..'m') end
  if far<70 or t>7 then go=false;local ok=far<70;if ok then good=good+1 end;print(('TRY arch %s %s after %.1f s, %d away, height %d wanted %d'):format(ok and 'OK' or 'BAD',e.name,t,far,p.z,e.g[3]));state='next';t=0 end end end}}
