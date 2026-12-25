"""Puts the finished mod into a COPY of an existing OpenMW setup, together with one of the in-game tests.
python tests/modlist.py FOLDER_WITH_OPENMW.CFG NEW_FOLDER TEST [nomod]   e.g. ... tests/_run/list hop
The original setup is only read. Saves, caches and logs of the copy go to NEW_FOLDER."""
import sys,os,re,glob
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/');sys.path.insert(0,ROOT+'/tools')
import config as C
src,dst,test=sys.argv[1:4];dst=os.path.abspath(dst).replace('\\','/');os.makedirs(dst+'/user',exist_ok=True)
keep=[l for l in open(src+'/openmw.cfg',encoding='utf8').read().splitlines() if l.strip() and not re.match(r'\s*(#|user-data|config|resources|replace|data-local)',l)]
base=[l for l in open(C.OPENMW+'/openmw.cfg',encoding='utf8').read().splitlines() if l.startswith('fallback=')]
o=['replace=config','replace=data','replace=content','replace=fallback-archive','resources=%s/resources'%C.OPENMW,'data=%s/resources/vfs-mw'%C.OPENMW,'user-data="%s/user"'%dst]+base+keep
own=[i for i,l in enumerate(o) if l.startswith('data=') and os.path.exists(C.clean(l[5:])+'/CyrodiilWorld.esm')] # a list that has the mod already gets the new build in its place
if own and sys.argv[4:]!=['nomod']:
    assert len(own)==1;o[own[0]]='data="%s"'%C.BUILD;print('instead of the mod in',keep[own[0]-len(o)+len(keep)])
elif sys.argv[4:]!=['nomod']:
    # Oblivion-format files must be among the first 254 content files, so the world goes right behind Bloodmoon
    i=next(i for i,l in enumerate(o) if l.lower().strip()=='content=bloodmoon.esm')+1;o.insert(i,'content=CyrodiilWorld.esm')
    o+=['data="%s"'%C.BUILD]+['content='+f for f in('CyrodiilNPCs.omwaddon','Cyrodiil.omwscripts','CyrodiilWeather.omwscripts')]
s=os.path.basename(glob.glob(ROOT+'/tests/%s/*.omwscripts'%test)[0]);o+=['data="%s/tests/%s"'%(ROOT,test),'content='+s,'data="%s/tests/god"'%ROOT,'content=god.omwscripts']
open(dst+'/openmw.cfg','w',encoding='utf8',newline='\n').write('\n'.join(o)+'\n')
t=open(src+'/settings.cfg',encoding='utf8').read()
t=re.sub(r'(?m)^(window mode|resolution x|resolution y|load unsupported nif files) *=.*\n','',t)
for sec,v in(('Models','load unsupported nif files = true'),('Video','window mode = 2\nresolution x = 1280\nresolution y = 720')):
    t=t.replace('[%s]\n'%sec,'[%s]\n%s\n'%(sec,v)) if '[%s]\n'%sec in t else t+'\n[%s]\n%s\n'%(sec,v)
open(dst+'/settings.cfg','w',encoding='utf8',newline='\n').write(t);print('content files',sum(l.startswith('content=') for l in o))
