"""python tests/mkmap.py [FOLDER_OF_NGLA FOLDER_OF_NGLA_1.2.1]: writes the tests of the map and compass into tests/_run/, to be run with  tests/pictures.ps1 -made -name NAME -secs 150
  cymap0 alone     cymap1 with the new NGLA (its scripts over the data of 1.2.1)     cymap2 with NGLA 1.2.1, which knows nothing of Cyrodiil     cymap3 and cymap9 travel to twelve places     cymap4 saves, loads, and loads a save of the paper map
  cymap5 and cymap6: real presses of the M key, alone and with NGLA 1.2.1     cymap10: a companion and an enemy on fast travel     cymap7, cymap8: a big list (-load its save.omwsave, 500 s), with the new NGLA and as it is
The test folders hold copies of map.lua and compass.lua with a few inner functions made public (T)."""
import os,sys,re,shutil,random
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/');os.chdir(ROOT);NEW,OLD=(sys.argv[1:3]+[None,None])[:2]
HOOK='''local T={key=function() onKeyPress({code=mapKey()}) end,visible=function() return visible and mode end,land=function() return land.key end,find=function(q) runSearch(q);local s={};for _,l in ipairs(results) do s[#s+1]=l.n end;return results,table.concat(s,'; ') end,
 pick=function(l) selectResult(l) end,track=trackLocation,pin=addPin,popup=function(l) openPopup(l,v2(200,150)) end,popupOpen=function() return popupLoc~=nil end,click=function(l) activateMarker(l,v2(200,150)) end,blocked=travelBlocked,go=startTravel,seen=function(n) return visited['cyrodiil:'..n:lower()]==true end,
 tracked=function() local s={};for _,t in ipairs(tracked) do s[#s+1]=t.name end;return #tracked,table.concat(s,'; ') end,marks=function() return #marks end,one=function(n) for _,l in ipairs(lands.cyrodiil.data.locations) do if l.n==n then return l end end end,all=function() return lands.cyrodiil.data.locations end,
 spot=playerSpot,zoom=function(z) zoomTo(z) end,clear=function() tracked={} end,load=function(d) onLoad(d) end,exits=function() return lands.exitsOf(land,self.cell.name) end,header=function() return header and header.layout.props.text end}
'''
G='''local FR;local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types')
local function fid(n) return world.getCellById(core.getFormId('CyrodiilWorld.esm',n)) end
return{eventHandlers={MtOut=function(d) world.players[1]:teleport(world.getExteriorCell(math.floor(d[1]/4096),math.floor(d[2]/4096),fid(0x023777)),util.vector3(d[1],d[2],d[3]),{onGround=true}) end,
 MtIn=function(d) world.players[1]:teleport(fid(d[1]),util.vector3(d[2],d[3],d[4]),{onGround=true}) end,MtHome=function() world.players[1]:teleport(world.getExteriorCell(-2,-9),util.vector3(-11200,-71000,200),{onGround=true}) end,
 MtFriend=function() local p=world.players[1];FR=world.createObject('fargoth',1);FR:teleport(p.cell,p.position+util.vector3(80,0,0));FR:sendEvent('StartAIPackage',{type='Follow',target=p,cancelOther=true}) end,
 MtWhere=function() local p=world.players[1];print((FR.cell.isExterior and (FR.position-p.position):length()<400) and 'TRY ok    the companion came along' or 'TRY WRONG the companion stayed',FR.position) end,
 MtFoe=function() local p=world.players[1];local o=world.createObject('cyp_bandit_l01_0',1);o:teleport(p.cell,p.position+util.vector3(0,300,0));o:sendEvent('StartAIPackage',{type='Combat',target=p,cancelOther=true}) end,
 MtMark=function() world.players[1]:sendEvent('CypMap_Mark',{id='from_global',name='From a global script',x=20000,y=60000}) end,
 MtCount=function() local n,e=0,0;for _,a in ipairs(world.activeActors) do if a.type==types.NPC and a~=world.players[1] then n=n+1;if a.enabled then e=e+1 end end end;print('TRY   people here',n,'awake',e) end}}
'''
M='''local menu=require('openmw.menu')
return{eventHandlers={MtSave=function() print('TRY saving',pcall(menu.saveGame,'map test','maptest')) end,MtLoad=function() local dir=menu.getCurrentSaveDir();for s in pairs(menu.getSaves(dir)) do menu.loadGame(dir,s) return end end}}
'''
HEAD='''local core=require('openmw.core');local self=require('openmw.self');local I=require('openmw.interfaces');local types=require('openmw.types');local storage=require('openmw.storage');local util=require('openmw.util');local nearby=require('openmw.nearby')
local S,i,t={},1,0;local X=I.CyrodiilMap;local T;local WHAT='@WHAT@'
local function add(d,f) S[#S+1]={d,f} end;local function say(...) print('TRY',...) end;local function pic(n) return function() print('TRY PICTURE '..n) end end
local function ev(e,d) return function() core.sendGlobalEvent(e,d) end end;local function close() I.UI.setMode() end;local function open(w) return function() I.UI.setMode('Interface',w) end end
local function ok(what,yes,...) print(yes and 'TRY ok   ' or 'TRY WRONG',what,...) end
local function win() local s='';for _,w in ipairs({'Map','Inventory','Magic','Stats'}) do s=s..(I.UI.isWindowVisible(w) and w..' ' or '') end;return s end
local function compass() return I.CypCompassT.visible() end;local function old() return I.NGLA and I.NGLA.version end
local travel=storage.playerSection('SettingsCypMapFastTravel')
'''
TAIL='''
add(1,function() say('over') end)
return{engineHandlers={onFrame=function() T=I.CyrodiilMap and I.CyrodiilMap.T;t=t+math.min(core.getRealFrameDuration(),.1);if S[i] and t>=S[i][1] then t=0;local good,e=pcall(S[i][2]);if not good then print('TRY WRONG step',i,e) end;i=i+1 end end@MORE@}}
'''
A='''-- Morrowind, Cyrodiil, a room, Morrowind again
add(7,function() ok('start in Morrowind',types.Player.isCharGenFinished(self) and not tostring(self.cell.worldSpaceId):find('FormId'),self.cell.name);ok('our compass is off there',not compass());ok('fast travel is off by default',travel:get('enabled')==false,travel:get('enabled'));ok('only visited places by default',travel:get('visitedOnly')==true) end)
if WHAT~='new' and WHAT~='old' then add(.3,function() T.key() end);add(.6,function() ok('M does nothing in Morrowind',I.UI.getMode()==nil and not T.visible(),I.UI.getMode()) end) end
add(.3,open());add(.8,function() ok('the map window of Morrowind is there',I.UI.isWindowVisible('Map') and not T.visible(),win()) end);add(.1,pic('morrowind1'));add(.5,close)
add(.3,ev('MtOut',{18920,47980,282}));add(9,function() ok('compass in Cyrodiil',compass()==(WHAT~='new'),compass(),'NGLA',old(),'their compass on',storage.playerSection('SettingsNGLACompass'):get('enabled'));ok('switched off by the new NGLA only',X.isOn()==(WHAT~='new')) end);add(.1,pic('compass1'))
add(.3,function() T.key() end);add(1.2,function() ok('M opens the large map',(T.visible()=='full')==(WHAT~='new'),T.visible(),win(),T.header()) end);add(.2,pic('full'));add(.5,function() if WHAT~='new' then T.zoom(.12) end end);add(.6,pic('whole'));add(.5,function() T.key() end);add(.6,function() ok('M closes it',I.UI.getMode()==nil and not T.visible(),I.UI.getMode());close() end)
for k=1,3 do add(.4,open());add(.8,function() ok('inventory '..k,WHAT=='new' and I.UI.isWindowVisible('Map') or WHAT~='new' and T.visible()=='compact' and win()=='Inventory Magic Stats ',T.visible(),win()) end);if k==1 then add(.1,pic('inventory')) end;add(.3,close) end
add(.4,open({windows={'Map'}}));add(.9,function() ok('another mod opens the map alone',WHAT=='new' or T.visible()=='full' and not I.UI.isWindowVisible('Map'),T.visible(),win()) end);add(.3,close);add(.5,function() ok('all closed',I.UI.getMode()==nil and not T.visible()) end)
if WHAT~='new' then
 add(.3,function() for _,q in ipairs({'bruma','vilverin','novaroma'}) do local r,s=T.find(q);ok('search '..q,#r>0,s) end end)
 add(.2,function() T.key() end);add(.8,function() T.pick(T.one("Bruma, Novaroma")) end);add(.6,pic('search'));add(.2,function() T.click(T.one('Vilverin'));local n,s=T.tracked();ok('a click marks while fast travel is off',n==1 and not T.popupOpen(),s);for _,n in ipairs({'Bruma, Novaroma','Bruma','Fort Nikel','Weynon House'}) do T.track(T.one(n)) end;n,s=T.tracked();ok('five tracked',n==5,s);T.track(T.one('Fort Ash'));ok('a sixth is refused',T.tracked()==5) end)
 add(.2,function() for k=1,6 do X.mark{id='m'..k,name='Mark '..k,x=10000*k,y=50000} end;X.mark{id='m1',name='Mark 1, moved',x=20000,y=52000,color=util.color.rgb(1,.3,.3)};core.sendGlobalEvent('MtMark') end);add(.7,function() ok('six marks and one from a global script',T.marks()==7 and #X.getTracked()==12,T.marks(),#X.getTracked()) end);add(.1,pic('marks'));add(.3,close);add(.8,pic('compass2'))
 add(.2,function() T.clear();X.unmark('from_global');for k=2,6 do X.unmark('m'..k) end;X.mark{id='m1',name='Mark here',x=self.position.x+100,y=self.position.y} end);add(1.5,function() ok('standing on a mark does not remove it',T.marks()==1);X.unmark('m1');ok('a script does',T.marks()==0) end)
 add(.2,function() T.track(T.one('Bruma, Novaroma')) end);add(.2,ev('MtIn',{0x02c170,591,-564,-41}));add(4,function() local e=T.exits();ok('way out known in a shop',e~=nil,self.cell.name,e and e[1][3],e and e[1][4]);ok('compass indoors',compass());local x,y=T.spot();ok('place on the map indoors',math.abs(x-18900)<30000,x,y) end);add(.1,pic('indoors'));add(.2,open());add(.9,pic('indoors2'));add(.2,close)
 add(.2,function() travel:set('enabled',true);local l=T.one('Cheydinhal');ok('fast travel: not to places never seen',(T.blocked(l) or ''):find('been to')~=nil,T.blocked(l));travel:set('visitedOnly',false);ok('free if switched on',T.blocked(l)==nil,T.blocked(l));T.go(T.one('Imperial City, Market District')) end);add(9,function() ok('arrived in the Market District',(self.position-util.vector3(T.one('Imperial City, Market District').x,T.one('Imperial City, Market District').y,self.position.z)):length()<6000,self.position);ok('seen now',T.seen('Imperial City, Market District')) end);add(.1,ev('MtCount'));add(.2,pic('market'))
 add(.1,function() T.key() end);add(.8,function() T.popup(T.one('Cheydinhal')) end);add(.5,pic('popup'));add(.2,close);add(.1,function() travel:set('enabled',false);travel:set('visitedOnly',true) end)
else
 add(.3,function() ok('the new NGLA has the map of Cyrodiil',#I.NGLA.getTracked()==0);X.mark{id='job',name='Mark of a job',x=20000,y=52000};ok('our mark went to NGLA',#I.NGLA.getTracked()==1,#I.NGLA.getTracked()) end);add(.5,pic('compass2'));add(.2,open({windows={'Map'}}));add(1.2,pic('nglafull'));add(1.2,close);add(.2,function() X.unmark('job');ok('and is gone again',#I.NGLA.getTracked()==0) end)
end
add(.5,ev('MtHome'));add(8,function() ok('back in Morrowind: compass off',not compass(),'their compass on',storage.playerSection('SettingsNGLACompass'):get('enabled'));if WHAT~='new' then local n,s=T.tracked();ok('what was tracked is kept, and not shown here',n==1 and #X.getTracked()==0,s) end end)
add(.3,open());add(.8,function() ok('the map of Morrowind again',I.UI.isWindowVisible('Map') and not T.visible(),win()) end);add(.1,pic('morrowind2'));add(.3,close)
'''
B='''local P={@PLACES@}
add(7,function() travel:set('enabled',true);travel:set('visitedOnly',false) end);add(.1,ev('MtOut',{18920,47980,282}));add(9,function() end)
for _,n in ipairs(P) do add(.1,ev('MtOut',{18920,47980,282}));add(3.5,function() T.go(T.one(n)) end);add(5,function() local l=T.one(n);local d=math.sqrt((l.x-self.position.x)^2+(l.y-self.position.y)^2);local r=nearby.castRay(self.position+util.vector3(0,0,100),self.position-util.vector3(0,0,600),{ignore=self});local x,y=T.spot();ok(n,d<math.max(l.r or 0,1700) and r.hit and math.abs(x-self.position.x)<1,'distance',math.floor(d),'floor',r.hit and math.floor(self.position.z-r.hitPos.z),'seen',T.seen(n)) end) end
add(.1,function() travel:set('enabled',false);travel:set('visitedOnly',true) end)
'''
C='''local loaded,SEEN=false
add(7,ev('MtOut',{17000,45000,350}));add(9,function() T.track(T.one('Vilverin'));T.pin(30000,60000);X.mark{id='job',name='Mark of a job',x=20000,y=52000,color=util.color.rgb(1,.3,.3)};local m=0;for _,l in ipairs(T.all()) do if T.seen(l.n) then m=m+1;SEEN=l.n end end;ok('places near here count as seen',m>0,m,SEEN);X.mark{id='seen',name=SEEN or '',x=1,y=1} end);add(.5,function() types.Player.sendMenuEvent(self,'MtSave') end);add(2,function() T.clear();X.unmark('job');X.unmark('seen') end);add(.5,function() types.Player.sendMenuEvent(self,'MtLoad') end);add(60,function() end)
local function again() loaded=true;S={};i=1;t=0
 add(5,function() local n,s=T.tracked();ok('tracked places and a pin after loading',n==2,s);local m,s;for _,x in ipairs(X.getTracked()) do if x.mark then if x.name=='Mark of a job' then m=x else s=x.name end end end;ok('the mark too, with its color',m and m.name=='Mark of a job' and m.color.g<.4,m and m.color);ok('places seen',s and T.seen(s),s);X.unmark('seen');X.unmark('job');ok('a mark from before loading can be removed',T.marks()==0) end)
 add(.2,function() I.CyrodiilMap.T.load{version=1,known={['Anvil']=true,['Imperial City']=true,['@VILVERIN@']=true,['nothing']=true},last={x=20000,y=50000}} end)
 add(.2,function() ok('a save of the paper map',T.seen('Anvil') or T.seen('City of Anvil'),T.tracked());ok('isKnown by number',X.isKnown('@VILVERIN@') and T.seen('Vilverin'));ok('isKnown by name',X.isKnown('Anvil') and X.isKnown('Imperial City') and not X.isKnown('Leyawiin'));types.Player.sendMenuEvent(self,'MtSave') end)
 add(1,function() say('over') end) end
'''
def write(name,what,body,more='',extra=()):
    d='tests/_run/%s'%name;shutil.rmtree(d,ignore_errors=True);os.makedirs(d+'/user');o=d+'/data/scripts/cyrodiil/ngla';os.makedirs(o);os.makedirs(d+'/data/scripts/mt');w=lambda f,t:open(f,'w',encoding='utf8',newline='\n').write(t)
    t=open('src/mod/scripts/cyrodiil/ngla/map.lua',encoding='utf8').read();a='return host.finish {\n';b='        mark = setMark,\n';assert t.count(a)==1==t.count(b);t=t.replace(a,HOOK+'local done='+a[7:]).replace(b,'        T = T,\n'+b)+'T.load=function(d) done.engineHandlers.onLoad(d) end\nreturn done\n';w(o+'/map.lua',t)
    t=open('src/mod/scripts/cyrodiil/ngla/compass.lua',encoding='utf8').read();a='    engineHandlers = { onFrame = onFrame },';assert t.count(a)==1;w(o+'/compass.lua',t.replace(a,"    interfaceName='CypCompassT',interface={visible=function() return lastVisible end},\n"+a))
    w(d+'/data/mt.omwscripts','GLOBAL: scripts/mt/g.lua\nPLAYER: scripts/mt/p.lua\nMENU: scripts/mt/m.lua\n');w(d+'/data/scripts/mt/g.lua',G);w(d+'/data/scripts/mt/m.lua',M);w(d+'/data/scripts/mt/p.lua',HEAD.replace('@WHAT@',what)+body+TAIL.replace('@MORE@',more))
    s=open('profile/settings.cfg').read();w(d+'/settings.cfg',re.sub(r'resolution y.*','resolution y = 720',re.sub(r'resolution x.*','resolution x = 1280',s)))
    c=open('profile/openmw.cfg',encoding='utf8').read();c=re.sub(r'(?m)^user-data=.*','user-data="%s/%s/user"'%(ROOT,d),c);c=re.sub(r'(?m)^data=.*/testtools"\n','',c);lines=c.replace('content=tour.omwscripts','').rstrip().split('\n');N='content=NGLA Map and Tracking Overhaul.omwscripts'
    if what=='old':lines.insert(next(k for k,l in enumerate(lines) if l=='content=Cyrodiil.omwscripts'),N) # once before ours, once behind
    if what=='new':lines.append(N)
    lines+=['data="%s"'%x for x in extra]+['data="%s/%s/data"'%(ROOT,d),'data="%s/tests/god"'%ROOT,'content=mt.omwscripts','content=god.omwscripts'];w(d+'/openmw.cfg','\n'.join(lines)+'\n')
D='''local function key() print('TRY KEY 77 50') end
add(9,key);add(1.5,function() ok('the M key in Morrowind',old() and I.UI.getMode()=='Interface' or not old() and I.UI.getMode()==nil,I.UI.getMode(),win());ok('not our map',not T.visible()) end);add(.1,pic('m1'));add(.4,close)
add(.3,ev('MtOut',{18920,47980,282}));for k=1,2 do add(k==1 and 9 or 1,key);add(1.5,function() ok('the M key in Cyrodiil',T.visible()=='full' and not I.UI.isWindowVisible('Map'),I.UI.getMode(),T.visible(),win()) end);add(.1,pic('m2'));add(1.2,key);add(1.5,function() ok('M closes it',I.UI.getMode()==nil and not T.visible(),I.UI.getMode(),T.visible()) end) end
'''
write('cymap5','alone',D)
F='''add(7,function() travel:set('enabled',true);travel:set('visitedOnly',false) end);add(.1,ev('MtOut',{18920,47980,282}));add(9,ev('MtFriend'));add(1.5,function() T.go(T.one('Bruma')) end);add(9,function() local l=T.one('Bruma');ok('in Bruma',math.abs(l.x-self.position.x)<6000,self.position) end);add(.1,ev('MtWhere'))
add(.5,ev('MtFoe'));add(2,function() T.go(T.one('Leyawiin')) end);add(4,function() local l=T.one('Bruma');ok('no fast travel while attacked',math.abs(l.x-self.position.x)<6000,self.position) end);add(.1,function() travel:set('enabled',false);travel:set('visitedOnly',true) end)
'''
write('cymap10','alone',F)
if OLD:write('cymap6','old',D,'',(OLD,))
E='''t=-25;local n0
add(1,function() ok('in Cyrodiil, from the save',tostring(self.cell.id):find('FormId')~=nil or tostring(self.cell.worldSpaceId):find('FormId')~=nil,self.cell.name) end);add(.1,ev('MtOut',{18920,47980,282}))
add(12,function() ok('ours is off, theirs is on',not X.isOn() and not compass(),'NGLA',old(),'seen before, paper map',T.seen('Imperial City, Market District')) end);add(.2,pic('list1'));add(.2,function() X.mark{id='job',name='Mark of a job',x=20000,y=52000};say('marks in NGLA',#I.NGLA.getTracked(),'of 1') end);add(1,pic('list2'))
add(.3,open({windows={'Map'}}));add(2,function() ok('their map alone',I.UI.isWindowVisible('Map') and not T.visible(),win()) end);add(.3,pic('list3'));add(.5,close);add(.5,open());add(2,function() ok('inventory',I.UI.isWindowVisible('Map') and not T.visible(),win()) end);add(.3,pic('list4'));add(.5,close)
add(.3,ev('MtHome'));add(12,function() ok('Morrowind',not compass()) end);add(.2,open());add(2,function() ok('the map there',I.UI.isWindowVisible('Map') and not T.visible(),win()) end);add(.3,pic('list5'));add(.5,close)
'''
def biglist(name,base,extra): # base: a folder made by modlist.py, with save.omwsave and the storage files
    write(name,'new',E)
    d='tests/_run/'+name;p=d+'/data/scripts/mt/p.lua';s=open(p,encoding='utf8').read();s=s.replace('onFrame=function() T=',"onFrame=function() if i==1 and t<-3 and math.floor(t*2)~=n0 then n0=math.floor(t*2);if I.UI.getMode() then I.UI.setMode() end;core.sendGlobalEvent('MtWake') end;T=");open(p,'w',encoding='utf8',newline='\n').write(s)
    p=d+'/data/scripts/mt/g.lua';s=open(p,encoding='utf8').read().replace('MtOut=',"MtWake=function() for tag in pairs(world.getPausedTags()) do world.unpause(tag) end end,MtOut=",1);open(p,'w',encoding='utf8',newline='\n').write(s)
    c=open(base+'/openmw.cfg',encoding='utf8').read();c=c.replace(base+'/user',ROOT+'/'+d+'/user');c='\n'.join(l for l in c.split('\n') if 'tests/jaillist' not in l and l not in('content=jaillist.omwscripts','content=jailtest.omwaddon')).rstrip()
    open(d+'/openmw.cfg','w',encoding='utf8',newline='\n').write('\n'.join([c,*('data="%s"'%x for x in extra),'data="%s/%s/data"'%(ROOT,d),'content=mt.omwscripts'])+'\n')
    for f in('save.omwsave','settings.cfg','global_storage.bin','player_storage.bin','input_v3.xml','shaders.yaml'):
        if os.path.exists(base+'/'+f):shutil.copy(base+'/'+f,d)
if os.path.exists('tests/_run/jaillist/save.omwsave'):biglist('cymap7',ROOT+'/tests/_run/jaillist',(NEW+'/mod',));biglist('cymap8',ROOT+'/tests/_run/jaillist',())
L=re.findall(r'\{n="([^"\\]+)", x=\S+, y=\S+, k="(\w)"([^\n]*)',open('Cyrodiil/scripts/NGLA/lands/cyrodiil/data.lua',encoding='utf8').read());names=sorted({n for n,k,r in L if 't=true' not in r});cities=['City of Anvil','Leyawiin','Skingrad','Kvatch']
write('cymap0','alone',A)
if NEW:write('cymap1','new',A,'',(OLD,NEW+'/mod'))
if OLD:write('cymap2','old',A,'',(OLD,))
pick=[c for c in cities if c in names][:3]+random.Random(7).sample(names,9)
for n,l in(('cymap3',pick[:6]),('cymap9',pick[6:])):write(n,'alone',B.replace('@PLACES@',','.join('"%s"'%x for x in l)))
v=re.search(r'\["(\w{6})"\]="Vilverin"',open('Cyrodiil/scripts/cyrodiil/map_places.lua',encoding='utf8').read())[1];write('cymap4','alone',C.replace('@VILVERIN@',v),',onSave=function() return{} end,onLoad=function() if not loaded then again() end end')
print('places for cymap3',pick)
