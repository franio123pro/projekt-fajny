"""Dach pałacu względem chmury LiDAR oraz teren względem NMT."""
from okolica import *
import laspy,glob,cv2
G=np.load(ROOT+'/model/build/geo.npz'); T=np.concatenate([G[n][G[n[:-1]+'I'].reshape(-1,3)] for n in G.files if n.endswith('/P') and n.split('|')[1] in('dach','ext','ext2') and 'szklo' not in n]).astype(float)
k=10; W,H=560,400; Zb=np.full((H,W),-9.); o=np.array([-1.5,-3.0])   # mapa wysokości modelu co 10 cm
a=(T[:,:,:2]-o)*k; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
for t,q,nn in zip(T,a,n):
    if abs(nn[2])<1e-6: continue
    x0,y0=np.maximum(np.ceil(q.min(0)).astype(int),0); x1,y1=np.minimum(np.floor(q.max(0)).astype(int),[W-1,H-1])
    if x1<x0 or y1<y0: continue
    X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); d=(q[1,0]-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(q[1,1]-q[0,1]); u=((X-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(Y-q[0,1]))/d; v=((q[1,0]-q[0,0])*(Y-q[0,1])-(X-q[0,0])*(q[1,1]-q[0,1]))/d; m=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6); z=t[0,2]+u*(t[1,2]-t[0,2])+v*(t[2,2]-t[0,2]); s=Zb[y0:y1+1,x0:x1+1]; s[m]=np.maximum(s[m],z[m])
P=[]
for f in glob.glob(ROOT+'/pomiary/*.laz'): L=laspy.read(f); P.append(np.stack([np.asarray(L.x)-351061.4442,np.asarray(L.y)-349705.2561,np.asarray(L.z)-144.805-.263,np.asarray(L.classification)],1))
P=np.concatenate(P); uv=loc(P[:,:2]); z=P[:,2]; m=(P[:,3]==6)&(z>5.5)&shapely.contains(PAL.buffer(-.3),shapely.points(uv)); uv,z=uv[m],z[m]; i=np.round((uv-o)*k).astype(int); zm=Zb[i[:,1],i[:,0]]; d=z-zm; ok=zm>0; ad=abs(d[ok])
print(f'punktów dachu {len(z)}, z odpowiednikiem {ok.mean():.1%}; |różnica| mediana {np.median(ad):.3f} m, 90% {np.quantile(ad,.9):.3f}, 95% {np.quantile(ad,.95):.3f}; do 0,20 m: {(ad<.2).mean():.1%}, do 0,50 m: {(ad<.5).mean():.1%}')
im=np.full((H,W,3),255,np.uint8); c=np.clip(d/.6,-1,1)
for (x,y),v,q in zip(i,c,ok):
    if 0<=x<W and 0<=y<H: im[H-1-y,x]=(120,120,120) if not q else (int(255*(1-max(v,0))),int(255*(1-abs(v))),int(255*(1-max(-v,0))))
cv2.imwrite(ROOT+'/model/kontrola/dach_lidar_roznica.png',cv2.resize(im,None,fx=2,fy=2,interpolation=0))
u,v=np.meshgrid(np.arange(-60,110,2.),np.arange(-60,120,2.)); u,v=u.ravel(),v.ravel(); x,y=swiat(u,v); g=P[P[:,3]==2]; from scipy.spatial import cKDTree; dd,j=cKDTree(g[:,:2]).query(np.stack([x,y],1)); far=shapely.distance(shapely.points(u,v),STREFA)>10.6; q=(dd<.5)&far; e=abs(g[j[q],2]-z_ter(u[q],v[q])); print(f'teren poza strefą wyrównaną przy pałacu: punktów {q.sum()}, mediana {np.median(e):.3f} m, 90% {np.quantile(e,.9):.3f}')
print('odchyłka ze znakiem (LiDAR minus model), kratka 4 m: mediana / liczba punktów')
for y0 in range(36,-4,-4): print(f'v{y0:3d}',' '.join((f'{np.median(d[s]):+5.2f}/{s.sum():<3d}' if (s:=ok&(uv[:,0]>=x0)&(uv[:,0]<x0+4)&(uv[:,1]>=y0)&(uv[:,1]<y0+4)).sum()>4 else '    .    ') for x0 in range(0,54,4)))
