"""Rebuild the Falcon's stored model from the untouched backup: remove extras, move detached groups onto the ship."""
import json,numpy as np,sys
M='/Users/Brendan/Repos/active/lego-rebuilds/uploads/c2145fac86f83d40/model.json'
W='/private/tmp/claude-503/s/420171649398/scratchpad/work/'
d=json.load(open(W+'falcon-model-backup.json'));B=np.load(W+'B.npy');cs=json.load(open(W+'comps.json'));P=d['pieces'];L=d['lots']
cfg=json.load(open(W+'cfg.json'))
drop=set()
for ci in cfg['drop_comps']: drop.update(cs[ci])
for i,p in enumerate(P):
    sz=B[i,1]-B[i,0]
    if L[p['l']]['name'].startswith('Hose, Rigid') and sz.argmax()==1 and sz[1]>=300: drop.add(i)
drop.update(cfg.get('drop_pieces',[]))
for mv in cfg['moves']:                       # rigid moves of whole groups: translate (dx,dy,dz) in LDraw units, optional rotation about y by deg around (cx,cz)
    idx=cs[mv['comp']]
    th=np.radians(mv.get('rot_y',0));R=np.array([[np.cos(th),0,np.sin(th)],[0,1,0],[-np.sin(th),0,np.cos(th)]])
    c=np.array([mv.get('cx',0),0,mv.get('cz',0)]);t=np.array(mv['t'],float)
    for i in idx:
        m=P[i]['m'];pos=R@(np.array(m[:3])-c)+c+t;mat=R@np.array(m[3:]).reshape(3,3)
        P[i]['m']=[round(float(v),4) for v in (*pos,*mat.ravel())]
keep=[i for i in range(len(P)) if i not in drop];new={o:n for n,o in enumerate(keep)}
steps=sorted({P[i]['s'] for i in keep});sm={s:n for n,s in enumerate(steps)}
used=sorted({P[i]['l'] for i in keep});lm={o:n for n,o in enumerate(used)}
out=[]
for i in keep:
    p=dict(P[i]);p['l']=lm[p['l']];p['s']=sm[p['s']];p['u']=[new[u] for u in p['u'] if u in new];out.append(p)
d['pieces']=out;d['lots']=[dict(L[o],qty=sum(1 for i in keep if P[i]['l']==o)) for o in used]
parts={l['part'] for l in d['lots']};d['meshes']={k:v for k,v in d['meshes'].items() if k in parts}
d['meta']['subtitle']=f"{len(out)} pieces"
json.dump(d,open(M,'w'),separators=(',',':'))
print(len(out),'pieces',len(steps),'steps')
