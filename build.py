"""Cyrodiil for OpenMW: builds the mod on this PC from your own copies of Oblivion, Morrowind, Tamriel Data and Project Cyrodiil.

  python build.py setup     look for the games and mods, write settings.ini
  python build.py check     check the files and their versions, change nothing
  python build.py           check, then build everything

Options:  --allow-untested   go on with game or mod versions this release was not tested with
The game and mod folders are only read. What this makes contains Oblivion data: it is for you, please do not share it."""
import sys,os,re,json,hashlib,subprocess,time,shutil,configparser
ROOT=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');SETTINGS=os.environ.get('CYRODIIL_SETTINGS') or ROOT+'/settings.ini'
REF=ROOT+'/data/versions.json'
if sys.version_info<(3,10):raise SystemExit('Python 3.10 or newer is needed; this is '+sys.version.split()[0])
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
def candidates():
    libs=[]
    for s in registry(('SOFTWARE\\Valve\\Steam','InstallPath'),('SOFTWARE\\Valve\\Steam','SteamPath')):
        libs.append(s);v=s+'/steamapps/libraryfolders.vdf'
        if os.path.exists(v):libs+=[p.replace('\\\\','/') for p in re.findall(r'"path"\s+"([^"]+)"',open(v,encoding='utf8',errors='replace').read())]
    common=[c+'/steamapps/common/' for c in dict.fromkeys(libs)];gog=registry(('SOFTWARE\\GOG.com\\Games','*'));bs='SOFTWARE\\Bethesda Softworks\\'
    ob=registry((bs+'Oblivion','installed path'))+[c+'Oblivion' for c in common]+gog;mw=registry((bs+'Morrowind','installed path'))+[c+'Morrowind' for c in common]+gog
    om=registry(('SOFTWARE\\OpenMW.org','*'));pf=[os.environ.get(k,'') for k in('ProgramFiles','ProgramFiles(x86)')]
    for d in pf:
        if os.path.isdir(d):om+=[d+'/'+f for f in os.listdir(d) if f.lower().startswith('openmw')]
    mods=[];cfg=os.path.expanduser('~/Documents/My Games/OpenMW/openmw.cfg') # OpenMW's own mod list
    if os.path.exists(cfg):mods=[m.strip().strip('"').replace('\\','/') for m in re.findall(r'(?m)^data=(.*)$',open(cfg,encoding='utf8',errors='replace').read())]
    return {'oblivion_data':[p+'/Data' for p in ob],'morrowind_data':[p+'/Data Files' for p in mw]+mods,'openmw':om,'tamriel_data':mods,'project_cyrodiil':mods}
def setup():
    old=configparser.ConfigParser(interpolation=None);old.read(SETTINGS,encoding='utf-8-sig');out={};cand=candidates()
    for k in KEYS:
        now=old.get('paths',k,fallback='').strip()
        hit=[p for p in {p.lower():p for p in reversed(cand[k])}.values() if has(p,MARK[k])][::-1]
        out[k]=now if now and has(now,MARK[k]) else hit[0] if hit else ''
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
     **{f:n(C.MORROWIND,f) for f in('Morrowind.esm','Tribunal.esm','Bloodmoon.esm')},'Tamriel_Data.esm':n(C.TAMRIEL,'Tamriel_Data.esm'),'Cyr_Main.esm':n(C.CYRMAIN,'Cyr_Main.esm')}
def omw(C):
    try:return open(C.OPENMW+'/resources/version').readline().strip()
    except OSError:return 'unknown'
def check(C,loose):
    ref=json.load(open(REF,encoding='utf8'));bad=[];got={}
    n=omw(C);ok=n==ref['openmw'];print('%-38s %s'%('OpenMW '+n,'ok' if ok else 'UNTESTED, needs '+ref['openmw']))
    if not ok:bad.append('OpenMW')
    for k,f in inputs(C).items():
        if k.endswith('Compressed.bsa'):continue # only shown by the game, never read by the build
        got[k]=sha(f);ok=got[k]==ref['inputs'][k]['sha1'];print('%-38s %s'%(k,'ok ('+ref['inputs'][k]['version']+')' if ok else 'UNTESTED VERSION, tested with '+ref['inputs'][k]['version']))
        if not ok:bad.append(k)
    m=ref['needs_loose_mesh']
    if not C.mesh(m):raise C.Problem('Tamriel Data\'s meshes were not found as loose files (%s/meshes/%s).\nThis release cannot read them out of a BSA archive yet.'%(C.TAMRIEL,m))
    d=C.OUTPUT
    while not os.path.isdir(d):d=os.path.dirname(d)
    if shutil.disk_usage(d).free<2e9:raise C.Problem('Less than 2 GB free on the drive of '+C.OUTPUT)
    if bad and not loose:raise C.Problem('\nStopped: this release was not tested with your version of: %s.\nThe result could have misplaced trees or missing people. To try anyway, add --allow-untested.'%', '.join(bad))
    return ref,got,not bad

# --- build
def step(C,title,log,*cmd):
    t=time.time();print(title+' ...',end=' ',flush=True)
    p=subprocess.run([sys.executable,*cmd],cwd=ROOT+'/tools',stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env={**os.environ,'CYRODIIL_SETTINGS':os.path.abspath(SETTINGS),'PYTHONIOENCODING':'utf8'})
    s=p.stdout.decode('utf8','replace');log.write('##### %s\n%s\n'%(title,s));log.flush()
    if p.returncode:raise C.Problem('FAILED\n\n%s\nThe full log is in %s/build.log'%('\n'.join(s.strip().splitlines()[-12:]),C.WORK))
    print('%.0f s'%(time.time()-t))
GEN='# Written by build.py. Changes made here are lost at the next build.\n'
def profile(C):
    "A separate OpenMW profile, so the user's own OpenMW settings, mods and saves are never touched."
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
    t+=''.join(q('data',x) for x in(C.MORROWIND,C.OBLIVION,C.TAMRIEL,*C.EXTRA,C.CYRMAIN,C.BUILD,C.OUTPUT+'/launcher'))
    t+=''.join('fallback-archive=%s\n'%a for a in('Morrowind.bsa','Tribunal.bsa','Bloodmoon.bsa',name('Oblivion - Meshes.bsa'),name('Oblivion - Textures - Compressed.bsa')))
    t+=''.join('content=%s\n'%a for a in(*map(name,('Morrowind.esm','Tribunal.esm','Bloodmoon.esm','Tamriel_Data.esm','Cyr_Main.esm')),'CyrodiilWorld.esm','CyrodiilNPCs.omwaddon','CyrodiilPilot.omwscripts','arrive.omwscripts'))
    t+='\n'.join([l for l in fb if l.split(',')[0] not in keys]+im)+'\n'
    open(fn,'w',encoding='utf8',newline='\n').write(t)
    if not os.path.exists(d+'/settings.cfg'):shutil.copy(ROOT+'/src/settings.cfg',d+'/settings.cfg')
    open(C.OUTPUT+'/Play Leyawiin.bat','w',encoding='utf8',newline='\r\n').write('@echo off\nchcp 65001 >nul\nstart "" "%s\\openmw.exe" --config "%s" --skip-menu\n'%(C.OPENMW.replace('/','\\'),d))
def running():
    r=subprocess.run(['tasklist','/FI','IMAGENAME eq openmw.exe'],capture_output=True,text=True,errors='replace');return 'openmw.exe' in r.stdout.lower()
def build(C,loose):
    t0=time.time();ref,got,tested=check(C,loose)
    if running():raise C.Problem('OpenMW is running. Close it first: it reads the world file while you play.')
    C.ready();man=C.WORK+'/build.json'
    if os.path.exists(man):os.remove(man) # only a finished build has one
    with open(C.WORK+'/build.log','w',encoding='utf8') as log:
        step(C,'1/3 Reading the shapes of the buildings',log,'collide.py')
        step(C,'2/3 Building the world (one to five minutes)',log,'build_trees.py')
        step(C,'3/3 Placing people and creatures',log,'build_npcs.py')
    for a in('build','launcher'):shutil.copytree(ROOT+'/src/'+a,C.OUTPUT+'/'+a,dirs_exist_ok=True)
    profile(C)
    out={f:sha(C.BUILD+'/'+f) for f in ref['outputs']}
    json.dump({'inputs':got,'outputs':out,'python':sys.version.split()[0]},open(man,'w'),indent=1)
    diff=[f for f in out if out[f]!=ref['outputs'][f]]
    print('\nDone in %.0f s: %s/Play Leyawiin.bat starts the game.'%(time.time()-t0,C.OUTPUT))
    if tested:print('The result is identical to the tested release.' if not diff else 'WARNING: your files are the tested versions, but the result differs in: %s. Please report this.'%', '.join(diff))
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if not x.startswith('--')];o=set(sys.argv[1:])-set(a)
    if o-{'--allow-untested'} or len(a)>1 or a and a[0] not in('setup','check','build'):print(__doc__);raise SystemExit(2)
    if a==['setup']:setup()
    else:
        sys.path.insert(0,ROOT+'/tools');sys.dont_write_bytecode=True;import config as C
        if a==['check']:check(C,'--allow-untested' in o);print('Everything needed is there.')
        else:build(C,'--allow-untested' in o)
