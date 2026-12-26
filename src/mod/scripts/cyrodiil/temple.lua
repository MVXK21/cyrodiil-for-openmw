-- Divine Intervention leads to the temple of the nearest city, Almsivi Intervention does nothing: the Tribunal has no power in Cyrodiil. The game itself only knows the shrines of
-- Morrowind and would send the player there. So it is told that teleporting is forbidden, but only while such a spell or scroll is chosen: Mark and
-- Recall stay as they are. Indoors the game finds no shrine and does nothing by itself.
local self=require('openmw.self');local core=require('openmw.core');local types=require('openmw.types');local ui=require('openmw.ui');local I=require('openmw.interfaces')
local Actor,Player=types.Actor,types.Player;local DIVINE,ALMSIVI=core.magic.EFFECT_TYPE.DivineIntervention,core.magic.EFFECT_TYPE.AlmsiviIntervention
local off,linger,seen,before,hidden=false,0,{},nil,nil
local function cyrodiil(c) return tostring(c.isExterior and c.worldSpaceId or c.id):find('FormId')~=nil end
local kinds={} -- spell or enchantment -> which of the two are in it
local function kind(r) if not r then return end;local k=kinds[r.id];if not k then k={};for _,e in ipairs(r.effects) do k[e.id]=true end;kinds[r.id]=k end;return k end
local function chosen()
  local s=Actor.getSelectedSpell(self);if s then return kind(s) end
  local o=Actor.getSelectedEnchantedItem(self);local r=o and o:isValid() and o.type.record(o);return r and r.enchant and r.enchant~='' and kind(core.magic.enchantments.records[r.enchant]) or nil
end
local function onUpdate(dt)
  local c=self.cell;if not c then return end;local here=cyrodiil(c);local k=here and chosen() or nil
  if k and (k[DIVINE] and c.isExterior or k[ALMSIVI] and not k[DIVINE]) then
    linger=1;if not off and Player.isTeleportingEnabled(self) then off=true;Player.setTeleportingEnabled(self,false) end
  elseif off then linger=linger-dt;if linger<=0 or not here then off=false;Player.setTeleportingEnabled(self,true) end end -- the last scroll is gone a moment before it works
  local cast,now=nil,{}
  for _,s in pairs(Actor.activeSpells(self)) do for _,e in pairs(s.effects) do if e.id==DIVINE or e.id==ALMSIVI then
    local id=tostring(s.activeSpellId);now[id]=true;if not seen[id] then cast=(cast==DIVINE) and cast or e.id end end end end
  seen=now
  if cast and before then -- "before": where it was spoken. If another mod works the spell in its own way, the player may be in Morrowind by now
    if cast==DIVINE and (off or Player.isTeleportingEnabled(self)) then
      if off and I.UI.isHudVisible() then I.UI.setHudVisibility(false);hidden=0;for _=1,4 do ui.showMessage(' ') end end -- pushes out the game's message that such magic does not work here
      core.sendGlobalEvent('CypTemple',{player=self.object,place=before.place,pos=before.pos})
    elseif cast==ALMSIVI and not here then core.sendGlobalEvent('CypBack',{player=self.object,cell=before.cell,pos=before.pos}) end
  end
  before=here and {cell=c,place=c.isExterior and c.worldSpaceId or c.id,pos=self.position} or nil
end
local function onFrame()
  if hidden then hidden=hidden+math.min(core.getRealFrameDuration(),.1);if hidden>.5 then hidden=nil;I.UI.setHudVisibility(true) end end
end
return{engineHandlers={onUpdate=onUpdate,onFrame=onFrame,onSave=function() return{off=off} end,onLoad=function(d) off=d and d.off or false;linger=0;if off then Player.setTeleportingEnabled(self,false) end end}}
