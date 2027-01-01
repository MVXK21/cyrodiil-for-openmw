"""python tests/marks.py [OLD CyrodiilNPCs.omwaddon]: who carries which guild mark in the finished plugin, and with a second file what else differs between the two.
Writes the test 'marks' (tests/run.sh 110 marks): everybody with a mark is made once and the game is asked for it; a sample is also spoken to, with a plugin whose lines depend on the marks."""
import sys,struct,collections,os
sys.path.insert(0,'tools');sys.dont_write_bytecode=True
import config,tes3
def read(f):
    d=open(f,'rb').read();p=0;o={};dial=''
    while p<len(d):
        t=d[p:p+4].decode();n=struct.unpack_from('<I',d,p+4)[0];b=d[p+16:p+16+n];p+=16+n;s=[];q=0
        while q<len(b):m=struct.unpack_from('<I',b,q+4)[0];s.append((b[q:q+4].decode('latin1'),b[q+8:q+8+m]));q+=8+m
        g=dict(reversed(s))
        if t=='DIAL':dial=g['NAME']
        k=(t,dial+g['INAM']) if t=='INFO' else (t,g['SCHD'][:32].rstrip(b'\0')) if t=='SCPT' else (t,g.get('NAME',b''));assert k not in o or t in('INFO','DIAL'),k;o[k]=s
    return o
new=read(config.BUILD+'/CyrodiilNPCs.omwaddon');who=collections.defaultdict(list);z=lambda b:b.rstrip(b'\0').decode('cp1252')
for (t,k),s in new.items():
    g=dict(s)
    if t=='NPC_' and 'SCRI' in g:assert ('SCPT',g['SCRI'].rstrip(b'\0')) in new;who[z(g['SCRI'])[9:]].append((z(k),z(g['FNAM'])))
print({g:len(l) for g,l in who.items()})
if '-l' in sys.argv:[print(g,*l,sep='\n   ') for g,l in who.items()]
if len(sys.argv)>1 and sys.argv[1]!='-l':
    old=read(sys.argv[1]);print('gone',[k for k in old if k not in new],'new',[k for k in new if k not in old]);n=collections.Counter()
    for k in old:
        if k in new and old[k]!=new[k]:n['only the mark' if [x for x in new[k] if x[0]!='SCRI']==old[k] else 'OTHER '+str(k)]+=1
    print('differ',dict(n))
def rec(t,*s):b=b''.join(a.encode()+struct.pack('<I',len(c))+c for a,c in s);return t.encode()+struct.pack('<III',len(b),0,0)+b
body=[rec('DIAL',('NAME',b'Greeting 0\0'),('DATA',b'\2'))];prev=b''
for g in who:
    i=b'MK_'+g.encode();body.append(rec('INFO',('INAM',i+b'\0'),('PNAM',prev+b'\0'),('NNAM',b'\0'),('DATA',struct.pack('<iibbbb',2,0,-1,-1,-1,0)),('NAME',b'Mark '+g.encode()),('SCVR',b'03sX0CYP_'+g.encode()),('INTV',struct.pack('<i',1))));prev=i
esp=rec('TES3',('HEDR',struct.pack('<fI32s256sI',1.3,0,b'test',b'test',len(body))),*(x for m in(b'Morrowind.esm',b'CyrodiilNPCs.omwaddon') for x in(('MAST',m+b'\0'),('DATA',bytes(8)))))+b''.join(body)
d='tests/marks/';os.makedirs(d+'scripts',exist_ok=True);w=lambda f,s:open(d+f,'w',encoding='utf8',newline='\n').write(s);open(d+'markstest.omwaddon','wb').write(esp)
TALK=[('cyp_carahil','mages'),('cyp_ped_01bcf3_11','mages'),('cyp_modrynoreyn','fighters'),('cyp_guard_bruma_sc_ms','legion'),('cyp_burd','legion'),('cyp_adamusphillida','legion'),('cyp_martin','temple'),('cyp_tumindil','temple'),
 ('cyp_hjar','moth'),('cyp_ocato','-'),('cyp_captain_ebonheart','-'),('pc_m1_guard_sc_ms','-'),('cyp_ped_01bd92_67','-'),('fargoth','-')]
w('marks.omwscripts','GLOBAL: scripts/m_g.lua\nPLAYER: scripts/m_p.lua\n')
w('scripts/list.lua','return{all={'+','.join("{'%s','%s'}"%(i.lower(),g) for g,l in who.items() for i,_ in l)+'},\ntalk={'+','.join("{'%s','%s'}"%x for x in TALK)+'}}\n')
w('scripts/m_g.lua',r'''-- written by tests/marks.py
local world=require('openmw.world');local util=require('openmw.util');local L=require('scripts.list');local k,t,out,good,bad=1,-6,nil,0,0;local j,who=0,nil
local function make(id,x) local p=world.players[1];local o=world.createObject(id,1);o:teleport(p.cell,p.position+util.vector3(x,120,0));return o end
return{eventHandlers={MkSaid=function(d) local e=L.talk[j];print('GT talk',e[1],'says',d,'expected',e[2],(d:lower():match('^mk_(%a+)') or '-')==e[2] and 'ok' or 'WRONG') end},engineHandlers={onUpdate=function(dt) t=t+dt;if t<0 or not world.players[1] then return end
 if out then for _,e in ipairs(out) do local s=world.mwscript.getLocalScript(e[1]);local v=s and s.variables['cyp_'..e[2]];if v==1 then good=good+1 else bad=bad+1;print('GT BAD',e[1].recordId,e[2],v) end;e[1]:remove() end;out=nil;t=-.1
  if k>#L.all then print('GT marks right',good,'wrong',bad,'of',#L.all) end return end
 if k<=#L.all then out={};for n=1,10 do local e=L.all[k];if e then out[n]={make(e[1],n*60-300),e[2]};k=k+1 end end;t=-.4 return end
 if who then who:remove();who=nil end;j=j+1;if L.talk[j] then who=make(L.talk[j][1],0);world.players[1]:sendEvent('MkTalk',who);t=-2.5 elseif j==#L.talk+1 then print('GT over') end end}}
''')
w('scripts/m_p.lua',r'''-- written by tests/marks.py
local core=require('openmw.core');local I=require('openmw.interfaces');local who,t,said=nil,0
return{engineHandlers={onFrame=function() if who then t=t+core.getRealFrameDuration();if t>.6 then I.UI.setMode('Dialogue',{target=who});who=nil;said=false;t=-.8 end elseif t<0 then t=t+core.getRealFrameDuration();if t>=0 then t=0;I.UI.setMode() end end end},
eventHandlers={MkTalk=function(o) who=o;t=0 end,DialogueResponse=function(d) if not said and tostring(d.recordId):find('^greeting') then said=true;core.sendGlobalEvent('MkSaid',tostring(d.infoId or d.recordId)..' / '..tostring(d.recordId)) end end}}
''')
