"""Willa i pawilon: spójność danych, progi, elementy zewnętrzne w pokojach, wyposażenie w świetle drzwi, dach względem LiDAR. Uruchamiać po buduj.py geo.
Osobny skrypt, bo moduł willa.py podmienia tablice sal i otworów pałacu."""
import sys,itertools,collections,pickle,glob
from willa import *
przygotuj(); M=UKL_W[0]; MI=np.linalg.inv(M); zle=0; D=pickle.load(open(ROOT+'/model/build/willa.pkl','rb')); lok=lambda P,I=MI:P@I[:3,:3].T+I[:3,3]
def raport(n,x):
    global zle
    print(n,x or 'brak'); zle+=bool(x)
raport('sale nachodzące na siebie:',[(a,b,round(p.intersection(q).area,3)) for f in range(3) for (a,p),(b,q) in itertools.combinations([(k,Polygon(s['p'])) for k,s in SALE.items() if s['f']==f],2) if p.intersection(q).area>.002])
raport('mury o podejrzanej grubości:',[(o['id'],round(o['str'][1][0]-o['str'][0][0],2)) for o in OTW if not .05<o['str'][1][0]-o['str'][0][0]<1.0])
G={'W0-HOL':{'W1-HOL'},'W1-HOL':{'W2-HOL','W0-HOL'}}
for o in OTW:
    if o['kind']!='window': a,b=o['str'][0][1],o['str'][1][1]; G.setdefault(a,set()).add(b); G.setdefault(b,set()).add(a)
W={'portyk'}; st=['portyk']
while st:
    for n in G.get(st.pop(),()):
        if n not in W: W.add(n); st.append(n)
raport('sale bez dojścia:',[k for k in SALE if k not in W])
T={}
for Dk in('L','V'):
    for (k,m),v in D[Dk].items(): T.setdefault((k,m),[]).append(lok(np.concatenate([a[0] for a in v])).reshape(-1,3,3))
T={k:np.concatenate(v) for k,v in T.items()}; A=np.concatenate([v for (k,m),v in T.items() if k!='pawilon' and not k.startswith('D|')]); n=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]); F=A[n[:,2]>1e-7]; a,b=F.min(1),F.max(1); dz=collections.Counter()
for o in OTW:
    if o['kind']=='window': continue
    d0,d1=o['str'][0][0],o['str'][1][0]; z=o['z'][0]
    for t,w in itertools.product(np.linspace(-.12,1.12,10),(-.38,0,.37)):
        q=pt(o,o['a']+w*o['w'],d0+(d1-d0)*t,0)[:2]; i=np.nonzero((a[:,0]<=q[0])&(b[:,0]>=q[0])&(a[:,1]<=q[1])&(b[:,1]>=q[1])&(a[:,2]<z+.1)&(b[:,2]>z-.4))[0]
        if not any(min((V[0]-U[0])*(q[1]-U[1])-(V[1]-U[1])*(q[0]-U[0]) for U,V in((P[0],P[1]),(P[1],P[2]),(P[2],P[0])))>=-1e-6 for P in F[i][:,:,:2]): dz[o['id']]+=1
raport('progi z dziurą:',dict(dz)); wn=collections.Counter()
for (k,m),v in T.items():
    if k!='wext': continue
    ar=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1); c=v.mean(1)[ar>.0004]
    for r,s in SALE.items():
        q=c[(c[:,2]>s['z0']+.05)&(c[:,2]<s['z1']-.02)]
        if len(q): h=int(shapely.contains_xy(Polygon(s['p']).buffer(-.03),q[:,0],q[:,1]).sum()); wn[(m,r)]+=h
raport('elementy zewnętrzne w pokojach:',dict(+wn))
K=lok(np.concatenate([k.reshape(-1,3) for k in D['kol']])).reshape(-1,3,3); dr=collections.Counter()
for o in OTW:
    if o['kind']=='window': continue
    for s in(0,1):
        r=o['str'][s][1]
        if czy_zewn(r) or o['id']=='W0-D2': continue   # tylne drzwi prowadzą pod bieg schodów
        d=o['str'][s][0]; sg=-1 if s==0 else 1; B=sbox(*[f(x,y) for f in(min,max) for x,y in zip(pt(o,o['a']-o['w']/2+.08,d+sg*.03,0)[:2],pt(o,o['a']+o['w']/2-.08,d+sg*.5,0)[:2])]); z=o['z'][0]; q=K[(K[:,:,2].min(1)<z+1.9)&(K[:,:,2].max(1)>z+.05)]
        if any(Polygon(t[:,:2]).buffer(1e-4).intersects(B) for t in q[(q[:,:,0].max(1)>B.bounds[0])&(q[:,:,0].min(1)<B.bounds[2])&(q[:,:,1].max(1)>B.bounds[1])&(q[:,:,1].min(1)<B.bounds[3])]): dr[f"{o['id']}→{r}"]+=1
raport('wyposażenie w świetle drzwi:',dict(dr))
# --- LiDAR
import laspy
P=[]
for f in glob.glob(ROOT+'/pomiary/*.laz'): L=laspy.read(f); P.append(np.stack([np.asarray(L.x)-351061.4442,np.asarray(L.y)-349705.2561,np.asarray(L.z)-144.805-.263,np.asarray(L.classification)],1))
P=np.concatenate(P); uv=loc(P[:,:2]); P=np.c_[uv,P[:,2:]]
def porow(naz,I,ram,kawalki,zmin,klasy,zas):
    q=lok(P[:,:3],I); m=np.isin(P[:,3],klasy)&(q[:,0]>ram[0])&(q[:,0]<ram[2])&(q[:,1]>ram[1])&(q[:,1]<ram[3])&(q[:,2]>zmin)&(q[:,2]<zas); q=q[m]; k=20; w,h=int((ram[2]-ram[0])*k)+2,int((ram[3]-ram[1])*k)+2; Z=np.full((h,w),-9.)
    for (kw,mt),v in T.items():
        if kw not in kawalki or 'szklo' in mt: continue
        v=lok(v.reshape(-1,3)@M[:3,:3].T+M[:3,3],I).reshape(-1,3,3)
        for t in v:
            p=(t[:,:2]-ram[:2])*k; d=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(p[1,1]-p[0,1])
            if abs(d)<1e-6: continue
            x0,y0=np.maximum(np.ceil(p.min(0)).astype(int),0); x1,y1=np.minimum(np.floor(p.max(0)).astype(int),[w-1,h-1])
            if x1<x0 or y1<y0: continue
            X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); u=((X-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(Y-p[0,1]))/d; s=((p[1,0]-p[0,0])*(Y-p[0,1])-(X-p[0,0])*(p[1,1]-p[0,1]))/d; g=(u>=-1e-6)&(s>=-1e-6)&(u+s<=1+1e-6); z=t[0,2]+u*(t[1,2]-t[0,2])+s*(t[2,2]-t[0,2]); c=Z[y0:y1+1,x0:x1+1]; c[g]=np.maximum(c[g],z[g])
    i=np.round((q[:,:2]-ram[:2])*k).astype(int); zm=Z[i[:,1],i[:,0]]; d=(q[:,2]-zm)[zm>-5]; print(f'{naz}: punktów {len(q)}, |różnica| mediana {np.median(abs(d)):.3f} m, 90% {np.quantile(abs(d),.9):.3f}, do 0,20 m {(abs(d)<.2).mean():.1%}, przesunięcie {np.median(d):+.3f}'); return q,q[:,2]-zm,zm
q,d,zm=porow('dach willi',MI,(0,-.6,21.4,14),('wext',),5.5,(6,),15); print('duże różnice (x,y,LiDAR,model):',[tuple(np.round((*q[i],zm[i]),2)) for i in np.nonzero(abs(d)>.6)[0][:40]])
porow('mury pawilonu',np.linalg.inv(UKL_P[0]),(-2.95,-2.62,2.95,2.62),('pawilon',),2.6,(1,2,3,4,5,6),4.3); sys.exit(bool(zle))
