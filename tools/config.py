"""Where everything is. Reads settings.ini (next to build.py, or the file named by the CYRODIIL_SETTINGS environment variable).
No other file in tools/ may contain a path to somebody's disk."""
import configparser,os,hashlib
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')
SETTINGS=os.environ.get('CYRODIIL_SETTINGS') or ROOT+'/settings.ini'
class Problem(SystemExit):pass
def clean(p):return p.strip().strip('"').replace('\\','/').rstrip('/')
def read(fn=None):
    c=configparser.ConfigParser(interpolation=None)
    if not c.read(fn or SETTINGS,encoding='utf-8-sig'):raise Problem('No settings file at %s. Run: python build.py setup'%(fn or SETTINGS))
    return c
_c=read()
def _dir(k):
    v=clean(_c.get('paths',k,fallback=''))
    if not v:raise Problem('settings.ini: "%s" is empty'%k)
    if not os.path.isdir(v):raise Problem('settings.ini: %s does not exist: %s'%(k,v))
    return v
OBLIVION,MORROWIND,OPENMW,TAMRIEL,CYRMAIN=map(_dir,('oblivion_data','morrowind_data','openmw','tamriel_data','project_cyrodiil'))
EXTRA=[clean(p) for p in _c.get('paths','extra_data',fallback='').splitlines() if p.strip()]
OUTPUT=clean(_c.get('paths','output',fallback='')) or ROOT
BUILD=OUTPUT+'/Cyrodiil';WORK=OUTPUT+'/work';DATA=ROOT+'/data'
SKYMAIN=clean(_c.get('developer','sky_main',fallback='')) # only for treebase.py
def inside(folder,name):
    "The real spelling of a file in a folder, or None."
    return next((folder+'/'+f for f in os.listdir(folder) if f.lower()==name.lower()),None)
def need(folder,name):
    f=inside(folder,name)
    if not f:raise Problem('%s is missing from %s'%(name,folder))
    return f
READ={} # which meshes were read, and the SHA-1 of each (None = not there): the result depends on them
def mesh(path):
    "Contents of a loose Tamriel Data mesh, or None. Morrowind's own are not read: only some people have them unpacked."
    f=TAMRIEL+'/meshes/'+path;b=None
    if os.path.exists(f):
        with open(f,'rb') as q:b=q.read()
    READ[path.lower()]=hashlib.sha1(b).hexdigest() if b is not None else None
    return b
def ready():
    for d in(BUILD+'/scripts/cyrodiil',WORK):os.makedirs(d,exist_ok=True)
