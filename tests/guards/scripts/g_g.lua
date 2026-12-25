local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types');local I=require('openmw.interfaces')
local C={Bruma={0x3497,25822,147466,26110},IC={0x2c12b,31799,70699,3520},Leyawiin={0x7aaa,91035,-144739,167},Skingrad={0x7dc3,-68208,788,6730},Anvil={0xac06,-192030,-30102,383}}
local E={};local function mark(s) print('GT '..s) end
local function guards() local l={};for _,a in ipairs(world.activeActors) do if a.recordId:find('guard_') and a.type==types.NPC and not types.Actor.isDead(a) then l[#l+1]=a end end;return l end
E.City=function(n) local c=C[n];local p=world.players[1]
  p:teleport(world.getExteriorCell(math.floor(c[2]/4096),math.floor(c[3]/4096),world.getCellById(core.getFormId('CyrodiilWorld.esm',c[1]))),util.vector3(c[2],c[3],c[4]+8)) end
E.Count=function(n) local s={};for _,a in ipairs(guards()) do local k=a.recordId:match('^cyp_guard_(%a+)') or 'project cyrodiil';s[k]=(s[k] or 0)+1 end;local t='';for k,v in pairs(s) do t=t..' '..k..'='..v end;mark('guards in '..n..t) end
E.Near=function(w) local p=world.players[1];local best;for _,a in ipairs(guards()) do if a.recordId:find('^cyp_guard') and (not best or (a.position-p.position):length()<(best.position-p.position):length()) and (w~='f' or types.NPC.record(a).isMale==false) then best=a end end
  if not best then mark('BAD no guard') return end;local r=types.NPC.record(best);local e='';for _,i in pairs(types.Actor.getEquipment(best)) do e=e..' '..i.recordId end;mark('soldier '..best.recordId..' '..r.race..(r.isMale and ' man' or ' woman')..' head '..r.head..' class '..r.class..' wears'..e)
  p:teleport(best.cell,best.position+best.rotation*util.vector3(0,120,10),{onGround=true,rotation=util.transform.rotateZ(best.rotation:getYaw()+math.pi)});p:sendEvent('Guard',best) end
E.Steal=function(v) I.Crimes.commitCrime(world.players[1],{type=types.Player.OFFENSE_TYPE.Theft,victim=v,arg=200});mark('bounty '..types.Player.getCrimeLevel(world.players[1])) end
return{eventHandlers=E}
