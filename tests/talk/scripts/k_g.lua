-- Greets people in every city, then clicks topics (positions for a 1280 x 720 window).
local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types')
local C={Leyawiin={0x8fd42,92704,-145200},Bruma={0x3497,25777,146126},Cheydinhal={0x5df0,118408,90935},Skingrad={0xa787,-68217,5145},Chorrol={0x84b,-66752,95303},IC={0x1bd35,31904,69831},Kvatch={0xca28a,-141312,-6144},Quay={0x23777,18540,47880},Camp={0x23777,-146938,-27082},Chapel={0x2a24b,700,100,-1100}}
local E={}
E.City=function(n) local c=C[n];if c[4] then world.players[1]:teleport(world.getCellById(core.getFormId('CyrodiilWorld.esm',c[1])),util.vector3(c[2],c[3],c[4]),{onGround=true}) return end;world.players[1]:teleport(world.getExteriorCell(math.floor(c[2]/4096),math.floor(c[3]/4096),world.getCellById(core.getFormId('CyrodiilWorld.esm',c[1]))),util.vector3(c[2],c[3],9000),{onGround=true}) end
E.Who=function() local l={};for _,a in ipairs(world.activeActors) do if a.type==types.NPC and a.recordId:find('^cyp_') and not types.Actor.isDead(a) and types.NPC.record(a).servicesOffered then l[#l+1]=a end end;world.players[1]:sendEvent('Folk',l) end
return{eventHandlers=E}
