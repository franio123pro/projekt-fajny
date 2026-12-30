"""Niezależna kontrola układu: surowe skany z 1983 r. (karta NID s. 20 i 22) dopasowane TYLKO do narożników głównych skrzydeł.
Pliki plany/*_corrected.json powstały przez wygięcie skanu (thin-plate spline) do narożników BDOT10k, które przy wieżyczce schodowej
i ryzalicie mają błąd do 0,8 m. Tutaj odwzorowanie jest afiniczne i dokłada się do niego gładką poprawkę z samych prostych skrzydeł,
więc przesunięcia pojedynczych elementów widać, zamiast je ukrywać.
  python model/skrypty/kalibracja_rzutu.py            -> model/kontrola/skan_{ground,first}.jpg i liczby
"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,cv2
from scipy.interpolate import RBFInterpolator
from sciany import *
NID=ROOT+'/dokumentacja/nid/palac-161512/strona-%d.jpg'
# narożniki proste: (u, v, znak x, znak y) -> po której stronie narożnika leży mur w układzie skanu (x rośnie na zachód, y na północ)
NAR=[(51.58,35.1),(40.4,35.1),(51.58,.25),(0,34.9),(10.38,34.9),(0,7.72),(40.4,12.1),(10.38,12.1)]
SKAN={0:(20,'ground',np.array([(333,1330),(650,1330),(339,330),(1784,1291),(1490,1291),(1778,527),(650,661),(1490,659)])*2.1205),
      1:(22,'first',np.array([(266,1389),(589,1389),(279,350),(1773,1367),(1464,1367),(1775,565),(599,699),(1480,701)])*2.0335)}
# między u=10,4 a 40,4 nie ma pewnych narożników, a oba arkusze rozjeżdżają się tam przeciwnie (oś wieżyczki 20,95 na parterze i 21,38 na piętrze;
# LiDAR: 21,15; wykusz ogrodowy 19,91 i 20,24; LiDAR 20,1). Różnicę dzielimy po połowie, co trafia w obie osie z LiDAR.
def srodek(f,u): return (1 if f==0 else -1)*np.interp(u,[10.4,15,19.5,22,30,40.4],[0,.12,.2,.2,.12,0])
def maska(pg):
    I=cv2.imread(NID%pg,0); m=(I<110).astype('u1'); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),'u1')); return I,m
def dociagnij(gr,p,r=34):
    """przesuwa zgrubnie wskazany narożnik na przecięcie krawędzi grubego muru"""
    x,y=map(int,np.round(p)); w=gr[y-r:y+r,x-r:x+r].astype(int); dx=np.abs(np.diff(w,axis=1)).sum(0).astype(float); dy=np.abs(np.diff(w,axis=0)).sum(1).astype(float)
    k=np.exp(-((np.arange(2*r-1)-r)/18.)**2); return np.array([x-r+np.argmax(dx*k)+1,y-r+np.argmax(dy*k)+1],float)
def odwzorowanie(f):
    pg,n,P=SKAN[f]; I,m=maska(pg); gr=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((17,17),'u1')); P=np.array([dociagnij(gr,p) for p in P]); T=np.array(NAR,float)
    A=np.linalg.lstsq(np.c_[P,np.ones(8)],T,rcond=None)[0]; r=T-np.c_[P,np.ones(8)]@A
    popr=RBFInterpolator(P/1000,r,kernel='thin_plate_spline',smoothing=.02,degree=1)
    def na_uv(p): p=np.atleast_2d(np.asarray(p,float)); q=np.c_[p,np.ones(len(p))]@A+popr(p/1000); q[:,0]+=srodek(f,q[:,0]); return q
    return I,m,na_uv,abs(r).max(),abs(T-na_uv(P)).max()
def raster(f,k=50,mg=1.5):
    """skan wyprostowany do siatki u,v (k pikseli na metr); zwraca obraz szary i maskę muru"""
    I,m,F,e0,e1=odwzorowanie(f); U,V=np.meshgrid(np.arange(-mg,51.6+mg,1/k),np.arange(35.1+mg,-3.5,-1/k))
    # odwrotność przez rzadką siatkę
    gx,gy=np.meshgrid(np.linspace(300,3950,45),np.linspace(400,3100,35)); p=np.c_[gx.ravel(),gy.ravel()]; q=F(p); R=RBFInterpolator(q,p/1000,kernel='thin_plate_spline',neighbors=30)
    h,w=U.shape; s=20; u=U[::s,::s]; v=V[::s,::s]; x=(R(np.c_[u.ravel(),v.ravel()])*1000).reshape(*u.shape,2).astype('f4'); X=cv2.warpAffine(x,np.float32([[s,0,0],[0,s,0]]),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.remap(I,X[...,0],X[...,1],cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderValue=255),k,mg,(e0,e1)
def przesuniecia(f,G,k,mg,zas=1.0):
    """dla każdej krawędzi pomieszczenia: o ile trzeba ją przesunąć w głąb muru (+) lub do wnętrza (-), żeby trafiła na lico w skanie"""
    B=cv2.morphologyEx((G<120).astype('u1'),cv2.MORPH_CLOSE,np.ones((5,5),'u1')); O=[]
    def cz(p): x=np.round((p[:,0]+mg)*k).astype(int); y=np.round((35.1+mg-p[:,1])*k).astype(int); return B[np.clip(y,0,B.shape[0]-1),np.clip(x,0,B.shape[1]-1)]
    t=np.arange(-zas,zas,1/k)
    for n,s in SALE.items():
        if s['f']!=f and not(n=='SCHODY-G'): continue
        for i,(a,b) in enumerate(krawedzie(s['p'])):
            L=np.linalg.norm(b-a)
            if L<.8: continue
            d=(b-a)/L; nz=np.array([d[1],-d[0]]); d0=[]     # nz: na zewnątrz pomieszczenia (obrys CCW)
            for q in np.linspace(.08,.92,max(6,int(L/.12))):
                c=cz(a+(b-a)*q+t[:,None]*nz); e=np.nonzero(np.diff(c.astype(int))==1)[0]
                if len(e): d0.append(t[e[np.argmin(abs(t[e]))]+1])
            if len(d0)>=4: O.append((n,i,a,b,nz,float(np.median(d0)),len(d0)))
    return O
def rysuj(f,G,k,mg,plik):
    im=cv2.cvtColor(G,cv2.COLOR_GRAY2BGR); T=lambda P:np.round([((x+mg)*k,(35.1+mg-y)*k) for x,y in P]).astype(np.int32)
    for n,s in SALE.items():
        if s['f']==f or n=='SCHODY-G': cv2.polylines(im,[T(s['p'])],True,(200,60,0),3,16); c=Polygon(s['p']).centroid; cv2.putText(im,n,tuple(int(v) for v in T([(c.x-.7,c.y)])[0]),0,.8,(0,0,220),2,16)
    cv2.polylines(im,[T(OBRYS)],True,(0,150,0),3,16)
    for o in OTW:
        if o['f']==f: a,b=T([pt(o,o['a']-o['w']/2,rama_glab(o),0)[:2],pt(o,o['a']+o['w']/2,rama_glab(o),0)[:2]]); cv2.line(im,tuple(map(int,a)),tuple(map(int,b)),(255,150,0) if o['kind']=='window' else (0,110,255),6,16)
    cv2.imwrite(plik,cv2.resize(im,None,fx=.8,fy=.8,interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,82])
if __name__=='__main__':
    for f in(0,1):
        G,k,mg,e=raster(f); O=przesuniecia(f,G,k,mg); n=SKAN[f][1]; W=np.array([abs(o[5]) for o in O]); print(f'{n}: narożniki skrzydeł afinicznie do {e[0]:.2f} m, po wygładzeniu do {e[1]:.2f} m; krawędzi {len(O)}, przesunięcie lica: mediana {np.median(W):.3f}, 90% {np.quantile(W,.9):.3f}, maks. {W.max():.2f} m')
        if '-v' in sys.argv:
            for o in sorted(O,key=lambda o:-abs(o[5])):
                if abs(o[5])>.13: print(f'   {o[0]:9s} kraw. {o[1]} ({o[2][0]:.2f},{o[2][1]:.2f})-({o[3][0]:.2f},{o[3][1]:.2f}) przesuń o {o[5]:+.2f} -> u{o[4][0]*o[5]:+.2f} v{o[4][1]*o[5]:+.2f}')
        rysuj(f,G,k,mg,f'{ROOT}/model/kontrola/skan_{n}.jpg')
