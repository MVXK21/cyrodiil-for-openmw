-- Carried by the Emperor, the councilors and the guards beside the throne: sits, walks to a place and says so, or stands at a post.
local self=require('openmw.self');local core=require('openmw.core');local anim=require('openmw.animation');local types=require('openmw.types');local util=require('openmw.util');local I=require('openmw.interfaces')
local S={};local timer,health,still=0,nil,0 -- S: do_='sit','walk','post' or nothing; group; at; yaw; to
-- Between table and chair there is no room for a standing body, and the game would lift it onto the furniture. Whoever floats is left where they are.
local function float(on) types.Actor.activeEffects(self):set(on and 1 or 0,'levitate') end
local function stop() if S.do_=='sit' then float(false) end;if S.group and anim.isPlaying(self,S.group) then anim.cancel(self,S.group) end end
local function fighting() local p=I.AI.getActivePackage();return p and (p.type=='Combat' or p.type=='Pursue') end
local function walk() I.AI.startPackage({type='Travel',destPosition=S.to,cancelOther=true}) end
local function onUpdate(dt)
  if dt<=0 or not S.do_ or types.Actor.isDead(self) then return end
  local h=types.Actor.stats.dynamic.health(self).current;local hurt=health and h<health-.5;health=h
  if S.do_=='sit' then
    if hurt or fighting() then stop();S={};self:enableAI(true);core.sendGlobalEvent('CypUp',self.object) return end
    self:enableAI(false);if types.Actor.activeEffects(self):getEffect('levitate').magnitude<1 then float(true) end
    if anim.hasGroup(self,S.group) and not anim.isPlaying(self,S.group) then I.AnimationController.playBlendedAnimation(S.group,{loops=1000000,priority=anim.PRIORITY.Scripted,startPoint=S.from}) end
    self.controls.movement,self.controls.sideMovement,self.controls.yawChange=0,0,util.normalizeAngle(S.yaw-self.rotation:getYaw())
    return end
  timer=timer+dt;if timer<.4 then return end;timer=0;if fighting() then return end
  if S.do_=='walk' then local d=self.position-S.to;if d.x*d.x+d.y*d.y<70*70 then S={};I.AI.removePackages('Travel');core.sendGlobalEvent('CypThere',self.object) return end
    local p=I.AI.getActivePackage();if not p or p.type~='Travel' then walk() end
  elseif S.do_=='post' then local d=self.position-S.at;local far=d.x*d.x+d.y*d.y>60*60;local p=I.AI.getActivePackage()
    if far then S.to=S.at;if not p or p.type~='Travel' then walk() end else if p then I.AI.removePackages() end;self.controls.movement=0;self.controls.yawChange=util.normalizeAngle(S.yaw-self.rotation:getYaw()) end end
end
return{engineHandlers={onUpdate=onUpdate,onSave=function() return S end,onLoad=function(d) S=d or {} end},eventHandlers={
 CypSit=function(d) I.AI.removePackages();health=nil;S={do_='sit',group=d.group,at=d.at,yaw=d.yaw,from=math.random()};float(true);self:enableAI(false) end,
 CypFree=function() stop();S={};self:enableAI(true) end,
 CypWalk=function(d) stop();self:enableAI(true);S={do_='walk',to=d.to};I.AI.removePackages();walk() end,
 CypPost=function(d) S={do_='post',at=d.at,yaw=d.yaw} end}}
