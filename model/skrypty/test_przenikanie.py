"""Czy elementy z zewnątrz (dach, elewacja) nie wchodzą do sal i czy wyposażenie nie wchodzi w ściany ani w światło drzwi. Uruchamiać po buduj.py geo."""
import sys,collections
from mury import *
G=np.load(ROOT+'/model/build/geo.npz'); zle=collections.Counter(); PR={k:Polygon(s['p']).buffer(-.03) for k,s in SALE.items()}
for p in PR.values(): shapely.prepare(p)
WN={f:unary_union([Polygon(s['p']).buffer(.02,join_style=2) for s in SALE.values() if s['f']==f or 'schod' in s['kod'].lower()]) for f in range(3)}
def tr(n): return G[n][G[n[:-1]+'I'].reshape(-1,3)].astype(float)
for n in G.files:
    if not n.endswith('/P'): continue
    kaw,m=n.split('|')[1:3]; m=m.split('/')[0]
    if kaw in('dach','ext','ext2'):
        T=tr(n); ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)
        for w in((1/3,1/3,1/3),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)):
            c=np.einsum('tij,i->tj',T,np.array(w)); c=c[(ar>.0004)]
            for k,p in PR.items():
                s=SALE[k]; q=c[(c[:,2]>s['z0']+DZ+.05)&(c[:,2]<s['z1']+DZ-.02)]
                if s['f']==2 and len(q): q=q[q[:,2]<np.minimum([dach_z(u)+DZ for u in q[:,0]],8.03+(q[:,1]-14.3)*1.1)-.3]   # pod połacią
                if m=='tynk_kremowy' and s['f']==2: continue   # ramy wolich oczu należą do poddasza
                if len(q): h=int(shapely.contains_xy(p,q[:,0],q[:,1]).sum()); zle[(kaw,m,k)]+=h if h else 0
zle=+zle; print('elementy zewnętrzne w salach:',dict(zle) or 'brak')
# meble: bryły kolizji z wnetrza.pkl
import pickle; K=np.concatenate(pickle.load(open(ROOT+'/model/build/wnetrza.pkl','rb'))['kol']).reshape(-1,3,3); c=K.mean(1); f=np.where(c[:,2]>6.85+DZ,2,np.where(c[:,2]>3.6+DZ,1,0)); po=collections.Counter()
for i in range(3):
    q=K[f==i].reshape(-1,3); z=~shapely.contains_xy(WN[i],q[:,0],q[:,1]); d=shapely.distance(WN[i],shapely.points(q[z][:,:2]))
    for x,y,r in zip(q[z][:,0],q[z][:,1],d):
        if r>.08: k=min((k for k,s in SALE.items() if s['f']==i),key=lambda k:Polygon(SALE[k]['p']).distance(Point(x,y))); po[(k,round(x),round(y))]=max(po[(k,round(x),round(y))],round(float(r),2))
print('meble w murze ponad 8 cm (sala, u, v): głębokość',dict(po) or 'brak')
dr=collections.Counter()
for o in OTW:
    if o['kind']=='window': continue
    for s in(0,1):
        n=o['str'][s][1]
        if czy_zewn(n) or n=='SCHODY-G' or n.startswith(('SCHODY','KL-S','ZAP')): continue
        d=o['str'][s][0]; sg=-1 if s==0 else 1; b=(o['a']-o['w']/2+.08,d+sg*.02,o['a']+o['w']/2-.08,d+sg*.55); B=sbox(*b) if o['ax']==0 else sbox(b[1],b[0],b[3],b[2]); Kf=K[f==o['f']]; m=(Kf[:,:,0].max(1)>B.bounds[0])&(Kf[:,:,0].min(1)<B.bounds[2])&(Kf[:,:,1].max(1)>B.bounds[1])&(Kf[:,:,1].min(1)<B.bounds[3])&(Kf[:,:,2].min(1)<ZP[o['f']]+DZ+1.9)
        if any(Polygon(t[:,:2]).buffer(1e-4).intersects(B) for t in Kf[m]): dr[f"{o['id']}→{n}"]+=1
print('meble w świetle drzwi:',dict(dr) or 'brak'); sys.exit(bool(zle or po or dr))
