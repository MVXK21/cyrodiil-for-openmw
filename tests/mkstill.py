"""Writes tests/still0-2: use every door that can neither swing nor lead anywhere. python tests/mkstill.py, then tests/run.sh 90 still0 still1 still2.
Those that belong to a real door must take the player to where that one leads, all others must stay where they are."""
import sys,os,re,struct;sys.path.insert(0,'tools');sys.dont_write_bytecode=True
import tes4,config
R=tes4.load(config.BUILD+'/CyrodiilWorld.esm');B={r.id:r for r in R}
t=open(config.BUILD+'/scripts/cyrodiil/objects_data.lua',encoding='utf8').read();t=t[t.index('D.still='):t.index('D.owners=')];L=re.findall(r"\['(\w{6})'\]=\{'([\w,]*)'",t);print('doors',len(L))
for n in range(3):
    d='tests/still%d'%n;os.makedirs(d+'/scripts',exist_ok=True);o=[]
    for i,to in L[n::3]:
        r=B[int(i,16)];x,y,h=struct.unpack_from('<3f',r.d()[b'DATA']);g='%d,%d'%(x//4096,y//4096) if r.world else 'nil,nil'
        T=[struct.unpack_from('<I3f',B[int(k,16)].d()[b'XTEL']) for k in to.split(',') if k]
        o.append("{'%s','%06x',%s,%.0f,%.0f,%.0f,{%s}},\n"%(i,r.cell,g,x,y,h,','.join('{%.0f,%.0f,%.0f}'%v[1:] for v in T)))
    open(d+'/still%d.omwscripts'%n,'w',newline='\n').write('GLOBAL: scripts/still_g.lua\n')
    open(d+'/scripts/list.lua','w',newline='\n').write('return{\n'+''.join(o)+'}\n')
    open(d+'/scripts/still_g.lua','w',newline='\n').write("""local world=require('openmw.world');local types=require('openmw.types');local util=require('openmw.util');local core=require('openmw.core');local V=util.vector3;local L=require('scripts.list')
local i,t,state,door,from,good,bad,led=0,-9,'next',nil,nil,0,0,0
local function id(o) return ('000000'..tostring(o.id):match('%x+$')):sub(-6):lower() end
return{engineHandlers={onUpdate=function(dt) t=t+dt;local p=world.players[1];if not p or t<0 then return end
 if state=='next' then i=i+1;local e=L[i];if not e then if i==#L+1 then print('GT finished good',good,'of these led on',led,'bad',bad) end;t=-1e9;return end
  local c=world.getCellById(core.getFormId('CyrodiilWorld.esm',tonumber(e[2],16)));if e[3] then c=world.getExteriorCell(e[3],e[4],c) end;p:teleport(c,V(e[5],e[6],e[7]+20));state='use';t=0
 elseif state=='use' and t>.4 then door=nil;for _,o in ipairs(p.cell:getAll(types.ESM4Door)) do if id(o)==L[i][1] then door=o end end;t=0
  if not door then bad=bad+1;print('GT BAD not found',L[i][1]);state='next' return end
  from=p.position;door:activateBy(p);state='look'
 elseif state=='look' and t>.4 then local e=L[i];local ok=false
  if #e[8]==0 then ok=door.enabled and (V(p.position.x,p.position.y,0)-V(from.x,from.y,0)):length()<60 else for _,d in ipairs(e[8]) do if (p.position-V(d[1],d[2],d[3])):length()<140 then ok=true end end;if ok then led=led+1 end end
  if ok then good=good+1 else bad=bad+1;print('GT BAD',e[1],p.cell.name,'targets',#e[8],'from',from,'to',p.position,'still there',door:isValid() and door.enabled) end;state='next';t=0 end end}}
""")
