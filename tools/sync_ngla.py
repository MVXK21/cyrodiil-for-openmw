"""For developers: copies the map, compass and tracking of "NGLA Map and Tracking Overhaul" (by the same author) into src/mod, under names of their own, so that both can be installed
side by side.   python tools/sync_ngla.py FOLDER_OF_NGLA
NGLA is the master copy: change things there and run this again, never edit the copies. Ours alone are src/mod/scripts/cyrodiil/ngla/edition.lua and host.lua: default settings, and how the map gets on
the screen. The data of the map keeps NGLA's own names (scripts/NGLA/lands/cyrodiil, textures/NGLA/map_cyrodiil), so that the full NGLA finds it too: tools/build_map.py."""
import sys,os,re,shutil,subprocess
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/');OUT=ROOT+'/src/mod'
SCRIPTS=('actor','compass','global','input_guard','lands','map','menu')
KEEP=('scripts.NGLA.lands.','scripts/NGLA/lands/','scripts.NGLA.generated') # the data of a land, and Morrowind's, which our edition never asks for
NAMES=(('scripts.NGLA.','scripts.cyrodiil.ngla.'),('scripts/NGLA/','scripts/cyrodiil/ngla/'),('textures/NGLA/','textures/cyrodiil/ngla/'),('SettingsNGLA','SettingsCypMap'),('NGLA_','CypMap_'),
 ('NGLA/keyBinding','CypMap/keyBinding'),('I.NGLA','I.CyrodiilMap'),("interfaceName = 'NGLA'","interfaceName = 'CyrodiilMap'"),("'NGLA'","'CypMap'"))
TEXT={'pageName':'Cyrodiil Map','pageDescription':'The map of Cyrodiil, with search, tracking and compass: NGLA Map and Tracking Overhaul, built in. It only works in Cyrodiil. If you have the full NGLA and it knows Cyrodiil, it shows this map itself: then only the settings on its own page count, and nothing here has any effect.',
 'travelEnabledDesc':'Off by default. Cyrodiil is meant to be crossed by road, ship and guild teleport, but the choice is yours. On: clicking a location shows Fast Travel and Mark. Off: a click simply marks it.',
 'travelVisitedOnlyDesc':'Limit fast travel to places you have visited.','invMapEnabledDesc':'Off: the inventory screen has no map in Cyrodiil, which leaves more room for the other windows. The full map still works.'}
def main(src):
    src=src.replace('\\','/');git=lambda *a:subprocess.run(['git',*a],cwd=src,capture_output=True,text=True,check=True).stdout.strip()
    at=git('rev-parse','--short','HEAD')+(' with changes that were not committed yet' if git('status','--porcelain','--','mod') else '')
    d=OUT+'/scripts/cyrodiil/ngla';os.makedirs(d,exist_ok=True)
    for n in SCRIPTS:
        t=open('%s/mod/scripts/NGLA/%s.lua'%(src,n),encoding='utf8').read()
        for k,x in enumerate(KEEP):t=t.replace(x,'\1%d\1'%k)
        for a,b in NAMES:t=t.replace(a,b)
        left=[l for l in t.splitlines() if 'NGLA' in l.split('--')[0]]
        if left:raise SystemExit(n+'.lua still has names of NGLA: '+left[0].strip())
        for k,x in enumerate(KEEP):t=t.replace('\1%d\1'%k,x)
        open('%s/%s.lua'%(d,n),'w',encoding='utf8',newline='\n').write('-- COPY made by tools/sync_ngla.py from NGLA Map and Tracking Overhaul, commit %s. Do not edit here.\n'%at+t)
    t=open(src+'/mod/l10n/NGLA/en.yaml',encoding='utf8').read()
    for k,v in TEXT.items():
        t,n=re.subn(r'(?m)^%s: ".*"$'%k,lambda m:'%s: "%s"'%(k,v),t)
        if n!=1:raise SystemExit('en.yaml has no '+k)
    os.makedirs(OUT+'/l10n/CypMap',exist_ok=True);open(OUT+'/l10n/CypMap/en.yaml','w',encoding='utf8',newline='\n').write(t)
    n=0
    for k in('compass','icons'):
        o=OUT+'/textures/cyrodiil/ngla/'+k;shutil.rmtree(o,ignore_errors=True);os.makedirs(o)
        for f in git('ls-files','--cached','--others','--exclude-standard','mod/textures/NGLA/'+k).splitlines():shutil.copyfile(src+'/'+f,o+'/'+os.path.basename(f));n+=1
    print('NGLA',at,'-',len(SCRIPTS),'scripts',n,'pictures')
if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit(__doc__)
    main(sys.argv[1])
