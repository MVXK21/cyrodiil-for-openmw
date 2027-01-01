"""Cyrodiil: Starry Heart of Nirn. Converts your own copy of Oblivion into a mod folder called "Cyrodiil", for OpenMW with Tamriel Data and Project Cyrodiil.

  python build.py setup     look for the games and mods, write settings.ini. If your mods are listed in another openmw.cfg than the one in
                            Documents\\My Games\\OpenMW, add its path:  python build.py setup "D:\\My mods\\openmw.cfg"
  python build.py check     check the files and their versions, change nothing
  python build.py           check, then make the mod folder
  python build.py profile   also make a separate OpenMW profile with nothing but this mod and what it needs, to try it out

  python build.py accept    for developers: make the last build the official result of the release named in data/versions.json
  python build.py package   for developers: pack the committed converter into the one zip that is offered everywhere

Options:  --allow-untested   go on with game or mod versions this release was not tested with; the mod is marked as
                           unofficial unless it comes out the same as the release
The game and mod folders are only read, and your OpenMW settings are not touched.
The finished mod contains Oblivion data: it is for you, please do not share it."""
import sys,os,re,json,hashlib,subprocess,time,shutil,configparser
ROOT=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');SETTINGS=os.environ.get('CYRODIIL_SETTINGS') or ROOT+'/settings.ini'
REF=ROOT+'/data/versions.json';MESHES=ROOT+'/data/meshes.json'
if sys.version_info<(3,10):raise SystemExit('Python 3.10 or newer is needed; this is '+sys.version.split()[0])
if sys.maxsize<2**32:raise SystemExit('This is the 32-bit version of Python. The converter needs more memory than that can use: please install the 64-bit version from python.org.')
KEYS=('oblivion_data','morrowind_data','openmw','tamriel_data','project_cyrodiil')
MARK={'oblivion_data':'Oblivion.esm','morrowind_data':'Morrowind.esm','openmw':'openmw.exe','tamriel_data':'Tamriel_Data.esm','project_cyrodiil':'Cyr_Main.esm'}
def has(d,name):return os.path.isdir(d) and any(f.lower()==name.lower() for f in os.listdir(d))

# --- setup
def registry(*names):
    "Install folders of programs named in the Windows registry. Entries can be stale, so callers must check them."
    import winreg as w;o=[]
    for hive in(w.HKEY_LOCAL_MACHINE,w.HKEY_CURRENT_USER):
        for path,value in names:
            for view in(w.KEY_WOW64_32KEY,w.KEY_WOW64_64KEY):
                try:
                    with w.OpenKey(hive,path,0,w.KEY_READ|view) as k:
                        if value!='*':o.append(w.QueryValueEx(k,value)[0]);continue
                        for i in range(w.QueryInfoKey(k)[0]):
                            with w.OpenKey(k,w.EnumKey(k,i)) as s:
                                for v in('path',''):
                                    try:o.append(w.QueryValueEx(s,v)[0])
                                    except OSError:pass
                except OSError:pass
    return [p.replace('\\','/').rstrip('/') for p in o if isinstance(p,str) and p]
def documents():
    "The Documents folder as Windows knows it: it may have been moved, often into OneDrive."
    import ctypes;b=ctypes.create_unicode_buffer(1024)
    return b.value.replace('\\','/') if ctypes.windll.shell32.SHGetFolderPathW(None,5,None,0,b)==0 and b.value else os.path.expanduser('~/Documents').replace('\\','/')
def modlist(cfg):
    "The data folders named in an openmw.cfg. There, & in a quoted path means: take the next character as it is."
    o=[]
    for l in re.findall(r'(?m)^\s*data\s*=\s*(.*?)\s*$',open(cfg,encoding='utf-8-sig',errors='replace').read()):
        q=re.match(r'"((?:&.|[^"&])*)"',l);p=re.sub('&(.)',r'\1',q[1]) if q else l
        o.append(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(cfg)),p)).replace('\\','/'))
    return o
def candidates(cfg):
    libs=[]
    for s in registry(('SOFTWARE\\Valve\\Steam','InstallPath'),('SOFTWARE\\Valve\\Steam','SteamPath')):
        libs.append(s);v=s+'/steamapps/libraryfolders.vdf'
        if os.path.exists(v):libs+=[p.replace('\\\\','/') for p in re.findall(r'"path"\s+"([^"]+)"',open(v,encoding='utf8',errors='replace').read())]
    common=[c+'/steamapps/common/' for c in dict.fromkeys(libs)];gog=registry(('SOFTWARE\\GOG.com\\Games','*'));bs='SOFTWARE\\Bethesda Softworks\\'
    ob=registry((bs+'Oblivion','installed path'))+[c+'Oblivion' for c in common]+gog;mw=registry((bs+'Morrowind','installed path'))+[c+'Morrowind' for c in common]+gog
    om=registry(('SOFTWARE\\OpenMW.org','*'));pf=[os.environ.get(k,'') for k in('ProgramFiles','ProgramFiles(x86)')]
    for d in pf:
        if os.path.isdir(d):om+=[d+'/'+f for f in os.listdir(d) if f.lower().startswith('openmw')]
    lists=[cfg] if cfg else list(dict.fromkeys([documents()+'/My Games/OpenMW/openmw.cfg',os.path.expanduser('~/Documents/My Games/OpenMW/openmw.cfg').replace('\\','/')]+[d+'/openmw.cfg' for d in om])) # OpenMW's own mod list
    mods=[m for f in lists if os.path.isfile(f) for m in modlist(f)]
    return {'oblivion_data':[p+'/Data' for p in ob],'morrowind_data':[p+'/Data Files' for p in mw]+mods,'openmw':om,'tamriel_data':mods,'project_cyrodiil':mods}
def setup(cfg=None):
    if cfg and os.path.isdir(cfg):cfg+='/openmw.cfg'
    if cfg and not os.path.isfile(cfg):raise SystemExit('There is no file '+cfg)
    old=configparser.ConfigParser(interpolation=None);old.read(SETTINGS,encoding='utf-8-sig');out={};cand=candidates(cfg)
    for k in KEYS:
        now=old.get('paths',k,fallback='').strip()
        hit=[p for p in {p.lower():p for p in reversed(cand[k])}.values() if has(p,MARK[k])][::-1]
        out[k]=now if now and has(now,MARK[k]) and not(cfg and hit and k in('tamriel_data','project_cyrodiil')) else hit[0] if hit else ''
        print('%-17s %s'%(k,out[k] or '*** not found: please fill it in (the folder that holds %s)'%MARK[k])+(' (kept)' if out[k] and out[k]==now else ''))
        if len(hit)>1 and out[k]!=now:print(' '*18+'also found: '+'; '.join(hit[1:4]))
    if os.path.exists(SETTINGS) and all(out[k]==old.get('paths',k,fallback='').strip() for k in KEYS):print('settings.ini is fine as it is.');return
    if os.path.exists(SETTINGS):shutil.copy(SETTINGS,SETTINGS+'.old')
    t=open(ROOT+'/settings.example.ini',encoding='utf8').read()
    for k in KEYS:t=re.sub(r'(?m)^%s *=.*$'%k,lambda m:'%s = %s'%(k,out[k]),t)
    for k in('extra_data','output'):
        v=old.get('paths',k,fallback='').strip()
        if v:t=re.sub(r'(?m)^%s *=.*$'%k,lambda m:'%s = %s'%(k,v if k=='output' else ''.join('\n    '+x.strip() for x in v.splitlines())),t)
    if old.has_section('developer'):t+='\n[developer]\n'+''.join('%s = %s\n'%i for i in old.items('developer'))
    open(SETTINGS,'w',encoding='utf8').write(t);print('Wrote',SETTINGS)

# --- checks
def sha(fn):
    h=hashlib.sha1()
    with open(fn,'rb') as f:
        while b:=f.read(1<<22):h.update(b)
    return h.hexdigest()
def inputs(C):
    n=C.need;return {'Oblivion.esm':n(C.OBLIVION,'Oblivion.esm'),'Oblivion - Meshes.bsa':n(C.OBLIVION,'Oblivion - Meshes.bsa'),'Oblivion - Textures - Compressed.bsa':n(C.OBLIVION,'Oblivion - Textures - Compressed.bsa'),
     'Oblivion - Sounds.bsa':n(C.OBLIVION,'Oblivion - Sounds.bsa'),**{f:n(C.MORROWIND,f) for f in('Morrowind.esm','Tribunal.esm','Bloodmoon.esm','Morrowind.bsa','Bloodmoon.bsa')},'Tamriel_Data.esm':n(C.TAMRIEL,'Tamriel_Data.esm'),'Cyr_Main.esm':n(C.CYRMAIN,'Cyr_Main.esm')}
def omw(C):
    try:return open(C.OPENMW+'/resources/version').readline().strip()
    except OSError:return 'unknown'
def check(C,loose):
    ref=json.load(open(REF,encoding='utf8'));bad=[];got={}
    n=omw(C);print('%-38s %s'%('OpenMW '+n,'ok' if n==ref['openmw'] else 'NOTE: the mod was only tested with OpenMW %s. This does not change the mod that is made.'%ref['openmw']))
    for k,f in inputs(C).items():
        got[k]=sha(f);ok=got[k]==ref['inputs'][k]['sha1'];print('%-38s %s'%(k,'ok ('+ref['inputs'][k]['version']+')' if ok else 'UNTESTED VERSION, tested with '+ref['inputs'][k]['version']))
        if not ok:bad.append(k)
    m=ref['needs_loose_mesh']
    if not C.mesh(m):raise C.Problem('Tamriel Data\'s meshes were not found as loose files (%s/meshes/%s).\nThis release cannot read them out of a BSA archive yet.'%(C.TAMRIEL,m))
    want=json.load(open(MESHES,encoding='utf8'));odd=[k for k,h in want.items() if (lambda b:hashlib.sha1(b).hexdigest() if b is not None else None)(C.mesh(k))!=h]
    print('%-38s %s'%('Tamriel Data models','ok (%d)'%len(want) if not odd else '%d of %d CHANGED: %s'%(len(odd),len(want),', '.join(odd[:5])+(' ...' if len(odd)>5 else ''))))
    if odd:bad.append('Tamriel Data\'s models (another mod may have been copied over that folder: point settings.ini to a clean copy)')
    d=C.OUTPUT
    while not os.path.isdir(d):d=os.path.dirname(d)
    if shutil.disk_usage(d).free<4e9:raise C.Problem('Less than 4 GB free on the drive of '+C.OUTPUT)
    if bad and not loose:raise C.Problem('\nStopped: this release was not tested with your version of: %s.\nThe result could have misplaced trees or missing people. To try anyway, add --allow-untested.'%', '.join(bad))
    return ref,got,not bad

# --- build
def step(C,title,log,*cmd):
    t=time.time();print(title+' ...',end=' ',flush=True)
    p=subprocess.run([sys.executable,*cmd],cwd=ROOT+'/tools',stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env={**os.environ,'CYRODIIL_SETTINGS':os.path.abspath(SETTINGS),'PYTHONIOENCODING':'utf8'})
    s=p.stdout.decode('utf8','replace');log.write('##### %s\n%s\n'%(title,s));log.flush()
    if p.returncode:raise C.Problem('FAILED\n\n%s\nThe full log is in %s/build.log'%('\n'.join(s.strip().splitlines()[-12:]),C.WORK))
    print('%.0f s'%(time.time()-t))
PLUGINS=('CyrodiilWorld.esm','CyrodiilNPCs.omwaddon','scripts/cyrodiil/spawns.lua','scripts/cyrodiil/regions.lua','scripts/cyrodiil/objects_data.lua','scripts/cyrodiil/map_places.lua','scripts/NGLA/lands/cyrodiil/data.lua','scripts/NGLA/lands/cyrodiil/interiors.lua','scripts/cyrodiil/places.lua','scripts/cyrodiil/levels.lua','scripts/cyrodiil/foes.lua','scripts/cyrodiil/stock.lua','scripts/cyrodiil/cities.lua','scripts/cyrodiil/roads_data.lua','scripts/cyrodiil/travelers_data.lua','scripts/cyrodiil/council_data.lua')
GEN='# Written by build.py profile. Changes made here are lost the next time it runs.\n'
def profile(C):
    "For trying the mod out: a separate OpenMW profile with stock settings. New games start in Leyawiin. None of this is part of the mod."
    d=C.OUTPUT+'/play';fn=d+'/openmw.cfg';os.makedirs(d+'/user',exist_ok=True)
    if os.path.exists(fn) and not open(fn,encoding='utf8',errors='replace').read(200).startswith(GEN):print('Kept your own play/openmw.cfg');return
    ini=C.need(os.path.dirname(C.MORROWIND),'Morrowind.ini');tmp=C.WORK+'/imported.cfg';open(tmp,'w').close()
    r=subprocess.run([C.need(C.OPENMW,'openmw-iniimporter.exe'),'--ini',ini,'--cfg',tmp,'--output',tmp,'--encoding','win1252'],capture_output=True)
    fb=[l.rstrip() for l in open(C.need(C.OPENMW,'openmw.cfg'),encoding='utf8') if l.startswith('fallback=')]
    im=[l.rstrip('\r\n') for l in open(tmp,encoding='utf8',errors='replace') if l.startswith('fallback=')]
    if r.returncode or len(im)<300:raise C.Problem('Could not read the game settings in '+ini)
    keys={l.split(',')[0] for l in im};q=lambda k,v:'%s="%s"\n'%(k,v)
    I=inputs(C);name=lambda k:os.path.basename(I[k])
    t=GEN+'replace=config\nreplace=data\nreplace=content\nreplace=fallback-archive\nresources=%s/resources\ndata=%s/resources/vfs-mw\nencoding=win1252\nstart=Seyda Neen\n'%(C.OPENMW,C.OPENMW)+q('user-data',d+'/user')
    t+=''.join(q('data',x) for x in(C.MORROWIND,C.TAMRIEL,*C.EXTRA,C.CYRMAIN,C.BUILD,ROOT+'/src/testprofile/data'))
    t+=''.join('fallback-archive=%s\n'%a for a in('Morrowind.bsa','Tribunal.bsa','Bloodmoon.bsa'))
    t+=''.join('content=%s\n'%a for a in(*map(name,('Morrowind.esm','Tribunal.esm','Bloodmoon.esm')),'CyrodiilWorld.esm',*map(name,('Tamriel_Data.esm','Cyr_Main.esm')),'CyrodiilNPCs.omwaddon','Cyrodiil.omwscripts','CyrodiilWeather.omwscripts','arrive.omwscripts'))
    t+='\n'.join([l for l in fb if l.split(',')[0] not in keys]+im)+'\n'
    open(fn,'w',encoding='utf8',newline='\n').write(t)
    if not os.path.exists(d+'/settings.cfg'):shutil.copy(ROOT+'/src/testprofile/settings.cfg',d+'/settings.cfg')
    open(C.OUTPUT+'/Play Leyawiin.bat','w',encoding='utf8',newline='\r\n').write('@echo off\nchcp 65001 >nul\nstart "" "%s\\openmw.exe" --config "%s" --skip-menu\n'%(C.OPENMW.replace('/','\\'),d));print('Test profile ready: %s/Play Leyawiin.bat'%C.OUTPUT)
def running():
    r=subprocess.run(['tasklist','/FI','IMAGENAME eq openmw.exe'],capture_output=True,text=True,errors='replace');return 'openmw.exe' in r.stdout.lower()
def readme(C,official):
    ref=json.load(open(REF,encoding='utf8'));v=lambda k:ref['inputs'][k]['version'];t=open(ROOT+'/src/mod/README.txt',encoding='utf8').read()
    state='This is the official result of release %s: the same files as everybody else has.'%ref['release'] if official else \
     '*** UNOFFICIAL ***  This folder is not the same as release %s makes from the tested files. Plants, people and record numbers can\ndiffer, so mods made for the release may not fit. Please say so when you report a problem.'%ref['release']
    for a,b in(('@STATE@',state),('@VERSION@',ref['release']),('@OPENMW@',ref['openmw']),('@TD@',v('Tamriel_Data.esm')),('@PC@',v('Cyr_Main.esm'))):t=t.replace(a,b)
    open(C.BUILD+'/README.txt','w',encoding='utf8',newline='\r\n').write(t)
def mark(C,official):
    import release
    for f in release.FILES:release.mark(C.BUILD+'/'+f,official)
    readme(C,official)
def handwritten(C):
    "The mod's own scripts as they are in the finished folder: (fingerprint, files that belong to nothing). README.txt differs on purpose."
    src=ROOT+'/src/mod';mine=sorted(os.path.relpath(os.path.join(d,f),src).replace('\\','/') for d,_,fs in os.walk(src) for f in fs if f!='README.txt')
    known={x.lower() for x in(*mine,*PLUGINS,'README.txt')}
    odd=[f for d,_,fs in os.walk(C.BUILD) for f in(os.path.relpath(os.path.join(d,x),C.BUILD).replace('\\','/') for x in fs) if f.lower() not in known and f.split('/')[0].lower() not in('meshes','textures','sound','icons')]
    return hashlib.sha1('\n'.join(f+' '+sha(C.BUILD+'/'+f) for f in mine).encode()).hexdigest(),odd
def package():
    "The converter as users get it: the committed files, without what .gitattributes marks as export-ignore. The same commit always gives the same zip."
    git=lambda *a:subprocess.run(['git',*a],cwd=ROOT,capture_output=True,text=True,check=True).stdout.strip()
    if git('status','--porcelain'):raise SystemExit('There are changes that are not committed. Commit them first.')
    v=json.load(open(REF,encoding='utf8'))['release'];n='cyrodiil-converter-'+v;fn=ROOT+'/'+n+'.zip'
    git('archive','--format=zip','--prefix='+n+'/','-o',fn,'HEAD')
    import zipfile
    names=[i.filename for i in zipfile.ZipFile(fn).infolist() if not i.is_dir()]
    bad=[x for x in names if not re.search(r'(?i)\.(py|json|txt|md|ini|cfg|lua|omwscripts|yaml)$|/LICENSE$|/\.git\w+$|/examples/quest/\w+\.omwaddon$|/src/mod/textures/cyrodiil/ngla/\w+/\w+\.png$',x)]
    if bad:os.remove(fn);raise SystemExit('These files do not belong in the download: '+', '.join(bad))
    print('%s\n%d files, %.1f MB, sha1 %s\nOffer this same file on every site.'%(fn,len(names),os.path.getsize(fn)/1e6,sha(fn)))
def build(C,loose):
    t0=time.time();ref,got,tested=check(C,loose)
    if running():raise C.Problem('OpenMW is running. Close it first: it reads the mod while you play.')
    C.ready();man=C.WORK+'/build.json'
    for f in(man,C.BUILD+'/README.txt'):
        if os.path.exists(f):os.remove(f) # only a finished build has them
    with open(C.WORK+'/build.log','w',encoding='utf8') as log:
        step(C,'1/7 Reading the shapes of the buildings',log,'collide.py')
        step(C,'2/7 Building the world (one to five minutes)',log,'build_trees.py')
        step(C,'3/7 Making objects usable',log,'build_items.py')
        step(C,'4/7 Placing people and creatures',log,'build_npcs.py')
        step(C,'5/7 Opening the cities',log,'open_cities.py')
        step(C,'6/7 Copying models, textures and sounds',log,'build_assets.py')
        step(C,'7/7 Painting the map',log,'build_map.py')
    import release
    shutil.copytree(ROOT+'/src/mod',C.BUILD,dirs_exist_ok=True)
    out={f:(release.sha if f in release.FILES else sha)(C.BUILD+'/'+f) for f in PLUGINS};out['models, textures and sounds']=json.load(open(C.WORK+'/assets.json'));out['pictures of the map']=json.load(open(C.WORK+'/map.json'))
    out['handwritten scripts'],odd=handwritten(C)
    diff=[f for f in out if out[f]!=ref['outputs'].get(f)]+['files that are not part of the mod: '+', '.join(odd[:5])]*bool(odd);mark(C,not diff) # what counts is the result, not what it was made from
    json.dump({'release':ref['release'],'tested':tested,'inputs':got,'outputs':out,'python':sys.version.split()[0]},open(man,'w'),indent=1)
    print('\nDone in %.0f s. The mod is in %s\nREADME.txt in that folder tells how to install it.'%(time.time()-t0,C.BUILD))
    if not diff:print('The result is identical to release %s.'%ref['release'])
    elif tested:print('WARNING: your files are the tested versions, but the result differs in: %s. The mod is marked as unofficial. Please report this.'%', '.join(diff))
    else:print('Made from untested versions, and the result differs from release %s, so the mod is marked as unofficial.'%ref['release'])
def accept(C):
    "The last build becomes what everybody has to get: expected results, models read, and the numbers of new records."
    import numbering
    if not os.path.exists(C.WORK+'/build.json'):raise C.Problem('There is no finished build.')
    b=json.load(open(C.WORK+'/build.json'));ref=json.load(open(REF,encoding='utf8'))
    if b['inputs']!={k:v['sha1'] for k,v in ref['inputs'].items()}:raise C.Problem('The last build was made from other game or mod versions than data/versions.json names.')
    if b['release']!=ref['release']:raise C.Problem('The release number has changed since the last build. Build again first.')
    numbering.accept();shutil.copy(C.WORK+'/meshes.json',MESHES);ref['outputs']=b['outputs']
    with open(REF,'w',encoding='utf8',newline='\n') as f:json.dump(ref,f,indent=1);f.write('\n')
    mark(C,True);print('This is now release %s. Build once more: it must report an identical result.'%ref['release'])
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if not x.startswith('--')];o=set(sys.argv[1:])-set(a)
    if o-{'--allow-untested'} or len(a)>(2 if a[:1]==['setup'] else 1) or a and a[0] not in('setup','check','build','profile','accept','package'):print(__doc__);raise SystemExit(2)
    if a[:1]==['setup']:setup(*a[1:])
    elif a==['package']:package()
    else:
        sys.path.insert(0,ROOT+'/tools');sys.dont_write_bytecode=True;import config as C
        if a==['check']:check(C,'--allow-untested' in o);print('Everything needed is there.')
        elif a==['accept']:accept(C)
        elif a==['profile'] and os.path.exists(C.WORK+'/build.json'):profile(C)
        else:
            build(C,'--allow-untested' in o)
            if a==['profile']:profile(C)
