"""Niezależna kontrola elewacji: położenie aparatu wyznaczone z narożników okien na zdjęciu dziedzińca z 2019 r. i odchyłka każdego narożnika w metrach.
Punkty (piksele przy szerokości 2400) odczytano ręcznie, z dokładnością około 1-2 px, czyli 1-4 cm.
  python model/skrypty/kontrola_zdjecia.py   -> liczby i parametry widoku do porównania w spacerze"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sciany import *
from scipy.optimize import least_squares
W,H=2400,1600
# otwór: lico, rogi zdjęcia w kolejności lewy górny, prawy górny, prawy dolny, lewy dolny (None = zasłonięty lub nieostry)
Z={'F1-039':((244,749.5),(364,766.5),(361,901),(240,891)),'F0-055':((240,1047),(350.5,1049),None,(238,1159)),'F1-040':((572,799.5),(659.5,812),(655.5,927.5),(570,920)),
 'F0-056':((572.5,1052.5),(653.5,1054),(650.5,1149),None),'F1-041':((917.5,848.5),(1006,862.5),(1006,956),(917.5,948.5)),'F0-057':((910,1059),(963.5,1060),(962.5,1139),(909,1137.5)),
 'F1-042':((1161.5,888),(1205,894),None,None),'F1-044':((1530.5,945.5),(1551,948),(1551.5,1007.5),(1530.5,1006)),'F0-005x':((1529,1073),(1547,1074),(1547,1124),None),
 'F1-066':((1633,949),(1665.5,947),(1666,995),(1634,995)),'F1-067':((1854.5,927),(1901.5,923),(1902,978.5),(1855.5,980)),'F0-078':((1859,1060.5),(1905.5,1059.5),(1906,1117.5),(1860,1119)),
 'F0-008':((2145.5,1049.5),(2241,1049),None,None)}
O={o['id']:o for o in OTW}; X,Q,N=[],[],[]
for k,R in Z.items():
    o=O[k]; d=[d for d,n,_ in o['str'] if czy_zewn(n)][0]; s=-1 if o['ax']==0 else 1; a0,a1=o['a']-s*o['w']/2,o['a']+s*o['w']/2   # patrząc z dziedzińca na południe u maleje w prawo, na zachód v rośnie w prawo
    for i,(q,a,z) in enumerate(zip(R,(a0,a1,a1,a0),(o['z'][1],o['z'][1],o['z'][0],o['z'][0]))):
        if q: X.append(pt(o,a,d,z+DZ)); Q.append(q); N.append((k,('LG','PG','PD','LD')[i],o['ax']))
X,Q=np.array(X,float),np.array(Q,float)
def baza(az,el,ro):
    f=np.array([-math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)]); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); g=np.cross(r,f); c,s=math.cos(ro),math.sin(ro); return f,r*c+g*s,g*c-r*s
def rzut(p,X):
    f,r,g=baza(*p[3:6]); d=X-p[:3]; t=d@f; x,y=d@r/t,-(d@g)/t; k=1+p[7]*(x*x+y*y); F=p[6]*1000; return np.stack([W/2+F*x*k,H/2+p[8]*100+F*y*k],1),t
# Rzędne zaczepiono o punkty zmierzone przez LiDAR: kalenicę główną (v=6,43; z=12,98) i rynnę prawego skrzydła (u=11,1; z=6,40).
# Wysokości okien są niewiadomymi: górna krawędź i parapet osobno dla parteru, I piętra części głównej i I piętra prawego skrzydła.
KAL=np.array([(440,434),(520,459),(800,550),(850,570),(920,590),(1180,675),(1290,711)],float); RYN=np.array([(1600,922),(1800,899),(2040,866)],float)
GR=np.array([(0 if n[0].startswith('F0') else 4 if n[2] else 2)+(n[1][1]=='D') for n in N]); BRAMA=np.array([n[0]=='F0-008' for n in N])
def promien(p,q):
    f,r,g=baza(*p[3:6]); F=p[6]*1000; a=(q[:,0]-W/2)/F; b=(q[:,1]-H/2-p[8]*100)/F; x,y=a,b
    for _ in range(4): k=1+p[7]*(x*x+y*y); x,y=a/k,b/k
    return f+x[:,None]*r-y[:,None]*g
def bl(P):
    p=P[:9]; X1=X.copy(); X1[~BRAMA,2]=P[9+GR][~BRAMA]; q,t=rzut(p,X1); e=(q-Q)/3; e[BRAMA]*=.05
    d=promien(p,KAL); zk=p[2]+d[:,2]*(6.43-p[1])/d[:,1]; d=promien(p,RYN); zr=p[2]+d[:,2]*(11.1-p[0])/d[:,0]
    return np.r_[e.ravel(),p[7]*5,p[8]/2,(zk-12.98)/.04,(zr-6.40)/.04]
z0=[2.65,1.2,6.0,4.42,6.05,4.7]
best=min((least_squares(bl,[u,v,1.7,az,0,0,1.6,0,0]+z0,loss='soft_l1',max_nfev=600) for u,v in((36,30),(39,28),(38,24)) for az in(2.2,2.5,2.9)),key=lambda r:r.cost); p=best.x[:9]; ZO=best.x[9:]
q,t=rzut(p,X); E=(Q-q)*(t/(p[6]*1000))[:,None]
# E: odchyłka w płaszczyźnie prostopadłej do promienia; dla lica pod kątem poziomą składową dzielimy przez cosinus kąta
f,r,g=baza(*p[3:6]); kos=np.array([abs(r[0]) if ax==0 else abs(r[1]) for *_,ax in N]); eh,ev=E[:,0]/np.maximum(kos,.2),-E[:,1]; e=np.hypot(eh,ev)
if __name__=='__main__':
    print('wysokości ze zdjęcia: parter %.2f-%.2f, I piętro część główna %.2f-%.2f, prawe skrzydło %.2f-%.2f'%(ZO[1],ZO[0],ZO[3],ZO[2],ZO[5],ZO[4]))
    print(f'aparat u={p[0]:.2f} v={p[1]:.2f} z={p[2]:.2f}, azymut {math.degrees(p[3]):.1f}°, pochylenie {math.degrees(p[4]):.1f}°, pole widzenia pionowe {2*math.degrees(math.atan(H/2/(p[6]*1000))):.1f}°, dystorsja {p[7]:.3f}, przesunięcie {p[8]*100:.0f} px')
    print(f'punktów {len(X)}; odchyłka: mediana {np.median(e):.3f} m, 90% {np.quantile(e,.9):.3f}, maks. {e.max():.2f}; reprojekcja mediana {np.median(np.linalg.norm(q-Q,axis=1)):.1f} px')
    for k in Z: m=[i for i,n in enumerate(N) if n[0]==k]; print(f'  {k:8s} odl. {t[m].mean():4.1f} m  poziomo',' '.join(f'{N[i][1]}{eh[i]:+.2f}' for i in m),'  pionowo',' '.join(f'{N[i][1]}{ev[i]:+.2f}' for i in m))
