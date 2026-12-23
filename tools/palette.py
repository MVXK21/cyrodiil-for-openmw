"""Which Tamriel Data plants grow in which region. Shared by build_trees.py and treebase.py."""
import re
import tes3
model={}
for f in tes3.FILES[2:4]:
    for t,s in tes3.load(f,('STAT','CONT','ACTI')):
        g=dict(reversed(s))
        if 'MODL' in g:model[tes3.z(g['NAME']).lower()]=tes3.z(g['MODL'])
def ids(*pats):
    o=[k for p in pats for k in sorted(model) if re.fullmatch(p.lower(),k)]
    if not o:raise SystemExit(f'no models for {pats}')
    return o
C='t_cyr_flora'
palm=ids(C+r'gc_treepalm_\d+');fern=ids(C+r'kp_fern_\d+',C+r'_fern_01',r't_glb_flora_fern_\d+');bush=ids(C+r'gc_bush_\d+',C+r'ww_bush_\d+')
kps=ids(C+r'kp_shrub_\d+',C+r'kp_bush_\d+');olive=ids(C+r'gc_treeolive_\d+');oak=ids(C+r'gc_treeoak_\d+');gc=ids(C+r'gc_tree_\d+')
bw=ids(C+r'bw_tree_0[12]');hl=ids(C+r'hl_tree_\d+');ww=ids(C+r'ww_tree_\d+');vm=ids(C+r'vm_tree_\d+');jm=ids(C+r'jm_tree_\d+')
ch=ids(C+r'ch_tree_\d+');chs=ids(C+r'ch_shrub_\d+',C+r'ch_treebush_\d+',C+r'ch_treeshrub_\d+');kp=ids(C+r'kp_tree_\d+');pop=ids(C+r'_treepoplar_\d+')
snow=ids(r'flora_tree_bm_snow_\d+')+ids(r't_sky_flora_treepine[1-6]snow_?\d*');pine=ids(r't_sky_flora_treepine[1-6]_?\d*');snows=ids(r't_sky_flora_bushpine\dsnow_?\d*')
# region -> ([(weight,trees)],[(weight,shrubs)])
P={'gold':([(5,palm),(3,olive),(3,gc),(1,oak)],[(3,bush),(1,fern)]),
 'niben':([(6,palm),(2,bw),(2,hl)],[(4,fern),(2,bush),(1,palm)]),
 'black':([(8,palm),(3,bw)],[(5,fern),(2,bush),(2,palm)]),
 'heart':([(4,hl),(3,oak),(2,pop),(1,palm)],[(3,bush),(2,fern)]),
 'weald':([(4,ww),(3,olive),(2,oak),(1,palm)],[(4,bush)]),
 'colov':([(5,ch),(2,kp)],[(4,chs),(1,kps)]),
 'valus':([(5,vm),(2,pine)],[(3,kps),(1,fern)]),
 'jerall':([(4,pine),(2,jm)],[(2,kps)]),
 'snow':([(1,snow)],[(1,snows)])}
RG={'The Gold Coast':'gold','Abecean Sea':'gold','The Nibenay Basin':'niben','The Nibenay Valley':'niben','Blackwood':'black','Topal Bay':'black','The Great Forest':'heart','The Heartlands':'heart','City Isle':'heart','Waterfront':'heart','The West Weald':'weald','The Colovian Highlands':'colov','The Valus Mountains':'valus','The Jerall Mountains':'jerall'}
# --- 'tropical everywhere but the north' (user, 22 December). The first choice is still drawn from P with rnd, so untouched regions keep their
# trees; retro() then replaces it using rnd4. hl_tree is a red maple, oak/poplar/ch_tree look temperate.
palmup=ids(C+r'gc_treepalm_0[2-5]');broad=ids(C+r'gc_tree_\d+',C+r'vm_tree_06');TROPS=[(5,fern),(2,bush),(2,palmup)]
T={'niben':[(6,palm),(2,bw),(3,broad)],'heart':[(7,palm),(2,bw),(3,broad)],'weald':[(6,palm),(3,broad),(2,olive),(1,ww)],'gold':P['gold'][0],
 'colov':[(5,palm),(3,broad),(2,ch),(1,olive)],'valus':[(4,palm),(3,broad),(3,vm)]}
def trees():
    "Every plant these lists can place: treebase.py measures them."
    return sorted({m for v in P.values() for l in v for _,x in l for m in x}|{m for l in T.values() for _,x in l for m in x}|{m for _,x in TROPS for m in x}|set(palmup+kp+kps+pine+snow+snows))
