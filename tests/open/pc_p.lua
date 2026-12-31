local core=require('openmw.core');local self=require('openmw.self');local types=require('openmw.types');local nearby=require('openmw.nearby');local I=require('openmw.interfaces');local L=require('scripts.list')
local i,t,state,go,leg=0,-8,'next',false,1;local F,A={},{};local n0,asked;local frames=0;local NL,KNOWN,H;local function pct(l,q) return l[math.max(1,math.ceil(#l*q))] or 0 end
local function report(tag,l) table.sort(l);local s,a,b=0,0,0;for _,v in ipairs(l) do s=s+v;if v>50 then a=a+1 end;if v>100 then b=b+1 end end
 print(('TRY PACE %s: %d frames, mean fps %.0f, median %.1f ms, 5%% %.1f, 1%% %.1f, longest %.0f, over 50: %d, over 100: %d'):format(tag,#l,1000*#l/math.max(s,1),pct(l,.5),pct(l,.95),pct(l,.99),l[#l] or 0,a,b)) end
return{engineHandlers={onUpdate=function() types.Actor.stats.attributes.speed(self).base=60;types.Actor.stats.dynamic.fatigue(self).current=300;if I.Controls then I.Controls.overrideMovementControls(true) end;self.controls.movement=go and 1 or 0;self.controls.run=true
 local e=L[i];if go and e then local w=math.atan2(e[leg*2+1]-self.position.x,e[leg*2+2]-self.position.y);self.controls.yawChange=math.max(-.2,math.min(.2,(w-self.rotation:getYaw()+math.pi)%(2*math.pi)-math.pi)) end end,
onFrame=function() local d=core.getRealFrameDuration();local n=core.getRealTime();n0=n0 or n
 if core.isWorldPaused() then if n-n0>6 and not asked then asked=true;print('TRY CLICK 640 375 resume') end return end;if asked==true then asked=1;print('TRY DONE resume') end
 if I.UI.getMode() then I.UI.setMode() end;t=t+math.min(d,.1);if t<0 then return end;local e=L[i];local p=self.position
 if state=='next' then i=i+1;e=L[i];if not e then report('ALL',A);print('TRY over');t=-1e9 return end
  core.sendGlobalEvent('OpAt',{e[1],e[2],3800,math.atan2(e[3]-e[1],e[4]-e[2])});state='there';t=0 return end
 if state=='there' then if t>7 then go=true;leg=1;state='run';t=0;F={};NL,KNOWN,H=nil,nil,nil end return end
 F[#F+1]=d*1000;A[#A+1]=d*1000
 local real=n-(NL or n);NL=n;local here,new,old={},0,0;for _,a in ipairs(nearby.actors) do here[a.id]=true;if KNOWN and not KNOWN[a.id] then new=new+1 end end;for k in pairs(KNOWN or {}) do if not here[k] then old=old+1 end end;KNOWN=here
 H=H or {};H[#H+1]=new;H[#H]=('%d/%d'):format(new,old);if #H>5 then table.remove(H,1) end;if real>.07 then print(('TRY SPIKE %.0f ms, came/went in the last frames %s'):format(real*1000,table.concat(H,' '))) end
 local x,y=e[leg*2+1]-p.x,e[leg*2+2]-p.y;local far=math.sqrt(x*x+y*y);if far<90 and leg<3 then leg=leg+1 elseif far<90 or t>14 then go=false;local c=0;for _,a in ipairs(nearby.actors) do if a.enabled~=false then c=c+1 end end
  report(('walk %d left %d actors %d'):format(i,far,c),F);state='next';t=0 end end}}
