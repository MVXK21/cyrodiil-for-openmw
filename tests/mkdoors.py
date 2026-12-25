"""Writes tests/doors0-2: enter every interior through one of its own doors, as the player would, and see where that leads.
From the project folder: python tests/mkdoors.py, then tests/run.sh 900 doors0 doors1 doors2 with LINES_OUT=2000. Takes about ten minutes."""
import sys,os,json,struct,shutil,collections;sys.path.insert(0,'tools')
import tes4,config;from tes4 import z
R=tes4.load(config.BUILD+'/CyrodiilWorld.esm');ref={r.id:r for r in R if r.type=='REFR'};name={r.id:z(r.d().get(b'EDID',b'')) for r in R if r.type=='CELL'};best={}
for r in ref.values():
    d=r.d()
    if b'XTEL' not in d:continue
    t=ref[struct.unpack_from('<I',d[b'XTEL'])[0]];l=d[b'XLOC'][0] if b'XLOC' in d else 0
    if t.world is None and t.cell!=r.cell:
        k=(l,r.world is None,r.id)
        if t.cell not in best or k<best[t.cell][0]:best[t.cell]=(k,r)
L=[(c,r,k[0]) for c,(k,r) in sorted(best.items())];print('interiors with an entrance',len(L),'behind a lock',sum(x[2]>0 for x in L))
for n in range(3):
    d='tests/doors%d'%n;os.makedirs(d+'/scripts',exist_ok=True);shutil.copy('tests/hop/scripts/unpause.lua',d+'/scripts/')
    open(d+'/doors.omwscripts','w',newline='\n').write('GLOBAL: scripts/doors_g.lua\nPLAYER: scripts/unpause.lua\nPLAYER: scripts/doors_p.lua\n')
    # target cell, name, door, cell of the door, lock, map square if outdoors
    open(d+'/scripts/list.lua','w',newline='\n').write('return{\n'+''.join("{'%06x',%s,'%06x','%06x',%d,%s},\n"%(c,json.dumps(name[c],ensure_ascii=False),r.id,r.cell,l,'%d,%d'%tuple(v//4096 for v in struct.unpack_from('<2f',r.d()[b'DATA'])) if r.world else 'nil') for c,r,l in L[n::3])+'}\n')
    open(d+'/scripts/doors_p.lua','w',newline='\n').write("""-- is there a floor under the player?
local self=require('openmw.self');local nearby=require('openmw.nearby');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types')
types.NPC.stats.skills.security(self).base=500 -- locks are not what is tested here
return{eventHandlers={DFloor=function(i) local p=self.position;local h=nearby.castRay(p+util.vector3(0,0,40),p-util.vector3(0,0,400),{ignore=self});core.sendGlobalEvent('DAnswer',{i,h.hit}) end}}
""")
    open(d+'/scripts/doors_g.lua','w',newline='\n').write("""local world=require('openmw.world');local types=require('openmw.types');local L=require('scripts.list')
local i,t,pre,state=0,-8,nil,'next';local ok,bad,floor=0,0,0
local function id(o) return ('000000'..tostring(o.id):match('%x+$')):sub(-6):lower() end
local function result(w) bad=bad+1;print('GT BAD',L[i][2],w,'lock',L[i][5]) end
return{engineHandlers={onUpdate=function(dt) t=t+dt;local p=world.players[1];if not p or t<0 then return end
 if not pre then for k=1,#world.cells do local x=world.cells[k];if x and tostring(x.id):find('FormId') then pre=tostring(x.id):gsub('%x%x%x%x%x%x$','');break end end;world.createObject('pick_master',99):moveInto(types.Actor.inventory(p)) end
 if state=='next' then i=i+1;local e=L[i];if not e then if i==#L+1 then print('GT finished entered',ok,'floor under the player',floor,'bad',bad);i=i+1 end;t=-1e9;return end
  if i%50==0 then print('GT at',i,'entered',ok,'floor',floor,'bad',bad) end
  local c=world.getCellById(pre..e[4]);if e[6] then c=world.getExteriorCell(e[6],e[7],c) end
  local door;for _,o in ipairs(c:getAll(types.ESM4Door)) do if id(o)==e[3] then door=o end end
  if not door then result('door not found') return end
  local good,err=pcall(function() door:activateBy(p) end);if not good then result('cannot activate '..tostring(err)) return end
  state='wait';t=0
 elseif state=='wait' then
  if id(p.cell)==L[i][1] and t>.5 then ok=ok+1;state='floor';p:sendEvent('DFloor',i);t=0 elseif t>4 then result('not entered, player is in '..tostring(p.cell.id)..' '..p.cell.name);state='next' end
 elseif state=='floor' and t>2 then result('no answer');state='next' end end},
 eventHandlers={DAnswer=function(a) if a[1]==i and state=='floor' then if a[2] then floor=floor+1 else print('GT NOFLOOR',L[i][2]) end;state='next' end end}}
""")
