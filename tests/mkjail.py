"""python tests/mkjail.py: writes the tests jail0-jail2 (jail and fines; jail.lua, jail_player.lua). Run: tests/pictures.ps1 -name jail0 -secs 150, all three at once if you like.
A small plugin calls the very commands that the guards' lines call (GotoJail, PayFine, PayFineThief) while the window of the conversation is open, so nothing has to be clicked. jailclick clicks the real line."""
import struct,os,shutil
sub=lambda t,b:t+struct.pack('<I',len(b))+b
def rec(t,*s):b=b''.join(sub(*x) for x in s);return t+struct.pack('<III',len(b),0,0)+b
text=b'\r\n'.join([b'begin jt_script',b'if ( jt_do == 4 )',b'set jt_do to 0',*(b'ModRegion "%s" 0 0 0 0 0 0 100 0 0 0'%r for r in(b'Ashlands Region',b'West Gash Region',b'Bitter Coast Region',b'Ascadian Isles Region')),b'elseif ( jt_do == 1 )',b'set jt_do to 0',b'GotoJail',b'elseif ( jt_do == 2 )',b'set jt_do to 0',b'PayFine',b'elseif ( jt_do == 3 )',b'set jt_do to 0',b'PayFineThief',b'endif',b'end jt_script'])
body=[rec(b'GLOB',(b'NAME',b'jt_do\0'),(b'FNAM',b's'),(b'FLTV',struct.pack('<f',0))),
 rec(b'SCPT',(b'SCHD',b'jt_script'.ljust(32,b'\0')+struct.pack('<5I',0,0,0,0,0)),(b'SCTX',text)),rec(b'SSCR',(b'DATA',b'4711'),(b'NAME',b'jt_script'))]
esp=rec(b'TES3',(b'HEDR',struct.pack('<fI32s256sI',1.3,0,b'test',b'test',len(body))),(b'MAST',b'Morrowind.esm\0'),(b'DATA',bytes(8)))+b''.join(body)
# name, where: interior ID or exterior world with a spot, bounty, what is done (1 jail, 2 fine, 3 Thieves Guild), what else. Thefts: number in tests/theft/scripts/list.lua
T='0x023777';CASES=[
 ["{'IC street, jail',{%s,31799,70699,3528},40,1,steal=1,friend=true}"%T,"{'Anvil, fine, chest used before',{%s,-192030,-30102,391},250,2,steal=2}"%T,"{'Anvil, jail for 5 days',{%s,-192030,-30102,391},550,1,steal=3}"%T],
 ["{'shop, jail',{0x02c170,591,-564,-41},40,1,steal=1,box=true,friend=true}","{'cave, jail',{0x03c2cd,1554,4986,-218},250,1,steal=2}","{'shop, fine',{0x02c168,-255,-176,-367},40,2,steal=4}","{'shop, Thieves Guild',{0x02c168,-255,-176,-367},40,3,steal=3,who='fargoth'}"],
 ["{'Balmora, jail',{'m',-22500,-15000,700},40,1,steal=1}","{'Balmora room, jail',{'r','Balmora, Guild of Mages'},40,1,steal=2}","{'IC street, two in the bag are honest',{%s,31799,70699,3528},40,1,steal=3,own=2}"%T]]
G=r'''-- written by tests/mkjail.py
local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types');local I=require('openmw.interfaces');local V=util.vector3
local L=require('scripts.list');local S=require('scripts.cases');local E={};local stole,day0,boxthing,friend,guard
local PR={'Buckmoth Legion Fort, Prison','Seyda Neen, Census and Excise Office','Moonmoth Legion Fort, Prison Towers','Pelagiad, South Wall','Ebonheart, Hawkmoth Legion Garrison'}
local function P() return world.players[1] end
local function num(o) return ('000000'..(tostring(o.id):match('0x(%x+)') or '')):sub(-6):lower() end
local function bag() local l={};for _,i in ipairs(types.Actor.inventory(P()):getAll()) do l[i.recordId]=(l[i.recordId] or 0)+i.count end;return l end
local function fid(n) return world.getCellById(core.getFormId('CyrodiilWorld.esm',n)) end
local function go(w) local p=P();if w[1]=='m' then p:teleport(world.getExteriorCell(math.floor(w[2]/8192),math.floor(w[3]/8192)),V(w[2],w[3],w[4]),{onGround=true}) elseif w[1]=='r' then p:teleport(world.getCellByName(w[2]),V(0,0,0),{onGround=true})
 elseif w[1]==0x023777 then p:teleport(world.getExteriorCell(math.floor(w[2]/4096),math.floor(w[3]/4096),fid(w[1])),V(w[2],w[3],w[4])) else p:teleport(fid(w[1]),V(w[2],w[3],w[4]),{onGround=true}) end end
E.Shop=function(k) world.mwscript.getGlobalVariables(P()).jt_do=4;local e=L[S[k].steal];stole=nil;boxthing=nil;go({e[2],e[5]+50,e[6]+50,e[7]+10}) end
E.Steal=function(k) local e=L[S[k].steal];local before=bag();E.before=before
 for _,ty in ipairs{'Miscellaneous','Ingredient','Potion','Armor','Weapon','Ammunition'} do for _,o in ipairs(P().cell:getAll(types['ESM4'..ty])) do if num(o)==e[4] then print('GT   lies there',o.recordId,o.count,o.enabled,'paused',world.isWorldPaused(),'sneaking',P().controls and 1);o:activateBy(P()) end end end end
E.Twins=function(w) local t={};for _,ty in ipairs{'Miscellaneous','Ingredient','Potion','Armor','Weapon'} do for _,o in ipairs(P().cell:getAll(types[ty])) do if o.recordId:find('^cyo_') and (o.position-P().position):length()<250 then t[#t+1]=o.recordId..' x'..o.count end end end;print('GT   twins lying near',w,table.concat(t,', ')) end
E.Stolen=function(k) for id,n in pairs(bag()) do if n>(E.before[id] or 0) then stole=id end end;if S[k].own and stole then world.createObject(stole,S[k].own):moveInto(types.Actor.inventory(P())) end
 if not bag()['iron dagger'] then world.createObject('iron dagger',1):moveInto(types.Actor.inventory(P()));world.createObject('gold_001',5000):moveInto(types.Actor.inventory(P())) end;print('GT ---',S[k][1],'| stolen',stole) end
E.Box=function() local c=world.createObject('com_chest_01',1);c:teleport(P().cell,P().position-V(0,0,20000));c.owner.recordId='fargoth';world.createObject('silver dagger',1):moveInto(types.Container.content(c));E.box=c;P():sendEvent('JtMode',{'Container',c}) end
E.BoxTake=function() for _,i in ipairs(types.Container.content(E.box):getAll()) do i:moveInto(types.Actor.inventory(P())) end;boxthing='silver dagger' end
E.Place=function(k) local h=S[k].honest;if h then stole=h;world.createObject(h,1):moveInto(types.Actor.inventory(P())) end;go(S[k][2]) end
E.Guard=function(k) local p=P();types.Player.setCrimeLevel(p,S[k][3])
 guard=world.createObject(S[k].who or 'cyp_guard_imperialcity_sc_ms',1);guard:teleport(p.cell,p.position+V(80,0,0));if S[k].friend then friend=world.createObject('fargoth',1);friend:teleport(p.cell,p.position+V(-80,0,0)) else friend=nil end end
E.JtWake=function() for tag in pairs(world.getPausedTags()) do world.unpause(tag) end end
E.Ally=function() if friend then friend:sendEvent('StartAIPackage',{type='Follow',target=P(),cancelOther=true}) end end
E.Talk=function() day0=world.getGameTime();P():sendEvent('JtMode',{'Dialogue',guard}) end
E.Do=function(k) world.mwscript.getGlobalVariables(P()).jt_do=S[k][4] end
E.Sky=function(w) local c=P().cell;local a,b=core.weather.getCurrent(c),core.weather.getNext(c);print('GT   sky',w,a and a.recordId,'next',b and b.recordId,core.weather.getTransition(c)) end
E.Report=function(k) local p=P();local b=bag();local function c(id) return id and (b[id] or 0) or '-' end
 print('GT',S[k][1],'| cell',p.cell.isExterior and tostring(p.cell.worldSpaceId):sub(1,30) or p.cell.name,'at',math.floor(p.position.x),math.floor(p.position.y),math.floor(p.position.z),'looks',string.format('%.2f',p.rotation:getYaw()),
  '| days',string.format('%.2f',(world.getGameTime()-day0)/86400),'| bounty',types.Player.getCrimeLevel(p),'| stolen in bag',c(stole),'from chest',c(boxthing),'dagger',c('iron dagger'),'gold',c('gold_001'))
 if friend then print('GT   follower at distance',friend.cell==p.cell or friend.cell.isExterior and p.cell.isExterior and math.floor((friend.position-p.position):length()),friend.cell.name) end
 local near=0;for _,a in ipairs(world.activeActors) do if a~=p and a.type==types.NPC and (a.position-p.position):length()<700 then near=near+1 end end;print('GT   people near',near)
 for _,o in ipairs(fid(0x02c17c):getAll(types.Container)) do if o.position.z<-9000 then local t={};for _,i in ipairs(types.Container.content(o):getAll()) do t[#t+1]=i.recordId..' x'..i.count end;print('GT   box in the Bastion, owner',o.owner.recordId,'|',table.concat(t,', ')) end end
 for _,n in ipairs(PR) do for _,o in ipairs(world.getCellByName(n):getAll(types.Container)) do if o.recordId=='stolen_goods' then local t={};for _,i in ipairs(types.Container.content(o):getAll()) do t[#t+1]=i.recordId..' x'..i.count end;if #t>0 then print('GT   in',n,table.concat(t,', ')) end end end end end
E.UseChest=function() go({0x02c17c,166,182,-290});world.createObject('cyo_imperialprisonkey',1):moveInto(types.Actor.inventory(P())) end
E.OpenChest=function() for _,o in ipairs(P().cell:getAll(types.ESM4Container)) do if num(o)=='08526f' then o:activateBy(P()) end end end
return{eventHandlers=E}
'''
PL=r'''-- written by tests/mkjail.py
local core=require('openmw.core');local I=require('openmw.interfaces');local self=require('openmw.self');local nearby=require('openmw.nearby');local util=require('openmw.util');local V=util.vector3;local S=require('scripts.cases');local Q,i,t={},1,-6;local sneak
local function add(d,f) Q[#Q+1]={d,f} end;local function g(e,a) return function() core.sendGlobalEvent(e,a) end end;local function off() I.UI.setMode() end
local function pic(n) return function() print('TRY PICTURE '..n) end end
if S[1].list then t=-25 end;local n0 -- a big list asks "Ready to resume?" and pauses the game
for k,c in ipairs(S) do
 if c[1]:find('used before') then add(0,g('UseChest'));add(4,g('OpenChest'));add(1,function() print('GT chest window',I.UI.getMode()) end);add(.3,off) end
 add(.5,g('Shop',k));add(2,function() sneak=c.list and not c.honest;I.Controls.overrideMovementControls(sneak or false) end);add(2,g('Steal',k));add(.5,g('Twins','.5 s'));add(c.list and 4 or .5,off);add(.3,g('Stolen',k));add(.1,function() sneak=false;I.Controls.overrideMovementControls(false);self.controls.sneak=false end)
 if c.box then add(.3,g('Box'));add(.6,g('BoxTake'));add(.5,off) end
 add(.5,g('Place',k));add(6,g('Guard',k));add(1,off);add(.3,g('Ally'));add(.5,off);add(.2,g('Talk'));add(1,g('Do',k));add(.6,off)
 add(1.2,function() print('GT   1.2 s later the window is',I.UI.getMode()) end);add(4,g('Sky','on release'));add(1,function() print('GT   window',I.UI.getMode());print('TRY PICTURE box'..k) end);add(.8,off);add(.7,pic('msg'..k));add(4,function()
  local p=self.position;local r=nearby.castRay(p+V(0,0,120),p-V(0,0,400),{ignore=self});print('GT   floor',r.hit and r.hitPos.z,'feet',p.z) end);add(.1,g('Sky','later'));add(.1,g('Report',k));add(.5,pic('after'..k)) end
add(1,function() print('TRY over') end)
-- the game's box with the days would stay open until somebody clicks: note its text instead (jailclick shows the real one)
return{interfaceName='UI',interface=setmetatable({showInteractiveMessage=function(m) print('GT   box:',(m:gsub('\n',' / '))) end},{__index=I.UI}),engineHandlers={onFrame=function() t=t+math.min(core.getRealFrameDuration(),.1);if sneak then self.controls.sneak=true end;if S[1].list and i==1 and t<-3 and math.floor(t*2)~=n0 then n0=math.floor(t*2);if I.UI.getMode() then I.UI.setMode() end;core.sendGlobalEvent('JtWake') end;while Q[i] and t>=Q[i][1] do t=0;local ok,e=pcall(Q[i][2]);if not ok then print('GT BAD',e) end;i=i+1;break end end},eventHandlers={JtMode=function(d) I.UI.setMode(d[1],{target=d[2]}) end}}
'''
CLICK=r'''-- written by tests/mkjail.py: the soldier's own question, answered with the mouse
local core=require('openmw.core');local I=require('openmw.interfaces');local self=require('openmw.self');local Q,i,t={},1,-6
local function add(d,f) Q[#Q+1]={d,f} end;local function g(e,a) return function() core.sendGlobalEvent(e,a) end end;local function off() I.UI.setMode() end
local function pic(n) return function() print('TRY PICTURE '..n,I.UI.getMode()) end end;local function click(x,y,w) return function() print('TRY CLICK '..x..' '..y..' '..w) end end
add(.5,g('Shop',1));add(4,g('Steal',1));add(1,off);add(.3,g('Stolen',1));add(.5,g('Place',1));add(6,g('Guard',1));add(1.5,g('Talk'));add(1,pic('question'))
add(1,click(JAILX,JAILY,'x1'));add(2,pic('answer'));add(.5,click(BYEX,BYEY,'x2'));add(1.5,pic('jail'));add(7,pic('released'));add(.1,g('Sky','on release'));add(1,click(639,388,'x3'));add(1,pic('days'));add(1,pic('days2'));add(4,g('Report',1));add(1,function() print('TRY over') end)
return{engineHandlers={onFrame=function() t=t+math.min(core.getRealFrameDuration(),.1);if Q[i] and t>=Q[i][1] then t=0;local ok,e=pcall(Q[i][2]);if not ok then print('GT BAD',e) end;i=i+1 end end},
 eventHandlers={JtMode=function(d) I.UI.setMode(d[1],{target=d[2]}) end,DialogueResponse=function(d) print('GT says',d.actor.recordId,d.recordId) end}}
'''
for a,b in(('JAILX',253),('JAILY',500),('BYEX',989),('BYEY',657)):CLICK=CLICK.replace(a,str(b))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
LIST=["{'list, IC street, jail',{%s,31799,70699,3528},40,1,steal=3,friend=true,list=true}"%T,"{'list, shop, jail',{0x02c168,-255,-176,-367},40,1,steal=4,box=true,honest='cyo_furboots'}"] # for a save in a big list, see HANDOFF.md
for n,c in enumerate(CASES+[["{'clicked, jail',{%s,31799,70699,3528},150,1,steal=3}"%T],LIST]):
    d='jail%d'%n if n<len(CASES) else('jailclick','jaillist')[n-len(CASES)];os.makedirs(d+'/scripts',exist_ok=True);w=lambda f,s:open(d+'/'+f,'w',encoding='utf8',newline='\n').write(s)
    open(d+'/jailtest.omwaddon','wb').write(esp);w(d+'.omwscripts','GLOBAL: scripts/j_g.lua\nPLAYER: scripts/j_p.lua\n');w('scripts/j_g.lua',G);w('scripts/j_p.lua',CLICK if d=='jailclick' else PL);w('scripts/cases.lua','return{\n'+',\n'.join(c)+'}\n');shutil.copy('theft/scripts/list.lua',d+'/scripts/')
