"""Czy pod każdymi drzwiami jest widoczna od góry podłoga (bez dziur w progu)."""
from sciany import *
G=np.load(ROOT+'/model/build/geo.npz'); T=np.concatenate([G[n][G[n[:-1]+'I'].reshape(-1,3)] for n in G.files if n.endswith('/P') and not n.startswith('V|D~') and '|teren|' not in n]).astype(float)
N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); T=T[N[:,2]>1e-7]; a,b=T.min(1),T.max(1); zle=[]
for o in OTW:
    if o['kind']=='window': continue
    d0,d1=o['str'][0][0],o['str'][1][0]; z=ZP[o['f']]+DZ
    for t in np.linspace(-.12,1.12,14):
        for w in(-.38,0,.37):
            d=d0+(d1-d0)*t; q=(o['a']+w*o['w'],d) if o['ax']==0 else (d,o['a']+w*o['w']); m=np.nonzero((a[:,0]<=q[0])&(b[:,0]>=q[0])&(a[:,1]<=q[1])&(b[:,1]>=q[1])&(a[:,2]<z+.1)&(b[:,2]>z-.75))[0]; ok=False
            for i in m:
                A,B,C=T[i][:,:2]; s=[(V[0]-U[0])*(q[1]-U[1])-(V[1]-U[1])*(q[0]-U[0]) for U,V in((A,B),(B,C),(C,A))]
                if min(s)>=-1e-6: ok=True; break
            if not ok: zle.append((o['id'],round(float(t),2),w))
import collections; c=collections.Counter(z[0] for z in zle); print('drzwi',sum(o['kind']!='window' for o in OTW),'z dziurą w progu:',dict(c)); print(zle[:12]); raise SystemExit(bool(c))
