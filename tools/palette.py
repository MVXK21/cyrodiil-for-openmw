"""Which Tamriel Data plants grow in which region. Shared by build_trees.py and treebase.py."""
import json
import config,tes3
model={}
for f in tes3.FILES[2:4]:
    for t,s in tes3.load(f,('STAT','CONT','ACTI')):
        g=dict(reversed(s))
        if 'MODL' in g:model[tes3.z(g['NAME']).lower()]=tes3.z(g['MODL'])
LIST=json.load(open(config.DATA+'/palette.json')) # fixed lists: a plant that a later Tamriel Data adds must not change what grows here
_gone=sorted({k for l in LIST.values() for k in l if k not in model})
if _gone:raise SystemExit('%d plants of data/palette.json are not in this Tamriel Data: %s'%(len(_gone),', '.join(_gone[:5])))
palm,fern,bush,kps,olive,oak,gc,bw,hl,ww,vm,jm,ch,chs,kp,pop,snow,pine,snows=(LIST[k] for k in('palm','fern','bush','kps','olive','oak','gc','bw','hl','ww','vm','jm','ch','chs','kp','pop','snow','pine','snows'))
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
palmup,broad=LIST['palmup'],LIST['broad'];TROPS=[(5,fern),(2,bush),(2,palmup)]
T={'niben':[(6,palm),(2,bw),(3,broad)],'heart':[(7,palm),(2,bw),(3,broad)],'weald':[(6,palm),(3,broad),(2,olive),(1,ww)],'gold':P['gold'][0],
 'colov':[(5,palm),(3,broad),(2,ch),(1,olive)],'valus':[(4,palm),(3,broad),(3,vm)]}
def trees():
    "Every plant these lists can place: treebase.py measures them."
    return sorted({m for v in P.values() for l in v for _,x in l for m in x}|{m for l in T.values() for _,x in l for m in x}|{m for _,x in TROPS for m in x}|set(palmup+kp+kps+pine+snow+snows))
