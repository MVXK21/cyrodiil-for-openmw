-- Really speaks the spells and reads the scrolls, in Cyrodiil and in Morrowind, and notes where one ends up
local core=require('openmw.core');local I=require('openmw.interfaces');local self=require('openmw.self');local types=require('openmw.types');local P=require('scripts.cyrodiil.places');local A=types.Actor
local T={};for _,t in ipairs(P.temples) do T[t.name]=t end;local guild={};for _,g in pairs(P.guides) do guild[g.name]={g.x,g.y,g.z+5,g.cell,true} end
local S,t,i,t0={},0,1,nil;local function add(d,f) t=t+d;S[#S+1]={t,f} end
local function where() local c,b=self.cell,nil;local p=self.position;for _,q in ipairs(P.temples) do local d=math.sqrt((q.x-p.x)^2+(q.y-p.y)^2);if c.isExterior and (not b or d<b[1]) then b={d,q.name} end end
 return c.name..' '..tostring(p)..(b and ' nearest temple '..b[2]..' '..math.floor(b[1]) or '')..' teleport '..tostring(types.Player.isTeleportingEnabled(self))..' hud '..tostring(I.UI.isHudVisible()) end
local from
local function go(name,e) add(.6,function() core.sendGlobalEvent('TeGo',e) end);add(4,function() from=self.position;print('GT ---',name,'from',self.cell.name) end) end
local function cast(kind,id) add(.1,function() if kind=='scroll' then for _,o in ipairs(A.inventory(self):getAll()) do if o.recordId==id then A.setSelectedEnchantedItem(self,o) end end else A.setSelectedSpell(self,core.magic.spells.records[id]) end;A.setStance(self,A.STANCE.Spell) end)
 add(1.5,function() self.controls.use=1 end);add(.3,function() self.controls.use=0 end)
 add(5,function() print('GT',id,kind,(self.position-from):length()<80 and 'STAYED' or 'MOVED',where()) end) end
local function quick(n,kind,id) cast(kind,id);local last=table.remove(S);t=t-5;for k,d in ipairs{.35,.8,1.2} do add(d,function() print('TRY PICTURE '..n..k) end) end;add(3.65,last[2]) end
local function pic(n) add(.1,function() print('TRY PICTURE '..n) end) end
add(9,function() I.Controls.overrideCombatControls(true);types.NPC.stats.skills.mysticism(self).base=500;types.NPC.stats.attributes.willpower(self).base=500;types.NPC.stats.attributes.luck(self).base=500;A.stats.dynamic.magicka(self).base=5000;A.stats.dynamic.magicka(self).current=5000
 for _,s in ipairs{'divine intervention','almsivi intervention','mark','recall'} do A.spells(self):add(s) end;A.setStance(self,A.STANCE.Spell);core.sendGlobalEvent('TeGive','sc_divineintervention');core.sendGlobalEvent('TeGive','sc_almsiviintervention') end)
local set=require('scripts.set');set(go,cast,pic,add,T,guild,quick)
add(.5,function() print('GT finished');print('TRY over') end)
local start,asked;local function resume() -- a save in the big list waits for a click on "Ready to resume?"
  local n=core.getRealTime();start=start or n
  if core.isWorldPaused() then if n-start>8 and not asked then asked=true;print('TRY CLICK 640 375 resume') end elseif asked then asked=nil;start=1e9;print('TRY DONE resume') end end
return{engineHandlers={onFrame=function() resume() end,onUpdate=function(dt) if I.UI.getMode() then I.UI.setMode() end;t0=(t0 or 0)+dt;while S[i] and t0>S[i][1] do local ok,e=pcall(S[i][2]);if not ok then print('GT BAD',e) end;i=i+1 end end}}
