import json,sys,numpy as np
R0='/Users/Brendan/Repos/active/lego-rebuilds/'
yaw,TX,TZ=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]);out=sys.argv[4]
FLOOR=-16.0
h=json.load(open('hangar.json'));f=json.load(open(R0+'demos/falcon-75192/model.json'))
# falcon world boxes for kept pieces: recompute from backup order via cfg (same logic as fix.py)
d=json.load(open('falcon-model-backup.json'));B=np.load('B.npy');cs=json.load(open('comps.json'));P=d['pieces'];L=d['lots']
cfg=json.load(open('cfg_final.json'))
drop=set()
for ci in cfg['drop_comps']: drop.update(cs[ci])
for i,p in enumerate(P):
    sz=B[i,1]-B[i,0]
    if L[p['l']]['name'].startswith('Hose, Rigid') and sz.argmax()==1 and sz[1]>=300: drop.add(i)
drop.update(cfg['drop_pieces'])
keep=[i for i in range(len(P)) if i not in drop]
assert len(keep)==len(f['pieces']),(len(keep),len(f['pieces']))
KB=B[keep]
bot=np.sort(KB[:,1,1]);n=max(3,int(0.005*len(bot)))
base=None
for k in range(len(bot)-1,-1,-1):   # lowest = largest y
    if ((bot>=bot[k]-12)&(bot<=bot[k]+12)).sum()>=n: base=bot[k];break
# use the lowest cluster's top-most member level: highest y among cluster
print('falcon base y',base)
ctr=np.array([(KB[:,0,0].min()+KB[:,1,0].max())/2,0,(KB[:,0,2].min()+KB[:,1,2].max())/2])
th=np.radians(yaw);R=np.array([[np.cos(th),0,np.sin(th)],[0,1,0],[-np.sin(th),0,np.cos(th)]])
dy=FLOOR-base
t=np.array([TX,dy,TZ])
# merge
H=len(h['pieces']);SH=max(p['s'] for p in h['pieces'])+1
colors=dict(h['colors']);colors.update({k:v for k,v in f['colors'].items() if k not in colors})
meshes=dict(h['meshes']);
for k,v in f['meshes'].items():
    if k in meshes and meshes[k]!=v: print('mesh differs',k)
    meshes.setdefault(k,v)
lots=[dict(l) for l in h['lots']];idx={(l['part'],l['color']):i for i,l in enumerate(lots)}
lm={}
for i,l in enumerate(f['lots']):
    k=(l['part'],l['color'])
    if k in idx: lots[idx[k]]['qty']+=l['qty']
    else: idx[k]=len(lots);lots.append(dict(l))
    lm[i]=idx[k]
pieces=[dict(p) for p in h['pieces']]
for p in f['pieces']:
    m=np.array(p['m']);pos=R@(m[:3]-ctr)+t;mat=R@m[3:].reshape(3,3)
    q=dict(p);q['m']=[round(float(v),4) for v in (*pos,*mat.ravel())];q['l']=lm[p['l']];q['s']=p['s']+SH;q['u']=[u+H for u in p['u']]
    pieces.append(q)
meta={'title':'Millennium Falcon in the Death Star hangar','subtitle':f"{len(pieces)} pieces",'converter':f['meta'].get('converter',4)}
json.dump({'meta':meta,'scale':h['scale'],'meshes':meshes,'colors':colors,'lots':lots,'pieces':pieces},open(out,'w'),separators=(',',':'))
print(len(pieces),'pieces; falcon centre',ctr.round(),'shift',t.round())
