-- Visits everybody who offers a service, where they live, and looks at what they have. tests/shops0 to 2 are copies of this, each for a third of them.
local PART=1
local ONLY=nil -- or for example {cyp_rindir=true}
local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types')
local SP=require('scripts.cyrodiil.spawns');local D=require('scripts.cyrodiil.objects_data');local list,cellof,k,t,st,sum={},{},0,-7,nil,{people=0,shops=0,goods=0,spells=0,trainers=0,repairs=0,enchant=0,bad=0}
local TRADE={'Weapon','Armor','Clothing','Books','Ingredients','Picks','Probes','Lights','Apparatus','RepairItems','Misc','MagicItems','Potions'}
local function start()
  for i=1,#world.cells do local c=world.cells[i];if c and c.isExterior and tostring(c.worldSpaceId):find('FormId') then local w=('000000'..tostring(c.worldSpaceId):match('0x(%x+)')):sub(-6);cellof[w]=cellof[w] or c end end
  for w in pairs(require('scripts.cyrodiil.cities').lands) do cellof[w]=cellof['00003c'] end -- the cities lie in the open country since 0.7.0
  local want={};for _,r in ipairs(types.NPC.records) do if r.id:find('^cyp_') then local any;for _,v in pairs(r.servicesOffered) do any=any or v end;if any then want[r.id]=true end end end
  for key,l in pairs(SP) do for id,x,y,z in l:gmatch('([^,;]+),([^,]+),([^,]+),([^,]+),[^,]+,%a') do if want[id:lower()] then want[id:lower()]=nil;list[#list+1]={key=key,id=id:lower(),pos=util.vector3(tonumber(x),tonumber(y),tonumber(z)+20)} end end end
  for id in pairs(want) do if not id:find('captain') and not id:find('^cyp_trav_') then print('GT BAD lives nowhere',id) end end
  table.sort(list,function(a,b) if a.key~=b.key then return a.key<b.key end return a.id<b.id end)
  local mine={};for i,e in ipairs(list) do if not ONLY and math.floor((i-1)*3/#list)==PART or ONLY and ONLY[e.id] then mine[#mine+1]=e end end;print('GT all',#list,'mine',#mine);list=mine
end
local function look(e,a)
  local r=types.NPC.record(a);local s=r.servicesOffered;local note={};local function bad(w) sum.bad=sum.bad+1;print('GT BAD',e.id,w) end
  sum.people=sum.people+1;local trade;for _,n in ipairs(TRADE) do trade=trade or s[n] end
  if trade then sum.shops=sum.shops+1;local n,kinds=0,0;for _,c in ipairs(a.cell:getAll(types.Container)) do if c.owner.recordId==e.id and c.position.z<a.position.z-9000 and c.recordId=='cyo_box_chest' then for _,i in ipairs(types.Container.content(c):getAll()) do n=n+i.count;kinds=kinds+1 end end end
    sum.goods=sum.goods+n;note[#note+1]=n..' goods of '..kinds..' kinds';if n==0 then bad('has nothing to sell') end;note[#note+1]=types.Actor.getBarterGold(a)..' gold' end
  if s.Spells then local n=0;for _,x in pairs(types.Actor.spells(a)) do if x.id:find('^cyo_') then n=n+1 end end;sum.spells=sum.spells+n;note[#note+1]=n..' spells';if n==0 then bad('no spells') end end
  if s.Training then sum.trainers=sum.trainers+1;local l={};for n,f in pairs(types.NPC.stats.skills) do l[#l+1]={n,f(a).base} end;table.sort(l,function(x,y) return x[2]>y[2] end);note[#note+1]='trains '..l[1][1]..' to '..l[1][2]..', then '..l[2][2];if l[1][2]<40 or l[2][2]>l[1][2]/2 then bad('training') end end
  if s.Repair then sum.repairs=sum.repairs+1;note[#note+1]='repairs' end;if s.Enchanting then sum.enchant=sum.enchant+1;note[#note+1]='enchants' end
  print('GT',r.name,table.concat(note,', '))
end
return{engineHandlers={onUpdate=function(dt) t=t+dt;local p=world.players[1];if not p or t<0 then return end
  if k==0 then start();k=1;t=0 end
  local e=list[k];if not e then if t<900 then t=1000;print('GT sum',sum.people,'shops',sum.shops,'goods',sum.goods,'spells',sum.spells,'trainers',sum.trainers,'repairs',sum.repairs,'enchanters',sum.enchant,'bad',sum.bad);print('GT finished') end return end
  if not st then st=true;t=0;if not(list[k-1] and list[k-1].key==e.key) then local w,x,y=e.key:match('(%x+):(-?%d+):(-?%d+)')
    p:teleport(w and world.getExteriorCell(tonumber(x),tonumber(y),cellof[w]) or world.getCellById(core.getFormId('CyrodiilWorld.esm',tonumber(e.key,16))),e.pos,{onGround=true}) end return end
  if t<1.8 then return end
  for _,a in ipairs(world.activeActors) do if a.recordId==e.id then look(e,a);st=nil;k=k+1;return end end
  if t>5 then local w='';for _,a in ipairs(p.cell:getAll(types.NPC)) do if a.recordId==e.id then w=w..tostring(a.position)..tostring(a.enabled)..tostring(a.count) end end;print('GT BAD not there',e.id,e.key,'player',p.position,p.cell.id,w,#world.activeActors);sum.bad=sum.bad+1;st=nil;k=k+1 end end}}
