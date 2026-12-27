-- every gate on foot, from outside in and from inside out (people in the way are put aside), and each city from four sides above
local core=require('openmw.core');local self=require('openmw.self');local types=require('openmw.types');local I=require('openmw.interfaces');local L=require('scripts.og_list')
local S,t,i,t0={},11,1,nil;local fly,go=false,false
local function at(d,f) S[#S+1]={t,f};t=t+d end
local function pic(n) at(1,function() print('TRY PICTURE '..n) end) end
local function to(x,y,z,yaw,pitch) core.sendGlobalEvent('OpAt',{x,y,z,yaw,pitch}) end
for _,c in ipairs(L.cities) do local n,r,h=c.name,7000,3600
  at(9,function() fly=true;to(c.x,c.y-r,c.z+h,0,.42) end);pic(n..'_s');at(2,function() to(c.x,c.y+r,c.z+h,math.pi,.42) end);pic(n..'_n')
  at(2,function() to(c.x-r,c.y,c.z+h,math.pi/2,.42) end);pic(n..'_w');at(2,function() to(c.x+r,c.y,c.z+h,-math.pi/2,.42) end);pic(n..'_e')
  for _,g in ipairs(L.gates) do if g.city==n then for k,w in ipairs({{g.o,g.i,'in'},{g.i,g.o,'out'}}) do local a,b=w[1],w[2];local dx,dy=b[1]-a[1],b[2]-a[2];local l=math.sqrt(dx*dx+dy*dy);local B=260;a={a[1]-dx/l*B,a[2]-dy/l*B,a[3]+90};b={b[1]+dx/l*B,b[2]+dy/l*B,b[3]};dx,dy,l=b[1]-a[1],b[2]-a[2],l+2*B;local yaw=math.atan2(dx,dy)
    at(k==1 and 5 or 2,function() fly=false;to(a[1],a[2],a[3]+5,yaw);core.sendGlobalEvent('OpClear',g.d) end);pic('g'..g.id..w[3])
    at(l/330+1.2,function() core.sendGlobalEvent('OpClear',g.d);go=true end)
    at(.5,function() go=false;local p=self.position;local s=((p.x-a[1])*dx+(p.y-a[2])*dy)/l;print(('TRY gate %s %s %s %s: went %d of %d, height %d wanted %d, side %d, %s'):format(s>l*.8 and 'OK' or 'BAD',n,g.id,w[3],s,l,p.z,b[3],math.abs((p.x-a[1])*dy-(p.y-a[2])*dx)/l,self.cell.name)) end) end end end end
at(1,function() print('TRY over') end)
return{engineHandlers={onUpdate=function(dt)
  local e=types.Actor.activeEffects(self);local m=e:getEffect('levitate');m=m and m.magnitude or 0
  if fly and m<100 then e:modify(100,'levitate') elseif not fly and m>0 then e:modify(-m,'levitate') end
  types.Actor.stats.attributes.speed(self).base=100;if I.Controls then I.Controls.overrideMovementControls(true) end;self.controls.movement=go and 1 or 0;self.controls.run=true
end,onFrame=function() local n=core.getRealTime();t0=t0 or n;while S[i] and n-t0>S[i][1] do S[i][2]();i=i+1 end end}}
