"""Developer tool: traces the painted roads of a finished world and writes them to data/roads.txt, which build_npcs.py turns into scripts/cyrodiil/roads_data.lua for the travelers (travelers.lua).
The converter itself only needs that file, so nobody else needs what this tool needs: Python with numpy and Pillow, the map generator of the NGLA Map and Tracking Overhaul (finds and thins the
roads) and the road exporter of Travelers of Morrowind (junctions, gaps, dead ends). Both are the user's own projects; settings.ini names them:
  [developer]
  ngla_generator = ...    folder with cyrodiil.py and render.py
  roadgen = ...           folder with export_roads.py
python roads.py ../Cyrodiil/CyrodiilWorld.esm      also draws work/roads.png"""
import sys,math,re,os
import numpy as np
import config
for k in('ngla_generator','roadgen'):sys.path.insert(1,config.clean(config._c.get('developer',k)))
import cyrodiil as ngla,export_roads as X
import json,pathlib
CELL=8192. # NGLA's and the exporter's square; Oblivion's cells are half as wide
world=sys.argv[1];land=ngla.Land(pathlib.Path(world));frame=land.frame();PX=ngla.PX
road={i for i,(e,t) in land.ltex.items() if ngla.ROAD.search(e+' '+t)};print('road textures',sorted(land.ltex[i][0] for i in road))
R=np.zeros((frame.rows*frame.px,frame.cols*frame.px),np.float32);H={};top=(frame.max_y+1)*2-1
for c,rec in land.land.items():
    (cx,cy),_=land.water[c];h,v,g,rd=ngla._decode(rec,{0:(0,0,0)},road)
    if h is None:continue
    H[cx,cy]=h;r,q=(top-cy)*PX,(cx-frame.min_x*2)*PX;R[r:r+PX,q:q+PX]=rd[::-1]
class Heights:
    def at(s,x,y):
        g=math.floor(x/4096),math.floor(y/4096);h=H.get(g)
        if h is None:return 0.
        u,v=(x-g[0]*4096)/128,(y-g[1]*4096)/128;i,j=min(31,int(u)),min(31,int(v));u-=i;v-=j
        return float((h[j,i]*(1-u)+h[j,i+1]*u)*(1-v)+(h[j+1,i]*(1-u)+h[j+1,i+1]*u)*v)
heights=Heights();paths=ngla._roads(R,frame)
IC=(28672.,63424.);WALL=9700. # the walls of the Imperial City; the paint on the soil under its paving means nothing
KV=[land.city_squares[w] for w in(0x32afe,0x71f7c,0x5cf61)]
kvatch=lambda x,y:any(a<=x//4096<=c and b<=y//4096<=d for a,b,c,d in KV) # a ruin: nobody goes there
to=lambda p:np.array([[(x/CELL-frame.min_x)*16,(frame.max_y+1-y/CELL)*16] for x,y in p]);back=lambda c,r:(frame.min_x*CELL+c*512,(frame.max_y+1)*CELL-r*512)
def outside(p): # the parts of a path that count
    o=[[]]
    for c,r in p.tolist():
        x,y=back(c,r)
        if math.hypot(x-IC[0],y-IC[1])<WALL or kvatch(x,y):o.append([])
        else:o[-1].append((c,r))
    return [np.array(q) for q in o if len(q)>2]
paths=[q for p in paths for q in outside(p)]
# Bridges are objects, not paint. Their decks, from bank to bank; and ways through gates into cities whose streets are paved with objects
BRIDGES={'Imperial City':[(1408,63360),(2400,63424),(8000,63424),(13900,63424),(15600,63424)],'Niben, in the north':[(61056,31616),(56369,27467),(51729,23391)],'Panther River':[(109440,13440),(110875,13225),(112768,12928)],
 'by the Imperial Bridge Inn':[(123520,-20096),(123629,-21944),(123520,-23424)],'east of Bravil':[(118400,-56960),(119293,-57752),(120448,-58496)],'west of Bravil':[(56704,-29568),(56640,-30931),(56448,-32128)],'south of the lake':[(3300,29900),(4915,29800),(6901,29800),(8885,29800),(10200,29700)]}
GATES={'Imperial City':[(15600,63424),(19000,63424),(21700,63424)],'Bravil':[(66240,-29300),(66240,-31900),(65300,-34300)],'Skingrad':[(-62848,2688),(-64700,2900),(-68100,3350)]}
paths+=[to(p) for p in(*BRIDGES.values(),*GATES.values())]
nodes,edges,st=X.build_graph(paths,frame.min_x,frame.max_y,heights,None);print(st)
REG={tuple(map(int,k.split(','))):v for k,v in json.load(open(config.WORK+'/regions.json')).items()}
def comps():
    p=list(range(len(nodes)))
    def f(a):
        while p[a]!=a:p[a]=p[p[a]];a=p[a]
        return a
    for a,b,*_ in edges:p[f(a)]=f(b)
    L={}
    for a,b,q,_ in edges:L[f(a)]=L.get(f(a),0)+X._length(q)
    return f,L
import tes4,struct,pave # the converter's own readers
from tes4 import z as text
RR=tes4.load(world);BB={r.id:text(r.d().get(b'MODL',b'')).lower() for r in RR if r.type in('STAT','ACTI','DOOR')};decks=[]
for r in RR:
    if r.type!='REFR' or r.world!=0x3c:continue
    d=r.d();m=BB.get(struct.unpack('<I',d[b'NAME'])[0]) or '';p=struct.unpack('<6f',d[b'DATA'])
    if 'bridge' in m and 'sign' not in m:decks.append((0x3c,m,p,struct.unpack('<f',d[b'XSCL'])[0] if b'XSCL' in d else 1.))
pave.LOW,pave.HIGH=-20,3500;deck=pave.Paving(decks)
def floor(x,y):
    g=heights.at(x,y);h=deck.over(0x3c,x,y,g);return round(g if h is None else h)
CITIES=[(p.x,p.y,p.reach*.85) for p in land.places() if p.reach and p.name!='Kvatch' and not p.name.startswith('Imperial')]
def town(x,y):return math.hypot(x-IC[0],y-IC[1])<WALL or any(math.hypot(x-a,y-b)<r for a,b,r in CITIES)
f,L=comps();print(len(nodes),'nodes',len(edges),'edges, pieces',sorted(map(round,L.values()),reverse=True)[:25])
if __name__=='__main__':
    reg=sorted(set(REG.values()));row=lambda p:'%d %d %d'%(round(p[0]),round(p[1]),floor(*p))
    with open(config.DATA+'/roads.txt','w',encoding='utf8',newline='\n') as o:
        o.write('regions '+' '.join(reg)+'\nnodes %d\n'%len(nodes)) # nodes: x y z region town      edges: node node length gap town%|points between
        for p in nodes:o.write('%s %d %d\n'%(row(p),reg.index(REG.get((int(p[0]//4096),int(p[1]//4096)),'heart')),town(*p)))
        o.write('edges %d\n'%len(edges))
        for a,b,q,link in edges:o.write('%d %d %d %d %d|%s\n'%(a+1,b+1,round(X._length(q)),link,round(100*sum(town(*p) for p in q)/len(q)),' '.join(map(row,q[1:-1]))))
    for k,p in BRIDGES.items():print(k,[(floor(*q),round(heights.at(*q))) for q in p])
    from PIL import Image,ImageDraw
    k=20/4096;xs=[g[0] for g in H];ys=[g[1] for g in H];x0,x1,y0,y1=max(-64,min(xs)),min(60,max(xs)+1),max(-50,min(ys)),min(50,max(ys)+1);im=Image.new('RGB',((x1-x0)*20,(y1-y0)*20),(26,50,76))
    for (gx,gy),h in H.items():
        t=np.clip(h[:32:2,:32:2][::-1]/120+60,60,220).astype(np.uint8);a=np.where((h[:32:2,:32:2][::-1]>0)[...,None],np.stack([t//2,t//2+20,t//3],-1),np.uint8([40,70,96])).astype(np.uint8);im.paste(Image.fromarray(a).resize((20,20)),((gx-x0)*20,(y1-1-gy)*20))
    d=ImageDraw.Draw(im);P=lambda p:((p[0]/4096-x0)*20,(y1-p[1]/4096)*20);C=[(255,255,255),(255,220,80),(90,220,255),(255,140,220),(150,255,140),(255,170,90)];big=sorted(L,key=L.get,reverse=True);deg=X._degrees(edges)
    for w,(a,b,c,e) in land.city_squares.items():d.rectangle([P((a*4096,e*4096+4096)),P((c*4096+4096,b*4096))],outline=(120,120,255))
    for a,b,r in CITIES:d.ellipse([P((a-r,b+r)),P((a+r,b-r))],outline=(120,255,255))
    for a,b,q,link in edges:d.line([P(p) for p in q],fill=(255,40,40) if link else C[min(5,big.index(f(a)))],width=3)
    for i,p in enumerate(nodes):
        if deg[i]==1:x,y=P(p);d.ellipse((x-4,y-4,x+4,y+4),outline=(255,120,0),width=2);d.text((x+5,y),'%d'%i,fill=(255,200,120))
    im.save(config.WORK+'/roads.png');print(im.size)
    print('gap south of Bravil',[round(heights.at(84864-i*205,-68480-i*205)) for i in range(11)])
