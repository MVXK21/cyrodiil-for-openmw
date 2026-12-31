-- Carried by the Emperor, the councilors and the guards beside the throne: sits, walks to a place and says so, or stands at a post. Whoever is struck or drawn into a fight gets up and says so, and says
-- so again when it is over. For the Emperor it also remembers who struck him last.
local self=require('openmw.self');local core=require('openmw.core');local anim=require('openmw.animation');local types=require('openmw.types');local util=require('openmw.util');local I=require('openmw.interfaces')
local S={};local K={};local timer,health,quiet,since=0,nil,0,0 -- S: do_='sit','walk','post' or nothing; group; at; yaw; to; fight. K: by='player' or 'other', who struck last; fight: with the player; told
local EMPEROR=self.recordId=='cyp_emperoruriel'
-- Between table and chair there is no room for a standing body, and the game would lift it onto the furniture. Whoever floats is left where they are.
local function float(on) types.Actor.activeEffects(self):set(on and 1 or 0,'levitate') end
local function stop() if S.do_=='sit' then float(false) end;if S.group and anim.isPlaying(self,S.group) then anim.cancel(self,S.group) end end
local function fighting() local p=I.AI.getActivePackage();return p and (p.type=='Combat' or p.type=='Pursue') end
local function walk() I.AI.startPackage({type='Travel',destPosition=S.to,cancelOther=true}) end
local function kind(a) return types.Player.objectIsInstance(a) and 'player' or 'other' end
local function watch() -- blows tell who dealt them; spells may not, but they name their caster while they last, and whoever is attacked fights back
  for _,s in pairs(types.Actor.activeSpells(self)) do local c=s.caster;if c and c:isValid() and c~=self.object and s.effects then for _,e in pairs(s.effects) do local m=core.magic.effects.records[e.id];if m and m.harmful then K.by=kind(c) end end end end
  local f=false;I.AI.forEachPackage(function(p) if p.type=='Combat' and p.target and types.Player.objectIsInstance(p.target) then f=true end end);K.fight=f or nil
end
local function died() if K.told then return end;K.told=true;core.sendGlobalEvent('CypEmperorDied',{actor=self.object,player=K.by=='player' or K.by==nil and K.fight==true}) end
if EMPEROR then I.Combat.addOnHitHandler(function(a) if a.successful and a.attacker and a.attacker:isValid() then K.by=kind(a.attacker) end end) end
local function onUpdate(dt)
  if types.Actor.isDead(self) then if EMPEROR then died() end return end
  if dt<=0 then return end;if EMPEROR then watch() end
  local h=types.Actor.stats.dynamic.health(self).current;local hurt=health and h<health-.5;health=h
  if S.do_~='post' then
    since=since+dt;local f=hurt;if f or S.do_=='sit' or since>.4 then f=f or fighting();since=0
      if f then quiet=0;if not S.fight then stop();S={fight=true};self:enableAI(true);core.sendGlobalEvent('CypUp',self.object) end return
      elseif S.fight then quiet=quiet+.4;if quiet>3 then S={};core.sendGlobalEvent('CypCalm',self.object) end return end end
    if S.fight then return end end
  if not S.do_ then return end
  if S.do_=='sit' then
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
return{engineHandlers={onUpdate=onUpdate,onSave=function() return{version=2,s=S,k=K} end,onLoad=function(d) d=d or {};if d.version then S,K=d.s or {},d.k or {} else S=d end end},eventHandlers={
 Died=function() if EMPEROR then died() end end,
 CypSit=function(d) I.AI.removePackages();health=nil;S={do_='sit',group=d.group,at=d.at,yaw=d.yaw,from=math.random()};float(true);self:enableAI(false) end,
 CypFree=function() stop();S={};self:enableAI(true) end,
 CypPeace=function() stop();S={};self:enableAI(true);I.AI.removePackages() end,
 CypWalk=function(d) stop();self:enableAI(true);S={do_='walk',to=d.to};I.AI.removePackages();walk() end,
 CypPost=function(d) S={do_='post',at=d.at,yaw=d.yaw} end}}
