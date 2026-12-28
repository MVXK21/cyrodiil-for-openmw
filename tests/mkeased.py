"""Writes tests/eased0-2: every door of tools/locks.py, used by an ordinary character (Security 5 for open doors, 45 and journeyman picks for those to pick). python tests/mkeased.py, then
tests/run.sh 130 eased0 eased1 eased2. Doors between places must lead to the other place, with a floor there; doors inside must not say that they are locked; sealed ones must stay shut."""
import sys,os,struct,shutil;sys.path.insert(0,'tools')
import tes4,config,locks
R=tes4.load(config.BUILD+'/CyrodiilWorld.esm');ref={r.id:r for r in R if r.type=='REFR'};L=[]
for kind,l in(('open',locks.OPEN),('pick',locks.PICK),('sealed',locks.SEALED),('pass',locks.PASS)):
    for i in sorted(l):
        r=ref[i];d=r.d();p=struct.unpack_from('<2f',d[b'DATA']);t=ref.get(struct.unpack_from('<I',(ref[locks.PASS.get(i,i)].d()).get(b'XTEL',b'\0'*4))[0])
        L.append("{'%06x','%s','%06x',%s,%s},"%(i,kind,r.cell,"'%06x'"%(t.world or t.cell) if t else 'false','%d,%d'%(p[0]//4096,p[1]//4096) if r.world else 'nil'))
for k in range(3):
    d='tests/eased%d'%k;shutil.rmtree(d,ignore_errors=True);os.makedirs(d+'/scripts');shutil.copy('tests/hop/scripts/unpause.lua',d+'/scripts/')
    open(d+'/eased%d.omwscripts'%k,'w',newline='\n').write('GLOBAL: scripts/ea_g.lua\nPLAYER: scripts/unpause.lua\nPLAYER: scripts/ea_p.lua\n')
    open(d+'/scripts/list.lua','w',newline='\n').write('return{\n'+'\n'.join(L[k::3])+'\n}\n')
    open(d+'/scripts/ea_p.lua','w',newline='\n').write("""local self=require('openmw.self');local types=require('openmw.types');local nearby=require('openmw.nearby');local util=require('openmw.util');local core=require('openmw.core')
return{eventHandlers={ESkill=function(n) local s,a=types.NPC.stats.skills.security(self),types.Actor.stats.attributes;s.base=n;a.agility(self).base=50;a.luck(self).base=40;types.Actor.stats.dynamic.fatigue(self).current=200 end,
 CypSay=function(t) core.sendGlobalEvent('ESaid',t) end,EFloor=function() local p=self.position;core.sendGlobalEvent('EFloorIs',nearby.castRay(p+util.vector3(0,0,40),p-util.vector3(0,0,400),{ignore=self}).hit) end}}
""")
    open(d+'/scripts/ea_g.lua','w',newline='\n').write("""local world=require('openmw.world');local types=require('openmw.types');local util=require('openmw.util');local L=require('scripts.list')
local i,t,pre,st,door,said,tries,good=0,-8,nil,'go',nil,nil,0,0
local function id(o) return ('000000'..tostring(o.id):match('%x+$')):sub(-6):lower() end
local function done(ok,w) if ok then good=good+1 end;print('GT',ok and 'OK' or 'BAD',L[i][1],L[i][2],w,'tries',tries,said or '');st='go';t=0 end
return{eventHandlers={ESaid=function(x) said=x end,EFloorIs=function(h) if st=='floor' then done(h,'led to '..world.players[1].cell.name..(h and '' or ' WITHOUT FLOOR')) end end},engineHandlers={onUpdate=function(dt) t=t+dt;local p=world.players[1];if not p or t<0 then return end
 if not pre then for n=1,#world.cells do local x=world.cells[n];if x and tostring(x.id):find('FormId') then pre=tostring(x.id):gsub('%x%x%x%x%x%x$','');break end end;world.createObject('pick_journeyman_01',300):moveInto(types.Actor.inventory(p)) end
 if st=='go' then i=i+1;local e=L[i];if not e then print('GT finished good',good,'of',#L);t=-1e9;return end;local c=world.getCellById(pre..e[3]);if e[5] then c=world.getExteriorCell(e[5],e[6],c) end;door=nil
  for _,o in ipairs(c:getAll(types.ESM4Door)) do if id(o)==e[1] then door=o end end;said=nil;tries=0;if not door then return done(false,'no door') end
  p:sendEvent('ESkill',e[2]=='open' and 5 or 45);p:teleport(c,door.position+util.vector3(0,0,10));st='there';t=0
 elseif st=='there' and t>1 then said=nil;tries=tries+1;door:activateBy(p);st='used';t=0
 elseif st=='used' and t>(tries>1 and .3 or .8) then local e=L[i];local at=id(p.cell);if p.cell.isExterior then at=id({id=p.cell.worldSpaceId}) end
  local moved=not door.enabled -- OpenMW cannot swing these doors: an open one is gone for five seconds
  if e[2]=='sealed' then return done(said=='This door does not open.' and not moved,'stays shut') end
  if said and said:find('lock') or said and said:find('Lock') then if said~='Lock picked.' then if e[2]=='pick' and tries<60 then st='there';t=1;return end;return done(false,'locked') end end
  if e[4] then if at==e[4] then st='floor';t=0;p:sendEvent('EFloor') elseif t>4 then done(false,'player is in '..p.cell.name) end
  elseif t>1.2 or moved then done(moved,moved and 'opens' or 'did not open') end
 elseif st=='floor' and t>3 then done(false,'no answer') end end}}
""")
print(len(L),'doors')
