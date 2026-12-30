"""Mury, otwory, okna i drzwi pałacu z danych JSON."""
import json, math, os, numpy as np
from shapely.geometry import Polygon, Point, LineString, box as sbox
from shapely.ops import unary_union
from siatka import *
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
D=json.load(open(ROOT+'/model/dane/palac.json',encoding='utf8')); Z=D['poziomy']; DZ=D['posadowienie'];   # rzędne w danych i skryptach murów są „projektowe” (parter 0,35); w terenie wszystko poza dachem leży o DZ wyżej (DZ jest ujemne)
ZP=[Z['parter'],Z['pietro'],Z['poddasze']]; ZS=[Z['sufit0'],Z['sufit1'],Z['sufit2']]
AP=tuple(D['osie']['wiezyczka']); OR=D['osie']['ryzalit']; OP=D['osie']['portyk']   # oś i promień apsydy schodów; oś ryzalitu (v); oś portyku (u)
def wiel(r):
    if not isinstance(r[0],(list,str)): u0,v0,u1,v1=r; return [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    o=[]
    for p in r:
        if p=='apsyda': o+=[(AP[0]+AP[2]*math.cos(t),AP[1]+AP[2]*math.sin(t)) for t in np.linspace(0,math.pi,19)[1:]]
        else: o.append(tuple(p))
    return o
def ccw(p): return list(p) if Polygon(p).exterior.is_ccw else list(p)[::-1]
SALE={}
for f in range(3):
    for k,r in D[f'sale{f}'].items(): SALE[k]=dict(f=f,p=ccw(wiel(r)),z0=ZP[f],z1=ZS[f],kod=k)
SALE['SCHODY-G'].update(z1=7.0)
for k in('LACZ-1A','LACZ-1B'): SALE[k]['z1']=6.15   # dach łącznika przy wieży leży na 6,0-6,2 m (LiDAR), więc strop musi być niżej niż w sąsiednich salach
OBRYS=ccw(wiel(D['obrys'])); PORTYK=ccw([(OP-1.4,12.1),(OP+1.4,12.1),(OP+1.4,13.3),(OP-1.4,13.3)]); w=D['wieza']; WIEZA=ccw([(w[0],w[1]),(w[2],w[1]),(w[2],w[3]),(w[0],w[3])])
def ukryta(a,b):  # krawędzie na styku wieży z korpusem
    m=((a[0]+b[0])/2,(a[1]+b[1])/2); return (abs(a[0]-9.75)<.01 and abs(b[0]-9.75)<.01) or (abs(m[1]-5.5)<.01 and m[0]>7.8 and m[0]<9.8 and abs(a[1]-b[1])<.01)
def krawedzie(P): return [(np.array(P[i]),np.array(P[(i+1)%len(P)])) for i in range(len(P))]
STRONY=[(k,s['f'],krawedzie(s['p']),1) for k,s in SALE.items()]+[('SCHODY-G',1,krawedzie(SALE['SCHODY-G']['p']),1)]
ZEWN=[('ext',None,[e for e in krawedzie(OBRYS) if not ukryta(*e)],-1),('portyk',0,[e for e in krawedzie(PORTYK) if e[0][1]+e[1][1]>24.3],-1),('wieza',None,[e for e in krawedzie(WIEZA) if not(abs(e[0][0]-9.75)<.01 and abs(e[1][0]-9.75)<.01)],-1)]
def wczytaj_otwory():
    O=[]
    for f,n in ((0,'ground'),(1,'first')):
        for o in json.load(open(f'{ROOT}/plany/palace_{n}_corrected.json',encoding='utf8'))['openings']:
            if o['id'] in D['pomin_otwory']: continue
            b=o['box_uv']; i=0 if o['axis']=='u' else 1; kind=o['kind']; z=dict(window=[(1.35,2.65),(4.40,6.03)][f]).get(kind,(ZP[f],ZP[f]+2.1))
            e=dict(id=o['id'],f=f,os=o['axis'],c=list(o['center_uv']),w=o['width_m'],wew=min(b[2+i]-b[i],o['width_m']+.5),kind=kind,z=list(z),luk=0,zr='rzut 1983')
            c=D['zmien_otwory'].get(o['id'],{}); e.update({k:v for k,v in c.items()}); 
            if 'w' in c: e['wew']=c['w']+(.3 if kind=='window' else 0)
            O.append(e)
    for i,k,os_,c,w_,z,zr in D['dodaj_otwory']:
        f=int(i[1]); O.append(dict(id=i,f=f,os=os_,c=c,w=w_,wew=w_+(.3 if k=='window' else 0),kind=k,z=z or [ZP[f],ZP[f]+2.0],luk=0,zr=zr))
    for o in O:
        q=D['osie_otworow'].get(o['id'])
        if q: o['c']=q if o['os']=='u' else q[::-1]   # [wzdłuż ściany, w głąb]
    return O
# styl skrzydeł: (materiał, typ, liczba skrzydeł, wysokość, łuk)
STYL={'F0-001':('krata',2,2.55,0),'F0-002':('krata',2,2.75,.32),'F0-003':('krata',1,2.35,.3),'F0-006':('krata',2,2.45,.3),'F0-007':('kaseton',2,2.6,0),'F0-008':('krata',2,2.7,0),
 'F0-009':('szklane_ciemne',2,2.5,.3),'F0-010':(None,0,2.75,0),'F1-001':('szklane_ciemne',0,2.75,.45),'F0-019':(None,0,2.45,.3),'F0-021':('stylowe',2,2.35,.25),'F0-022':('stylowe',2,2.4,.28),'F0-023':('stylowe',2,2.4,.28),
 'F0-017':('stylowe',2,2.25,.2),'F0-018':('stylowe',2,2.25,.2),'F0-034':('stylowe',2,2.25,.2),'F0-035':('stylowe',2,2.25,.2),'F0-011':('biale',1,2.1,0),'F0-013':('stylowe',2,2.3,.25),'F0-014':('stylowe',2,2.3,.25),'F0-024':('stylowe',1,2.1,0),'F0-016':('stylowe',1,2.05,0),'F0-015':('stylowe',1,2.1,0),
 'F1-004':('stylowe',2,2.35,.28),'F1-007':('stylowe',2,2.35,.28),'F1-008':('stylowe',2,2.35,.28),'F1-009':('stylowe',2,2.35,.28),'F1-012':('stylowe',2,2.35,.28),'F1-013':('stylowe',2,2.35,.28),'F1-073':('stylowe',2,2.35,.28),'F1-074':(None,0,2.4,0),
 'F1-015':(None,0,2.05,0),'F1-ZAP':(None,0,2.2,0),'F0-031':(None,0,2.1,.35),'F0-087':('szklane_jasne',2,2.2,0),'F2-20':('ciemne_gl',1,2.0,0),'F0-032':('plyta',1,2.05,0),'F0-029':('plyta',1,2.05,0)}
OTW=wczytaj_otwory()
for o in OTW:
    if o['kind']!='window':
        st=STYL.get(o['id'],('biale' if o['f']<2 else 'ciemne_gl',2 if o['w']>1.25 else 1,2.05,0)); o['styl']=st; o['z']=[ZP[o['f']],ZP[o['f']]+st[2]]; o['luk']=st[3]; o['wew']=o['w']
        if o['id']=='F0-010': o['wew']=1.65
def przeciecia(E,ax,a,sg):
    """głębokości przecięć prostej (współrzędna wzdłuż ściany = a) z krawędziami; sg: strona, w którą leży wnętrze"""
    r=[]
    for i,(p,q) in enumerate(E):
        p0,q0=p[ax],q[ax]
        if abs(p0-q0)<1e-6 or not (min(p0,q0)-1e-9<=a<=max(p0,q0)+1e-9): continue
        t=(a-p0)/(q0-p0); r.append((p[1-ax]+t*(q[1-ax]-p[1-ax]),i))
    return r
def przypisz(o):
    ax=0 if o['os']=='u' else 1; a,c=o['c'][ax],o['c'][1-ax]; o['ax']=ax; o['a']=a; o['str']=[]
    for sg in(-1,1):
        best=None
        for typ,L in((0,STRONY),(1,ZEWN)):
            for nm,f,E,ori in L:
                if f is not None and f!=o['f']: continue
                for d,i in przeciecia(E,ax,a,sg):
                    p,q=E[i]; n=np.array([-(q-p)[1],(q-p)[0]])*ori   # w stronę wnętrza pomieszczenia / na zewnątrz
                    if n[1-ax]*sg<=0: continue
                    if (d-c)*sg<-.2: continue
                    if best is None or (d-best[0])*sg<0: best=(d,nm,E)
        if best is None: raise SystemExit(f"otwór {o['id']}: brak ściany po stronie {sg}")
        o['str'].append(best)
    return o
for o in OTW:
    przypisz(o)
def strona_g(o,s,a):
    d0,nm,E=o['str'][s]; r=[d for d,_ in przeciecia(E,o['ax'],a,0)]; r=[d for d in r if abs(d-d0)<.8]; return min(r,key=lambda d:abs(d-d0)) if r else d0   # dalej niż 0,8 m jest już inna ściana
def obrys_otw(o,szer,dz=0,pod=None):
    P=luk(szer,o['z'][0] if pod is None else pod,o['z'][1]+dz,o['luk'],10); return [(o['a']+x,z) for x,z in P]
def czy_zewn(nm): return nm in('ext','portyk','wieza')
def rama_glab(o):
    """głębokość płaszczyzny stolarki"""
    d0,d1=o['str'][0][0],o['str'][1][0]; e0,e1=czy_zewn(o['str'][0][1]),czy_zewn(o['str'][1][1]); g=min(.2,abs(d1-d0)*.4)
    if e0: return d0+g
    if e1: return d1-g
    return (d0+d1)/2 if abs(d1-d0)<.45 else d0+.16
def pt(o,a,d,z): return (a,d,z) if o['ax']==0 else (d,a,z)
def wyciecia(nm,f,p,q,z0,z1):
    """otwory rzutowane na krawędź p->q (współrzędne: odległość od p, z)"""
    L=np.linalg.norm(q-p); R=[]
    for o in OTW:
        for s in(0,1):
            if o['str'][s][1]!=nm: continue
            ax=o['ax']; 
            if abs(q[ax]-p[ax])<1e-6: continue
            szer=o['w'] if czy_zewn(nm) else o['wew']
            # czy ta krawędź jest tą samą ścianą?
            lo,hi=max(min(p[ax],q[ax]),o['a']-szer/2),min(max(p[ax],q[ax]),o['a']+szer/2)
            if hi-lo<1e-3: continue
            m=(lo+hi)/2; t=(m-p[ax])/(q[ax]-p[ax]); d=p[1-ax]+t*(q[1-ax]-p[1-ax])
            if abs(d-strona_g(o,s,m))>.02: continue
            P=Polygon([((a-p[ax])/(q[ax]-p[ax])*L,z) for a,z in obrys_otw(o,szer,.06 if o['kind']=='window' and not czy_zewn(nm) else 0)])
            R.append((o,P.buffer(0)))
    return R
