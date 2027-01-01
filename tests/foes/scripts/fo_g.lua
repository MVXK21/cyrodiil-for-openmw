-- Human enemies at level 2, 10 and 25 of the player: levels, health, armor and weapons, and is anybody dead from the start?
local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types');local SP=require('scripts.cyrodiil.spawns')
local ONLY=nil -- or for example {25}
local out,ins={},{};for key,l in pairs(SP) do for id,x,y,z in l:gmatch('([^,;]+),([^,]+),([^,]+),([^,]+),[^,]+,n') do
  if id:find('^CYP_%a+_%d%d$') then local e={key,util.vector3(tonumber(x),tonumber(y),tonumber(z)+10)};if key:find('^00003c:') then out[#out+1]=e elseif #key==6 then ins[#ins+1]=e end break end end end
local function by(a,b) return a[1]<b[1] end;table.sort(out,by);table.sort(ins,by);print('GT places outdoors',#out,'indoors',#ins)
local S={};for i,lv in ipairs(ONLY or {2,10,25}) do S[#S+1]={'level',lv};for k=0,5 do S[#S+1]={'go',out[math.floor((k*3+i)*#out/19)+1],lv,'outdoors'} end;for k=0,7 do S[#S+1]={'go',ins[math.floor((k*3+i)*#ins/26)+1],lv,'indoors'} end end
local i,t,now=0,-9,nil;local sum={}
local function look() local l={};for _,a in ipairs(world.activeActors) do local role,n=a.recordId:match('^cyp_(%a+)_l(%d%d)_');local old=a.recordId:find('^cyp_%a+_%d%d$')
  if role or old and types.NPC.record(a).class~='guard' then local h=types.Actor.stats.dynamic.health(a);local v=types.Actor.stats.level(a).current;local ar,wp=0,'none'
    for _,e in pairs(types.Actor.getEquipment(a)) do if types.Armor.objectIsInstance(e) then ar=ar+types.Armor.record(e).baseArmor elseif types.Weapon.objectIsInstance(e) then wp=e.recordId end end
    l[#l+1]=(role or 'OLD '..a.recordId)..' '..v..' health '..math.floor(h.base)..(types.Actor.isDead(a) and ' DEAD' or '')..' armor '..math.floor(ar)..' '..wp
    local k=now[3]..now[4];local s=sum[k] or {n=0,lo=99,hi=0,hp=0,dead=0,max=0};sum[k]=s;s.n=s.n+1;s.lo=math.min(s.lo,v);s.hi=math.max(s.hi,v);s.hp=s.hp+h.base;s.max=math.max(s.max,h.base);if types.Actor.isDead(a) then s.dead=s.dead+1 end end end
  print('GT',now[3],now[4],now[2][1],table.concat(l,' | ')) end
return{engineHandlers={onUpdate=function(dt) t=t+dt;local p=world.players[1];if not p or t<0 then return end
 if now then look();now=nil end;i=i+1;local e=S[i];if not e then if i==#S+1 then for k,s in pairs(sum) do print('GT SUM player level and place',k,'people',s.n,'levels',s.lo..'-'..s.hi,'health on average',math.floor(s.hp/s.n),'most',math.floor(s.max),'dead',s.dead) end;print('GT finished') end;t=-99 return end
 if e[1]=='level' then p:sendEvent('FoLevel',e[2]);t=-.5 return end
 local key,pos=e[2][1],e[2][2];local x,y=key:match('^00003c:(-?%d+):(-?%d+)');now=e;t=-2.2
 p:teleport(x and world.getExteriorCell(tonumber(x),tonumber(y),world.getCellById(core.getFormId('CyrodiilWorld.esm',0x023777))) or world.getCellById(core.getFormId('CyrodiilWorld.esm',tonumber(key,16))),pos+util.vector3(60,60,20),{onGround=true}) end}}
