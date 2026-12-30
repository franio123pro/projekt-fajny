"""Dachy, hełmy, lukarny, wieża, szczyty i detal elewacji. Wymiary: chmura LiDAR, ortofotomapa, elewacje z karty (zał. 11), zdjęcia."""
from mury import *
# dach, hełmy, lukarny, kominy i gzyms główny mają rzędne z LiDAR; detal elewacji poniżej gzymsu jest w rzędnych projektowych i trafia na miejsce przez niz()
RZ=RZL
def dach_z(u): x=u if u<=5.45 else 10.9-u; return RZ-.8*(RX-x) if x<RX else RZ+RS*(x-RX)
def szyb(sd,v): x1=EYE_X+(EYE_H+.32)/RS; return dach_z(EYE_X),x1,((lambda x:x) if sd=='W' else (lambda x:10.9-x))
class niz:
    def __init__(s,S): s.S=S
    def __enter__(s): s.o=s.S.push(Tr(0,0,DZ))
    def __exit__(s,*a): s.S.M=s.o
PI=math.pi; STR=dict(S=0,E=PI/2,N=PI,W=-PI/2)
DW=Polygon
def plyta(x0,y0,x1,y1): return sbox(x0,y0,x1,y1)
FX,FZ=(1,0,0),(0,0,1)       # układ lokalny: lico patrzy w -y
def lico(S,m,poly,y,gr,tyl=False): S.wyciag(m,poly,(0,y,0),FX,FZ,gr,tyl=tyl)
class naw:
    def __init__(s,S,x,y,z=0,k='S'): s.S,s.M=S,Tr(x,y,z)@Rz(STR[k] if isinstance(k,str) else k)
    def __enter__(s): s.o=s.S.push(s.M)
    def __exit__(s,*a): s.S.M=s.o
def wazon(S,m,c,h): 
    P=[(.16,0),(.16,.06),(.06,.12),(.07,.2),(.2,.42),(.25,.58),(.2,.66),(.23,.7),(.12,.8),(.05,.9),(.06,.96),(0,1.0)]; S.tocz(m,[(r*h,z*h) for r,z in P],c,12)
def obelisk(S,m,c,h): S.tocz(m,[(.17*h,0),(.17*h,.14*h),(.11*h,.17*h),(.13*h,.24*h),(.1*h,.27*h),(.02*h,.95*h),(0,h)],c,4,PI/4,2*PI+PI/4)
def tralki(S,m,a,b,h,co=.24,sl=True):
    """balustrada kamienna między punktami a, b"""
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); d=(b-a)/L; n=max(1,int(L/co)); s=np.array([-d[1],d[0],0])
    o=S.push(np.block([[np.array([d,s,[0,0,1]]).T,a[:,None]],[np.zeros((1,3)),np.ones((1,1))]]))
    S.box(m,(0,-.1,0),(L,.1,.1)); S.box(m,(-.05,-.13,h-.12),(L+.05,.13,h)); S.M=o
    for i in range(n): S.tocz(m,[(.05,.1),(.05,.16),(.035,.2),(.075,.36),(.035,h-.24),(.055,h-.18),(.055,h-.12)],a+d*L*(i+.5)/n,8)
    if sl:
        for q in(a,b): S.box(m,q-[.13,.13,0],q+[.13,.13,h+.04])
def spir(cx,cy,r0,r1,a0,obr,n=26,k=1): return [(cx+k*(r0+(r1-r0)*t)*math.cos(a0+obr*2*PI*t),cy+(r0+(r1-r0)*t)*math.sin(a0+obr*2*PI*t)) for t in np.linspace(0,1,n)]
def slimak(S,m,sg,x,z0,z1,y=0,gr=.2,sz=.6):
    """woluta boczna lukarny: S-kształt z dwoma ślimakami"""
    t=np.linspace(0,1,14); kr=[(x+sz*(.28+.62*(1-q)**1.6*(1 if q<1 else 1)),z0+.5+(z1-z0-.65)*q) for q in t]
    P=Polygon([(x,z0)]+[(x+sz*.9,z0)]+[(px,pz) for px,pz in kr]+[(x,z1)]).buffer(0).union(Point(x+sz*.72,z0+.27).buffer(.27)).union(Point(x+sz*.3,z1-.16).buffer(.15)).difference(sbox(x-1,z0-1,x,z1+1))
    if sg<0: P=affinity.scale(P,-1,1,origin=(0,0))
    lico(S,m,P,y,gr,True); f=lambda L:[(sg*a,y-.02,b) for a,b in L]
    S.rura(m,f(kr),.04,6); S.rura(m,f(spir(x+sz*.72,z0+.27,.25,.05,.6,1.6)),.032,6); S.rura(m,f(spir(x+sz*.3,z1-.16,.14,.03,-.5,-1.3)),.026,6)
def oko(S,m,cx,z,a,b,y,szk='szyba_ciemna'):
    S.rura(m,[(cx+(a+.03)*math.cos(t),y-.02,z+(b+.03)*math.sin(t)) for t in np.linspace(0,2*PI,25)],.06,6,False); S.arkusz(szk,elipsa(cx,z,a,b),(0,y-.012,0),FX,FZ,detal=True)
def okienko(S,cx,z0,w,h,y,luk_=0,szk='szyba_ciemna',kw=2,wi=3):
    """okno z ciemną szybą (za nim brak wnętrza)"""
    ob=affinity.translate(Polygon(luk(w,z0,z0+h,luk_,10)),cx,0); r=.055; P=[sbox(cx-w/2+r+i*(w-r)/kw,z0+r+j*(h-r)/wi,cx-w/2+(i+1)*(w-r)/kw,z0+(j+1)*(h-r)/wi) for i in range(kw) for j in range(wi)]
    P=unary_union([p.buffer(-.012 if wi>1 else 0) for p in P]).intersection(ob.buffer(-r+.01)); lico(S,'rama',ob.difference(P),y,.07); S.arkusz(szk,ob,(0,y+.04,0),FX,FZ,detal=True)
def kartusz(S,m,c,a,b,y,herb=True):
    x,z=c; S.elips(m,(x,y,z),(a*.72,.1,b*.72),18,8); S.rura(m,[(x+a*.8*math.cos(t),y-.04,z+b*.8*math.sin(t)) for t in np.linspace(0,2*PI,25)],.05*(a+b),6,False)
    for i in range(14):
        t=2*PI*i/14; S.elips(m,(x+a*1.02*math.cos(t),y-.03,z+b*1.02*math.sin(t)),(.17*a*(1+.4*(i%2)),.08,.17*b*(1+.4*(i%2))),7,4)
    if herb:
        S.box(m,(x-.012,y-.115,z-b*.55),(x+.012,y-.07,z+b*.55)); S.box(m,(x-a*.55,y-.115,z-.012),(x+a*.55,y-.07,z+.012))
        for i,j in((-1,1),(1,1),(-1,-1),(1,-1)): S.elips(m,(x+i*a*.28,y-.08,z+j*b*.28),(.11*a,.05,.17*b),7,5); S.elips(m,(x+i*a*.34,y-.085,z+j*b*.42),(.06*a,.04,.07*b),6,4)
def girlanda(S,m,x0,x1,z,zw,y,r=.07):
    for t in np.linspace(0,1,13): S.elips(m,(x0+(x1-x0)*t,y,z-zw*4*t*(1-t)),(r*1.15,r*.8,r*(1+.35*(int(t*12)%2))),7,5)
def profil_l(S,m,xs,prof): 
    """gzyms prosty w układzie lokalnym (lico w -y); prof=[(wysunięcie,z)]"""
    S.profil(m,prof,[(xs[0],0),(xs[1],0)],-1)
# ---------- połacie
def polac(S,pts,mat='lupek',dziury=()):
    P=np.asarray(pts,float); X=P[1]-P[0]; X/=np.linalg.norm(X); n=np.cross(P[1]-P[0],P[2]-P[0]); n/=np.linalg.norm(n)
    if len(P)>3 and max(abs((P-P[0])@n))>.015:
        polac(S,P[[0,1,2]],mat,dziury); polac(S,np.r_[P[:1],P[2:]],mat,dziury); return
    Y=np.cross(n,X); q=np.stack([(P-P[0])@X,(P-P[0])@Y],1); G=Polygon(q).buffer(0)
    for h in dziury:  # dziura w rzucie: prostokąt (u0,v0,u1,v1)
        c=[(h[0],h[1]),(h[2],h[1]),(h[2],h[3]),(h[0],h[3])]; w=[]
        for u,v in c: z=P[0][2]-((u-P[0][0])*n[0]+(v-P[0][1])*n[1])/n[2]; d=np.array([u,v,z])-P[0]; w.append((d@X,d@Y))
        G=G.difference(Polygon(w).buffer(0))
    S.arkusz(mat,G,P[0],X,Y)
def pasy(S,m,A,B,zA,zB,zamk=True):
    """pobocznica między dwoma wielokątami o tej samej liczbie wierzchołków"""
    n=len(A)
    for i in range(n if zamk else n-1): a,b=A[i],A[(i+1)%n]; c,d=B[(i+1)%n],B[i]; S.poly(m,[(a[0],a[1],zA),(b[0],b[1],zA),(c[0],c[1],zB),(d[0],d[1],zB)])
def osmio(cx,cy,r,ry=None,k=.414): ry=ry or r; return np.array([(cx+x*r,cy+y*ry) for x,y in((k,-1),(1,-k),(1,k),(k,1),(-k,1),(-1,k),(-1,-k),(-k,-1))])
def helm(S,cx,cy,r,z0,zb,rb,zt,rod,k=.55,umin=None):
    """dwukondygnacyjny hełm: wklęsły dół, tambur z gzymsem, kopułka z lukarnami, iglica"""
    m='miedz'; f=lambda t:rb+(r-rb)*(1-t)**1.75; n=7; T=np.linspace(0,1,n+1); K=lambda t:k+(.414-k)*t
    def os(r,z,k):
        q=osmio(cx,cy,r,k=k); q[:,0]=np.maximum(q[:,0],umin(z)) if umin else q[:,0]; return q
    S.poly(m,[(x,y,z0) for x,y in os(r,z0,k)[::-1]]); zt_=lambda t:z0+.1+(zb-z0-.1)*t
    for a,b in zip(T,T[1:]): pasy(S,'miedz_luska',os(f(a),zt_(a),K(a)),os(f(b),zt_(b),K(b)),zt_(a),zt_(b))
    pasy(S,m,os(r,z0,k),os(r,z0,k),z0-.03,z0+.1)
    for i in range(8): S.rura(m,[tuple(os(f(t),zt_(t),K(t))[i])+(zt_(t),) for t in T],.045,5)
    G=[(rb,zb),(rb+.05,zb+.02),(rb+.05,zb+.1),(rb-.03,zb+.14),(rb-.03,zb+.3),(rb+.17,zb+.42),(rb+.17,zb+.48),(rb-.02,zb+.52)]
    for (r0,q0),(r1,q1) in zip(G,G[1:]): pasy(S,m,osmio(cx,cy,r0),osmio(cx,cy,r1),q0,q1)
    zk=zb+.52; rk=rb-.02; c=[(rk*math.cos(t)**.8 if t<PI/2-.01 else 0,zk+(zt-zk)*math.sin(t)) for t in np.linspace(0,PI/2*.93,7)]
    for (r0,q0),(r1,q1) in zip(c,c[1:]): pasy(S,'miedz_luska',osmio(cx,cy,r0),osmio(cx,cy,r1),q0,q1)
    for i in range(8): S.rura(m,[tuple(osmio(cx,cy,a)[i])+(q,) for a,q in c],.04,5)
    e=c[-1][0]; S.tocz(m,[(e+.03,c[-1][1]-.04),(e+.05,zt+.02),(.12,zt+.12),(.1,zt+.3),(.2,zt+.4),(.22,zt+.5),(.1,zt+.62),(.05,zt+.75),(.12,zt+.9),(.05,zt+1.02),(.0,zt+1.15)],(cx,cy,0),12)
    if rod: S.rura('zelazo',[(cx,cy,zt+1.1),(cx,cy,zt+1.1+rod)],[.025,.01],5); S.elips(m,(cx,cy,zt+1.1+rod*.45),(.09,.09,.13),8,6)
    for a in(0,PI/2,PI,-PI/2):   # lukarenki
        with naw(S,cx,cy,0,a):
            h=(zt-zk)*.44; y=-rk*.98-.03; w=.27*rk/1.3+.09; pl=affinity.translate(Polygon(luk(2*w,zk+.06,zk+.12+h,w*.95,10)),0,0); lico(S,m,pl,y,rk*.6); S.arkusz('szyba_ciemna',Polygon(luk(2*w-.16,zk+.13,zk+.06+h,w*.8,10)),(0,y-.01,0),FX,FZ,detal=True); S.rura(m,[(x,y,z) for x,z in luk(2*w+.03,zk+.06,zk+.14+h,w*.95,10)[2:]],.045,6); S.elips(m,(0,y,zk+.22+h),.06,6,4)
def lukarna(S,x,y,k,zp=7.08):
    """lukarna z karty il. 36 i zdjęcia z dziedzińca"""
    with naw(S,x,y,0,k):
        kr,bz='tynk_ochra','braz'; z=lambda q:zp+q; H=2.62
        S.box(kr,(-1.62,-.06,z(-.35)),(1.62,.35,z(.42))); S.box('piaskowiec',(-1.66,-.1,z(.42)),(1.66,.35,z(.47)))
        fr=sbox(-1.12,z(.47),1.12,z(H)); ok=sbox(-.43,z(.64),.43,z(2.05)); lico(S,kr,fr.difference(ok),0,.24); okienko(S,0,z(.64),.86,1.41,.1)
        op=ok.buffer(.09,join_style=2).difference(ok); lico(S,kr,op,-.03,.03); S.box(kr,(-.55,-.08,z(.55)),(.55,0,z(.63)))
        S.box('blacha_br',(-1.12,.2,z(-.3)),(1.12,3.6,z(H)),pomin='sdg'); 
        for sg in(-1,1): slimak(S,'piaskowiec',sg,1.12,z(.47),z(2.35))
        S.profil(kr,[(0,z(H-.12)),(.1,z(H)),(.1,z(H+.1)),(0,z(H+.1))],[(-1.12,.6),(-1.12,0),(1.12,0),(1.12,.6)],-1)
        S.profil(bz,[(0,z(H+.1)),(.2,z(H+.12)),(.23,z(H+.2)),(0,z(H+.27))],[(-1.12,.8),(-1.12,0),(1.12,0),(1.12,.8)],-1)
        lu=Polygon([(-1.0,z(H+.2)),(1.0,z(H+.2)),(.78,z(H+.42))]+[(.66*math.cos(t),z(H+.42)+.72*math.sin(t)) for t in np.linspace(0,PI,17)]+[(-.78,z(H+.42))]); lico(S,kr,lu.buffer(0),0,.3,True)
        S.rura(bz,[(1.02,-.03,z(H+.25)),(.8,-.05,z(H+.42))]+[(.72*math.cos(t),-.05,z(H+.42)+.78*math.sin(t)) for t in np.linspace(.12,PI-.12,15)]+[(-.8,-.05,z(H+.42)),(-1.02,-.03,z(H+.25))],.1,7)
        oko(S,bz,0,z(H+.6),.2,.2,0)
        for sg in(-1,1): obelisk(S,bz,(sg*1.05,.12,z(H+.22)),.85)
        wazon(S,bz,(0,.05,z(H+1.2)),.62)
        # daszek
        zr=z(H+.95); ze=z(H+.12)
        for sg in(-1,1): S.poly('lupek',[(0,.1,zr),(0,5,zr),(sg*1.3,5,ze),(sg*1.3,.1,ze)][::-sg],wzdl=(0,0,1))
def wole_oko(S,x,y,k,w,h,zb,gl,nach,wn=False,rama='tynk_kremowy',wyp=.35):
    """wole oko: miękko uniesiona połać nad półkolistym oknem; y = głębokość lica"""
    with naw(S,x,y,0,k):
        n=22; X=np.linspace(-1,1,n+1); W=w/2*(3. if wn else 2.3); H=h+(.22 if wn else .14); f=lambda t:H*(np.cos(np.clip(abs(t),0,1)*PI/2)**2.2)
        G=[]
        for q in np.linspace(0,1,6): G.append([(W*t*(1-.75*q*f(t)/H),-.12+gl*q*(.05+.95*f(t)/H),0) for t in X])
        G=np.array(G); z0=zb
        for i,q in enumerate(np.linspace(0,1,6)):
            for j,t in enumerate(X): yy=G[i,j,1]; G[i,j,2]=max(z0+f(t)*(1-q)+(z0+(yy)*nach)*q-z0*q+.02,z0+yy*nach+.02)
        S.siec('lupek',G,odwr=True); ob=Polygon([(-w/2,zb)]+[(w/2,zb)]+[(w/2*math.cos(t),zb+h*math.sin(t)) for t in np.linspace(0,PI,17)][1:-1]).buffer(0)
        cz=Polygon([(-W,zb-.3)]+[(W,zb-.3)]+[(W*t,zb+f(t)) for t in X[::-1]]).buffer(0); lico(S,rama,cz.difference(ob),0,.1)
        S.rura('rama',[(w/2*math.cos(t),.03,zb+.01+h*math.sin(t)) for t in np.linspace(0,PI,17)],.04,5); S.rura('rama',[(-w/2,.03,zb+.03),(w/2,.03,zb+.03)],.04,5); S.rura('rama',[(0,.03,zb),(0,.03,zb+h)],.028,5)
        S.arkusz('szklo_okno' if wn else 'szyba_ciemna',ob,(0,.04,0),FX,FZ,detal=True)
def komin(S,u0,v0,u1,v1,z0=11.2,zt=14.68):
    S.box('cegla',(u0,v0,z0),(u1,v1,zt),pomin='d',detal=False,wzdl=(0,0,1))
    for d,a,b in((.07,.0,.1),(.13,.1,.22),(.08,.22,.3)): S.box('cegla',(u0-d,v0-d,zt-.35+a),(u1+d,v1+d,zt-.35+b),wzdl=(0,0,1))
    S.box('blacha',(u0-.12,v0-.12,z0+.9),(u1+.12,v1+.12,z0+1.25),pomin='dg')
    for ax,(p,q) in enumerate(((u0,u1),(v0,v1))):
        n=max(2,int(round((q-p)/.42))); g=(q-p+.16)/(2*n-1)
        for i in range(n):
            a=p-.08+2*i*g
            for s in(0,1):
                if ax==0: w=(v0-.08,v0+.12) if s==0 else (v1-.12,v1+.08); S.box('cegla',(a,w[0],zt-.06),(a+g,w[1],zt+.26),pomin='d',wzdl=(0,0,1)); S.box('piaskowiec',(a-.02,w[0]-.02,zt+.26),(a+g+.02,w[1]+.02,zt+.31))
                elif 0<i<n-1: w=(u0-.08,u0+.12) if s==0 else (u1-.12,u1+.08); S.box('cegla',(w[0],a,zt-.06),(w[1],a+g,zt+.26),pomin='d',wzdl=(0,0,1)); S.box('piaskowiec',(w[0]-.02,a-.02,zt+.26),(w[1]+.02,a+g+.02,zt+.31))
    S.box('czarne_tw',(u0+.12,v0+.12,zt-.04),(u1-.12,v1-.12,zt-.02),pomin='snwed')
def szczyt(S,cx,v):
    P=[(5.75,6.45),(5.75,7.45),(5.6,7.9),(5.1,8.5),(4.3,8.85),(3.5,9.4),(2.9,10.1),(2.35,11.1),(1.95,12.1),(1.9,12.3),(1.35,12.35),(1.2,12.7),(.8,13.1),(.62,13.35)]+[(.6*math.cos(t),13.45+.6*math.sin(t)) for t in np.linspace(0,PI/2,8)]
    C=Polygon(P+[(-x,z) for x,z in P[::-1]]).buffer(0); E=[(-2.3,8.95,.65,.42),(2.3,8.95,.65,.42),(0,11.25,.62,.4)]
    with naw(S,cx,v,0,'N'):
        G=C
        for e in E: G=G.difference(elipsa(*e))
        S.wyciag('tynk_bialy',G,(0,0,0),FX,FZ,.42,detal=False,tyl=True)
        for e in E: oko(S,'piaskowiec',e[0],e[1],e[2],e[3],.08); S.rura('tynk_bialy',[(e[0]+(e[2]+.1)*math.cos(t),-.02,e[1]+(e[3]+.1)*math.sin(t)) for t in np.linspace(0,2*PI,25)],.07,6,False)
        b=lambda x0,z0,x1,z1:S.box('tynk_bialy',(x0,-.045,z0),(x1,0,z1),pomin='n')
        b(-2.75,10.05,2.75,10.23); b(-1.95,12.1,1.95,12.26); b(-1.25,6.95,-1.05,10.05); b(1.05,6.95,1.25,10.05); b(-1.8,10.23,-1.62,12.1); b(1.62,10.23,1.8,12.1)
        for sg in(-1,1): S.rura('piaskowiec',[(sg*x,.2,z+.04) for x,z in P],.1,6); S.box('piaskowiec',(sg*5.15-.2,0,8.35),(sg*5.15+.2,.42,8.75)); obelisk(S,'braz',(sg*5.15,.2,8.75),1.35); obelisk(S,'braz',(sg*1.72,.2,12.35),.95)
        S.box('braz',(-.36,-.03,14.0),(.36,.45,14.14)); wazon(S,'braz',(0,.2,14.12),.85); S.rura('braz',[(.72*math.cos(t),-.02,13.45+.7*math.sin(t)) for t in np.linspace(.3,PI-.3,12)],.07,6)
        S.elips('piaskowiec',(0,-.03,8.95),(.26,.08,.33),12,8)
def zakres(path,cut):
    """dzieli łamaną, usuwając odcinki w promieniu od punktów"""
    out=[]; cur=[]
    L=LineString(path)
    for x,y,r in cut: L=L.difference(Point(x,y).buffer(r))
    return [np.asarray(g.coords) for g in (L.geoms if hasattr(L,'geoms') else [L]) if g.length>.05]
def sciezki():
    O=[tuple(map(float,p)) for p in OBRYS]; i=next(k for k,p in enumerate(O) if abs(p[0]-9.75)<.01 and abs(p[1]-.25)<.01); O=O[i:]+O[:i]; j=next(k for k,p in enumerate(O) if abs(p[0]-7.9)<.01 and abs(p[1]-7.72)<.01); return O[:j+1]
def detal_elewacji(S):
    dol=S.push(Tr(0,0,DZ)); P=sciezki(); ciecia=[(OP,12.1,1.45),(AP[0],15.95,1.02),(12.2,OR,1.4)]
    for q in zakres(P,ciecia):
        S.profil('piaskowiec',[(0,3.16),(.05,3.2),(.05,3.5),(.12,3.54),(.12,3.58),(0,3.58)],q,-1); S.profil('braz',[(0,3.575),(.16,3.58),(.17,3.63),(0,3.7)],q,-1)
        for a,b in zip(q[:-1],q[1:]):
            L=np.linalg.norm(b-a); n=int(L/.3)
            if n<1: continue
            d=(b-a)/L; nn=np.array([d[1],-d[0]]); V=[]
            for i in range(n):
                c=a+d*(L*(i+.5)/n); w=L/n/2*.92; e=lambda s,z,o:np.r_[c+d*s+nn*o,z]
                A=[e(-w,3.24,.052),e(w,3.24,.052),e(w,3.46,.052),e(-w,3.46,.052)]; T=e(0,3.35,.1)
                for k in range(4): V+=[A[k],A[(k+1)%4],T]
                for s in(-.5,.5): 
                    x0,x1=s*w*2*.5-.035,s*w*2*.5+.035; f=[e(x0,3.495,.095),e(x1,3.495,.095),e(x1,3.55,.095),e(x0,3.55,.095)]; V+=[f[0],f[1],f[2],f[0],f[2],f[3]]
            V=np.array(V); S._add(S.V,'piaskowiec',(S.t(V),V[:,[0,2]]+V[:,[1,1]]))
    S.profil('kamien_wieza',[(0,-.3),(.12,-.3),(.12,.7),(0,.85)],[(9.75,.3),(4.6,.3),(4.6,5.5),(7.9,5.5)][::-1],1)
    for q in zakres(P,[(OP,12.1,1.45),(24.76,.25,1.4),(AP[0],14.0,2.63),(10.38,14.36,1.0),(40.4,25.91,1.0),(12.1,OR,1.35),(20,0,2.4)]): S.profil('cokol',[(0,-.4),(.06,-.4),(.06,.82),(0,.88)],q,-1)   # cokół lekko wysunięty
    S.M=dol
    # gzyms główny
    Pg=LineString(P).difference(sbox(-1,12.2,10.6,36).union(sbox(-1,7.6,8,36)))   # zdjęcie 2019: prawe skrzydło nie ma gzymsu, tynk dochodzi do rynny
    for q in (z for g_ in (Pg.geoms if hasattr(Pg,'geoms') else [Pg]) for z in zakres(np.asarray(g_.coords),[(AP[0],14.0,2.95),(11.4,OR,2.45)])): S.profil('piaskowiec',[(0,5.95),(.04,5.98),(.04,6.12),(.12,6.19),(.12,6.26),(.22,6.34),(.24,6.41),(0,6.43)],q,-1)
    # rynny i rury spustowe (brązowe)
    r='braz'
    for a,b in(((12.6,-.27),(17.5,-.27)),((22.45,-.27),(52.17,-.27)),((52.17,-.27),(52.17,34.7)),((39.93,34.7),(39.93,13.07)),((39.93,13.07),(24.2,13.07)),((18.1,13.07),(11.16,13.07)),((11.16,13.07),(11.16,23.7)),((11.16,28.45),(11.16,34.5)),((-.26,34.5),(-.26,8)),((-.26,7.18),(7.8,7.18))): S.rura(r,[a+(6.44,),b+(6.4,)],.075,7)
    for x,y,dx,dy in((10.38,12.4,.12,0),(40.22,12.1,0,.12),(16.9,12.1,0,.12),(40.4,34.2,-.12,0),(51.58,.6,.12,0),(51.58,18.9,.12,0),(51.58,34.4,.12,0),(17.3,.25,0,-.12),(26.2,.25,0,-.12),(42.3,.25,0,-.12),(0,33.8,-.12,0),(0,18.6,-.12,0),(10.38,23.6,.12,0),(10.38,28.7,.12,0),(10.38,34.3,.12,0),(4.5,7.72,0,-.12)):
        S.rura(r,[(x+dx*4,y+dy*4,6.38),(x+dx*2.6,y+dy*2.6,6.15),(x+dx,y+dy,5.9),(x+dx,y+dy,3.47),(x+dx*1.9,y+dy*1.9,3.27),(x+dx*1.9,y+dy*1.9,2.87),(x+dx,y+dy,2.67),(x+dx,y+dy,.05)],.05,7)
        for z in(1.2,2.6,4.6,5.8): S.tocz(r,[(.062,z),(.062,z+.04)],(x+dx,y+dy,0),7)
def portyk(S):
    m='piaskowiec'
    with naw(S,OP,13.3,0,'N'):
        w=1.4
        S.profil(m,[(0,2.98),(.05,3.0),(.05,3.14),(.1,3.18),(.1,3.36),(.24,3.46),(.26,3.55),(0,3.57)],[(-w,1.15),(-w,0),(w,0),(w,1.15)],-1)
        S.arkusz(m,sbox(-w-.2,-1.15,w+.2,.2),(0,0,3.57),(1,0,0),(0,-1,0) if 0 else (0,1,0),detal=True) if 0 else S.box(m,(-w-.2,-.2,3.5),(w+.2,1.15,3.6),pomin='d')
        # łuk wejściowy i kolumny
        S.rura(m,[(x,-.03,z) for x,z in luk(1.78,.35,3.2-.02,.38,12)[2:]],.07,6); S.box(m,(-.14,-.16,2.93),(.14,0,3.3))
        for sg in(-1,1):
            x=sg*1.09; S.box('piaskowiec',(x-.27,-.55,-.1),(x+.27,-.02,.62)); S.box(m,(x-.24,-.52,.62),(x+.24,-.04,.72)); n=20
            S.tocz(m,[(.225,.72),(.24,.77),(.205,.83),(.2,.9)],(x,-.28,0),n); A=np.arange(40)*2*PI/40; G=[[((R-.012*(i%2))*math.cos(t),(R-.012*(i%2))*math.sin(t),z) for i,t in enumerate(A)] for R,z in((.195,.9),(.195,1.6),(.185,2.2),(.168,2.72))]; S.siec(m,np.array(G)+[x,-.28,0],zamk_j=True,odwr=True)
            S.tocz(m,[(.168,2.72),(.2,2.75),(.17,2.79),(.18,2.84),(.23,2.9)],(x,-.28,0),n); S.box(m,(x-.25,-.53,2.9),(x+.25,-.03,3.0)); S.profil(m,[(0,2.98),(.05,3.0),(.05,3.14),(.1,3.18),(.1,3.36),(.24,3.46),(.26,3.55),(0,3.57)],[(x-.22,0),(x-.22,-.48),(x+.22,-.48),(x+.22,0)],-1); S.box(m,(x-.3,-.56,3.5),(x+.3,0,3.6),pomin='d')
            S.box(m,(x-.2,-.42,3.6),(x+.2,-.02,4.42)); S.box(m,(x-.24,-.46,4.42),(x+.24,.02,4.5)); wazon(S,'braz' if 0 else m,(x,-.22,4.5),.42)
            o=S.push(np.eye(4)); S.M=o
            tralki(S,m,(sg*1.33,.05,3.6),(sg*1.33,1.0,3.6),.8,sl=False)
            # wolutowe skrzydła przyczółka
            kr=[(sg*(1.12-.95*t),-.22,3.72+.75*math.sin(t*PI/2)**1.4) for t in np.linspace(0,1,12)]; S.rura(m,kr,.095,8); S.rura(m,[(a,b-.05,c-.13) for a,b,c in kr],.05,6); S.rura(m,[(sg*.17-sg*(.16-.14*t)*math.cos(t*9),-.27,4.36+(.15-.13*t)*math.sin(t*9)) for t in np.linspace(0,1,18)],.04,6)
        tym=Polygon([(-1.1,3.6),(1.1,3.6)]+[(1.12-.95*t,3.72+.72*math.sin(t*PI/2)**1.4) for t in np.linspace(0,1,10)]+[(-1.12+.95*t,3.72+.72*math.sin(t*PI/2)**1.4) for t in np.linspace(1,0,10)]).buffer(0); lico(S,m,tym,-.15,.2,True)
        for t in np.linspace(.15,PI-.15,9): S.rura(m,[(0,-.25,3.78),(.2*math.cos(t),-.29,3.78+.24*math.sin(t)),(.36*math.cos(t),-.2,3.78+.44*math.sin(t))],[.02,.045,.05],6)
        S.elips(m,(0,-.27,3.76),(.12,.09,.09),8,6); girlanda(S,m,-.85,-.35,3.95,.12,-.2,.05); girlanda(S,m,.35,.85,3.95,.12,-.2,.05); wazon(S,m,(0,-.2,4.45),.42)
        S.koliduje=True; S.box('granit',(-1.1,-.85,-.2),(1.1,.02,.345)); S.box('granit',(-1.35,-1.2,-.2),(1.35,-.85,.335)); S.koliduje=False
def wiezyczka(S):
    m='piaskowiec'; O=[tuple(map(float,p)) for p in OBRYS if 18.4<p[0]<23.8 and p[1]>12.05]; O=sorted(O,key=lambda p:math.atan2(p[1]-12,p[0]-AP[0]))  # od wschodu do zachodu
    S.profil(m,[(0,6.35),(.05,6.4),(.05,6.55),(0,6.58),(0,6.95),(.0,7.0),(.08,7.05),(.1,7.16),(.22,7.26),(.3,7.4),(.32,7.5),(0,7.52)],O,-1)
    for (x,y),(d) in zip(O[1:-1],range(9)):    # boniowane naroża
        i=O.index((x,y)); a,b=np.array(O[i-1])-[x,y],np.array(O[i+1])-[x,y]; la,lb=np.linalg.norm(a),np.linalg.norm(b); a/=la; b/=lb
        if a[1]*b[0]-a[0]*b[1]<=0: continue   # naroże wklęsłe
        na,nb=np.array([-a[1],a[0]]),np.array([b[1],-b[0]])
        for j in range(16):
            z=.92+j*.335; L=.52 if j%2 else .3; e=.03; La,Lb=(min(L,l_-.01,.24 if abs(d_[1])<.01 and y>15.9 else 9) for l_,d_ in((la,a),(lb,b)));   # na licu z wielkim oknem ciosy kończą się przed ościeżem
            q=[np.array([x,y])+a*La,np.array([x,y])+a*La+na*e,np.array([x,y])+(na+nb)/(1+na@nb)*e,np.array([x,y])+b*Lb+nb*e,np.array([x,y])+b*Lb]
            if z+.32>6.4 : break
            if 2.93<z+.16<3.4: continue
            g=shapely.geometry.polygon.orient(Polygon(q)); S.wyciag(m,g,(0,0,z+.32),(1,0,0),(0,1,0),.32,tyl=False)
    helm(S,AP[0],AP[1],3.05,7.6,10.3,1.35,12.35,2.3)
    with naw(S,AP[0],15.95,0,'N'):
        # okno klatki: obramienie i łuk
        w=1.05; S.rura(m,[(x,-.05,z) for x,z in luk(2.16,2.7,6.28,.5,14)],.09,7); S.box(m,(-1.3,-.2,2.58),(1.3,0,2.76)); S.box(m,(-1.2,-.12,2.42),(1.2,0,2.58)); S.elips(m,(0,-.1,6.4),(.16,.12,.24),9,6)
        for sg in(-1,1): S.box(m,(sg*1.16-.12,-.06,2.76),(sg*1.16+.12,0,5.75)); S.elips(m,(sg*1.16,-.08,5.8),(.15,.08,.12),8,5)
        # przyczółek z kartuszem herbowym (il. 19)
        T=Polygon([(-1.35,6.75),(1.35,6.75),(1.35,7.5),(1.02,7.55)]+[(1.0*math.cos(t),7.95+1.12*math.sin(t)) for t in np.linspace(0,PI,21)]+[(-1.02,7.55),(-1.35,7.5)]).buffer(0); lico(S,m,T,-.12,.55,True)
        S.rura(m,[(1.04*math.cos(t),-.17,7.95+1.16*math.sin(t)) for t in np.linspace(-.25,PI+.25,23)],.11,8); S.rura(m,[(.88*math.cos(t),-.16,7.95+1.0*math.sin(t)) for t in np.linspace(-.2,PI+.2,23)],.045,6)
        kartusz(S,m,(0,7.85),.52,.62,-.17); girlanda(S,m,-.75,.75,7.35,.42,-.2,.1); S.elips(m,(0,-.24,9.05),(.2,.14,.2),9,6)
        for sg in(-1,1): S.box(m,(sg*1.2-.17,-.2,6.75),(sg*1.2+.17,.1,7.6)); S.profil(m,[(0,7.5),(.1,7.58),(.12,7.68),(0,7.7)],[(sg*1.2-.17,.1),(sg*1.2-.17,-.2),(sg*1.2+.17,-.2),(sg*1.2+.17,.1)],-1); S.box(m,(sg*1.2-.17,-.2,7.6),(sg*1.2+.17,.1,7.7)); wazon(S,m,(sg*1.2,-.05,7.7),.55); S.rura(m,[(sg*.95+sg*.13*(1-t)*math.cos(t*8),-.18,7.5+.13*(1-t)*math.sin(t*8)) for t in np.linspace(0,.9,16)],.04,6)
        wazon(S,m,(0,-.02,9.2),.72)
        with niz(S): S.box('szyba_ciemna',(-.16,-.02,.45),(.16,.0,.95)); S.box('niebieskie_tw',(-.09,-.015,2.05),(.09,0,2.2))
    # latarnia (il. w karcie): kuty wysięgnik na ścianie NE
    a=np.array([23.7,14.0]); b=np.array([22.34,15.6]); c=(a+b)/2; ang=math.atan2(*( (b-a)[::-1]))
    with naw(S,c[0],c[1],DZ,ang):
        z='zelazo'; S.rura(z,[(0,0,3.05),(0,-.02,3.95)],.02,6); S.rura(z,[(0,0,3.8),(0,-.3,3.95),(0,-.6,3.75)],.018,6); S.rura(z,[(0,-.02,3.2),(0,-.2,3.35),(0,-.25,3.6),(0,-.45,3.78)],.014,6); S.rura(z,[(0,-.3+.12*(1-t)*math.cos(t*9),3.72+.12*(1-t)*math.sin(t*9)) for t in np.linspace(0,.9,16)],.011,5); S.rura(z,[(0,-.6,3.75),(0,-.6,3.45)],.01,5)
        S.tocz(z,[(.0,3.5),(.05,3.42),(.04,3.36),(.1,3.3),(.26,3.18),(.27,3.14)],(0,-.6,0),6); S.tocz('szklo',[(.14,2.68),(.235,3.14)],(0,-.6,0),6); S.tocz(z,[(.0,2.56),(.08,2.6),(.15,2.65),(.15,2.69),(.0,2.69)],(0,-.6,0),6); S.tocz('lampa',[(.0,2.8),(.045,2.83),(.045,2.95),(0,3.0)],(0,-.6,0),8)
        for t in np.arange(6)*PI/3: S.rura(z,[(.14*math.cos(t),-.6+.14*math.sin(t),2.68),(.235*math.cos(t),-.6+.235*math.sin(t),3.14)],.01,4)
def ryzalit(S):
    m='piaskowiec'; O=[tuple(map(float,p)) for p in OBRYS if p[0]>10.3 and p[0]<12.2 and 23.7<p[1]<28.35]; O=sorted(O,key=lambda p:p[1])
    S.profil(m,[(0,6.5),(.05,6.55),(.05,6.9),(.1,7.0),(.24,7.12),(.28,7.24),(0,7.28)],O,-1); S.wyciag(m,Polygon(O+[(9.6,28.29),(9.6,23.81)]),(0,0,7.27),(1,0,0),(0,1,0),.5)
    with niz(S): S.profil(m,[(0,3.3),(.06,3.34),(.06,3.55),(.14,3.6),(.16,3.7),(0,3.75)],O,-1)
    helm(S,10.15,OR+.12,2.75,6.95,8.75,1.05,11.0,0,umin=lambda z:10.75-(RX+(z-RZ)/RS))   # hełm kończy się tuż pod połacią, nie wchodzi na poddasze
    with naw(S,12.1,OR,DZ,'E'):
        # portal
        for sg in(-1,1): S.box(m,(sg*1.05-.13,-.09,.35),(sg*1.05+.13,0,3.05)); S.elips(m,(sg*1.2,-.06,3.3),(.13,.1,.22),8,6); S.box(m,(sg*1.1-.2,-.12,-.1),(sg*1.1+.2,0,.6))
        S.box(m,(-1.2,-.1,3.05),(1.2,0,3.2)); kartusz(S,m,(0,3.32),.26,.2,-.08,False); S.koliduje=True; S.box('granit',(-1.15,-.75,-.2),(1.15,0,.34)); S.koliduje=False; girlanda(S,m,-.75,-.25,3.4,.1,-.06,.05); girlanda(S,m,.25,.75,3.4,.1,-.06,.05)
        # okno piętra w bogatym obramieniu z łukowym nadprożem i kartuszem
        op=sbox(-.93,4.4,.93,6.1).difference(sbox(-.72,4.42,.72,6.0)); lico(S,m,op,-.09,.09); S.box(m,(-1.1,-.22,4.22),(1.1,0,4.42)); girlanda(S,m,-.7,.7,4.2,.2,-.08,.08)
        S.rura(m,[(.92*math.cos(t),-.08,6.08+.72*math.sin(t)) for t in np.linspace(0,PI,17)],.08,7); kartusz(S,m,(0,6.38),.26,.24,-.06,False)
        for sg in(-1,1): S.box(m,(sg*1.12-.1,-.12,4.4),(sg*1.12+.1,0,6.5)); S.rura(m,[(sg*1.12,-.13,6.4),(sg*1.12,-.2,6.25),(sg*1.12,-.12,6.05)],.07,6)
    with naw(S,12.1,OR,0,'E'):
        # przyczółek wolutowy z wazonami
        T=Polygon([(-1.33,7.2),(1.33,7.2),(1.3,7.35),(.95,7.5),(.6,7.85),(.35,8.25),(.2,8.42),(-.2,8.42),(-.35,8.25),(-.6,7.85),(-.95,7.5),(-1.3,7.35)]); lico(S,m,T,-.02,.35,True)
        for sg in(-1,1): S.rura(m,[(sg*x,-.05,z) for x,z in((1.33,7.33),(.97,7.5),(.62,7.85),(.38,8.25),(.2,8.45),(0,8.5))],.09,7); wazon(S,m,(sg*1.25,.1,7.35),.5)
        kartusz(S,m,(0,7.75),.24,.24,-.05,False); wazon(S,m,(0,.1,8.5),.6)
def portale(S):
    m='piaskowiec'
    # E6: łukowy portal przy narożu (il. 17 i zdjęcie)
    with naw(S,10.38,14.36,0,'E'):
        f=luk(1.27,.35,2.8,.3,12); g=luk(1.75,.35,3.02,.36,12); lico(S,m,Polygon(g).difference(Polygon(f)).intersection(sbox(-9,.05,9,9)),-.1,.1); S.rura(m,[(x,-.1,z) for x,z in luk(1.62,.35,2.97,.35,12)[2:]],.05,6); S.box(m,(-.9,-.12,-.1),(-.62,0,.5)); S.box(m,(.62,-.12,-.1),(.9,0,.5))
        for sg in(-1,1): S.rura(m,[(sg*x,-.12,z) for x,z in((.98,2.72),(.9,2.85),(.6,3.02),(.3,3.12),(.16,3.2))],.055,6); S.rura(m,[(sg*.12+sg*.1*(1-t)*math.cos(t*9),-.14,3.18+.1*(1-t)*math.sin(t*9)) for t in np.linspace(0,.9,14)],.03,5)
        S.koliduje=True; S.box('granit',(-1.0,-.45,-.2),(1.0,0,.34)); S.koliduje=False
    # E7: pilastry i płycinowe drzwi (il. 38)
    with naw(S,40.4,25.91,0,'W'):
        for sg in(-1,1): S.box(m,(sg*.98-.17,-.1,-.1),(sg*.98+.17,0,2.98)); S.box(m,(sg*.98-.2,-.13,-.1),(sg*.98+.2,0,.45)); S.box(m,(sg*.98-.2,-.14,2.92),(sg*.98+.2,0,3.08))
        S.box(m,(-1.2,-.13,3.0),(1.2,0,3.15)); S.koliduje=True; S.box('granit',(-1.1,-.5,-.2),(1.1,0,.34)); S.koliduje=False
    # E3: boczne drzwi wieżyczki
    with naw(S,18.55,13.25,0,'W'): S.rura(m,[(x,-.03,z) for x,z in luk(1.12,.35,2.76,.33,12)],.06,6); S.koliduje=True; S.box('granit',(-.65,-.4,-.2),(.65,0,.34)); S.koliduje=False
    # E1: portal ogrodowy 1891 (il. 25-26)
    with naw(S,24.76,.25,0,'S'):
        lico(S,m,sbox(-1.55,.3,1.55,4.05).difference(sbox(-.775,.35,.775,2.9)),-.08,.08)
        for sg in(-1,1):
            x=sg*1.22; S.box(m,(x-.3,-.62,-.1),(x+.3,-.05,1.0)); S.box(m,(x-.33,-.65,.95),(x+.33,-.05,1.06)); S.tocz(m,[(.21,1.06),(.22,1.12),(.18,1.18),(.18,2.0),(.155,2.95),(.2,3.0),(.17,3.06),(.24,3.16)],(x,-.35,0),20); S.box(m,(x-.27,-.62,3.16),(x+.27,-.05,3.3)); S.box(m,(x-.3,-.65,3.3),(x+.3,-.05,3.75)); S.box(m,(x-.36,-.71,3.75),(x+.36,-.02,3.88)); S.tocz(m,[(.12,3.88),(.08,3.98),(.2,4.12),(.23,4.26),(.2,4.4),(.0,4.5)],(x,-.35,0),12)
        S.rura(m,[(.92*math.cos(t),-.12,3.0+.72*math.sin(t)) for t in np.linspace(0,PI,17)],.09,7); kartusz(S,m,(0,3.28),.2,.24,-.1,False)
        for sg in(-1,1): girlanda(S,m,sg*.28,sg*.8,3.15,-.05,-.1,.07)
        S.box(m,(-.85,-.14,2.9),(.85,0,3.02)); S.box(m,(-1.5,-.2,3.75),(1.5,0,3.86)); S.rura(m,[(sg*x,-.22,z) for sg,x,z in[(-1,1.0,3.95),(-1,.75,4.15),(-1,.45,4.42),(-1,.2,4.5),(1,0,4.52),(1,.2,4.5),(1,.45,4.42),(1,.75,4.15),(1,1.0,3.95)]],.1,7); lico(S,m,Polygon([(-1,3.86),(1,3.86),(.75,4.12),(.45,4.4),(-.45,4.4),(-.75,4.12)]),-.12,.12); S.elips(m,(0,-.25,4.6),(.2,.12,.18),9,6)
        S.koliduje=True
        for i in range(2): S.box('granit',(-1.7+i*.0,-1.5+i*.45,-.3),(1.7,-.02,.02+i*.165))
        S.koliduje=False
def okna_piętra(S): pass
def okno_potrojne(S):
    m='piaskowiec'
    with naw(S,30.22,12.1,0,'N'):   # il. 15
        op=sbox(-1.1,4.38,1.1,6.15).difference(sbox(-.9,4.42,.9,6.0)); lico(S,m,op,-.07,.07)
        S.rura(m,[(x,-.1,z) for x,z in((-1.18,6.12),(-1.05,6.2),(-.6,6.22),(-.3,6.36),(0,6.42),(.3,6.36),(.6,6.22),(1.05,6.2),(1.18,6.12))],.06,6); kartusz(S,m,(0,6.28),.2,.17,-.09,False)
        for x in(-.31,.31): S.box(m,(x-.065,-.05,4.42),(x+.065,.12,6.0))
        S.box(m,(-1.2,-.2,4.3),(1.2,0,4.42)); S.box(m,(-1.12,-.16,3.72),(1.12,0,3.8)); 
        for x in np.linspace(-1.0,1.0,9): S.tocz(m,[(.05,3.8),(.03,3.87),(.07,4.02),(.03,4.2),(.05,4.3)],(x,-.1,0),7)
        S.box(m,(-.24,-.17,3.78),(.24,-.02,4.3)); kartusz(S,m,(0,4.05),.17,.18,-.17,False); S.box(m,(-1.14,-.05,3.78),(1.14,0,4.3))
def belweder(S):
    m,k='tynk_kremowy','piaskowiec'; u0,u1,v0,v1=48.25,51.7,.13,4.1; z0,z1=6.4,10.1
    S.box('blacha_br',(u0,v0+.1,z0),(u1-.1,v1,z1),pomin='sed'); 
    for (x,y,kk,w) in(((u0+u1)/2,v0,'S',u1-u0),(u1,(v0+v1)/2,'E',v1-v0)):
        with naw(S,x,y,0,kk):
            h=w/2; ok=[-.72,.72]; G=sbox(-h,z0,h,z1).difference(unary_union([sbox(c-.45,7.45,c+.45,8.95) for c in ok])); lico(S,m,G,0,.2)
            for c in ok: okienko(S,c,7.45,.9,1.5,.1); S.box(k,(c-.55,-.08,7.36),(c+.55,0,7.45)); lico(S,m,sbox(c-.55,7.45,c+.55,9.05).difference(sbox(c-.45,7.45,c+.45,8.95)),-.03,.03); S.box(k,(c-.5,-.06,6.98),(c+.5,0,7.2))
            S.profil(k,[(0,z1-.1),(.1,z1),(.18,z1+.1),(0,z1+.14)],[(-h,0),(h,0)],-1)
            if 1: pass
    for (x,y,kk) in(((u0+u1)/2,v0,'S'),(u1,(v0+v1)/2,'E'),((u0+u1)/2,v1,'N'),(u0,(v0+v1)/2,'W')):
        with naw(S,x,y,0,kk):
            T=Polygon([(-.95,z1+.1),(.95,z1+.1),(.95,z1+1.35),(-.95,z1+1.35)]); lico(S,m,T,0,.2,True); lico(S,m,Polygon([(-1.05,z1+1.4),(1.05,z1+1.4),(0,z1+2.2)]),-.03,.25,True)
            for q in(-1,1): S.rura('braz',[(q*1.15,-.05,z1+1.4),(0,-.05,z1+2.27)],.07,6); slimak(S,k,q,.95,z1+.1,z1+1.3,sz=.42)
            S.box('braz',(-1.12,-.1,z1+1.32),(1.12,.2,z1+1.42)); oko(S,'braz',0,z1+.72,.36,.36,0); wazon(S,'braz',(0,.1,z1+2.25),.5)
    for x,y in((u0+.12,v0+.12),(u1-.12,v0+.12),(u1-.12,v1-.12)): S.box(m,(x-.17,y-.17,z1),(x+.17,y+.17,z1+1.7)); S.box('braz',(x-.22,y-.22,z1+1.7),(x+.22,y+.22,z1+1.8)); wazon(S,'braz',(x,y,z1+1.8),.6)
    c=((u0+u1)/2,(v0+v1)/2,z1+2.15); 
    for a,b in(((u0,v0),(u1,v0)),((u1,v0),(u1,v1)),((u1,v1),(u0,v1)),((u0,v1),(u0,v0))): S.poly('miedz',[a+(z1+1.0,),b+(z1+1.0,),c])
def wykusz(S):
    """trzecia kondygnacja wykuszu ogrodowego: ryglowa, hełm dzwonowy (il. 24, 30-33)"""
    d='drewno_belki'; O=[(22.13,.25),(22.13,-.6),(22.0,-.95),(21.75,-1.25),(21.55,-1.68),(18.4,-1.68),(18.2,-1.25),(17.95,-.95),(17.8,-.6),(17.8,.25)][::-1]
    S.profil('piaskowiec',[(0,6.2),(.05,6.25),(.05,6.4),(.0,6.45)],O,-1); S.profil('piaskowiec',[(0,3.3+DZ),(.1,3.36+DZ),(.14,3.5+DZ),(.2,3.55+DZ),(.2,3.62+DZ),(0,3.68+DZ)],O,-1)
    x0,x1,y0,y1=17.5,22.45,-1.95,2.6; z0,z1=6.5,8.3; S.wyciag(d,sbox(x0,y0,x1,.25).difference(Polygon(O)),(0,0,z0+.02),(1,0,0),(0,1,0),.27,tyl=True); S.box(d,(x0,.0,z0+.09),(x1,y1,z0+.1)); S.box('tynk_szary',(x0+.1,y0+.1,z0+.09),(x1-.1,y1,z1),pomin='dg')
    for kk,X,Y,w in(('S',(x0+x1)/2,y0,x1-x0),('E',x1,(y0+y1)/2,y1-y0),('W',x0,(y0+y1)/2,y1-y0)):
        with naw(S,X,Y,0,kk):
            n=4 if kk=='S' else 3; g=w/n
            for z,h in((z0+.09,.05),(z0+.62,.12),(z1-.14,.16)): S.box(d,(-w/2,-.02,z),(w/2,.12,z+h))
            S.box(d,((-w/2 if kk!='W' else Y-.25),-.02,z0),((w/2 if kk!='E' else .25-Y),.12,z0+.09))
            for i in range(n+1):
                x=-w/2+i*g; x=min(max(x,-w/2+.08),w/2-.08); S.box(d,(x-.08,-.03,z0+.09),(x+.08,.12,z1)); (kk=='S' or (Y+x if kk=='E' else Y-x)<.1) and S.rura(d,[(x,.0,z0-.55),(x,-.0,z0-.3),(x,-.04,z0-.02)],[.05,.09,.1],4)
            for i in range(n):
                a=-w/2+i*g+.08; b=a+g-.16; c=(a+b)/2; lico(S,d,sbox(a,z0+.14,b,z0+.62).difference(Polygon([(a+.06,z0+.14),(b-.06,z0+.14),(b-.1,z0+.34),(c+.12,z0+.45),(c,z0+.56),(c-.12,z0+.45),(a+.1,z0+.34)])),0,.09)
                S.arkusz('szyba_ciemna',sbox(a+.02,z0+.74,b-.02,z1-.14),(0,.06,0),FX,FZ,detal=True); S.box(d,(c-.03,.0,z0+.74),(c+.03,.08,z1-.14)); S.box(d,(a,.0,z0+1.3),(b,.08,z0+1.35))
    cx,cy=20.05,.5; T=[(8.26,.93),(8.33,.93),(8.55,.85),(8.8,.76),(9.3,.68),(10.0,.64),(10.55,.57),(10.95,.42),(11.25,.24),(11.5,.1),(11.72,.05)]; rx,ry=2.95,2.7
    G=[osmio(cx,cy,rx*s,ry*s,.62-.2*(1-s)) for _,s in T]
    zp=lambda z:6.43+(z-12.97)/1.13; polac(S,[(20.1,1.0,10.72),(20.1,zp(10.72),10.72),(18.25,zp(9.45),9.45),(18.25,1.0,9.45)][::-1]); polac(S,[(20.1,1.0,10.72),(20.1,zp(10.72),10.72),(21.95,zp(9.45),9.45),(21.95,1.0,9.45)])   # daszek łączący hełm z połacią (LiDAR 10,7 w kalenicy)
    S.poly('drewno_belki',[(x,y,8.26) for x,y in G[0][::-1]])
    for i in range(len(T)-1): pasy(S,'miedz_luska',G[i],G[i+1],T[i][0],T[i+1][0])
    for i in range(8): S.rura('miedz',[tuple(G[j][i])+(T[j][0],) for j in range(1,len(T))],.04,5)
    S.tocz('miedz',[(.1,11.6),(.16,11.75),(.08,11.9),(.2,12.1),(.2,12.2),(.07,12.35),(.03,12.6),(0,12.7)],(cx,cy,0),10); S.rura('zelazo',[(cx,cy,12.6),(cx,cy,14.6)],[.03,.012],5)
    # obramienia okien wykuszu
    m='piaskowiec'
    for z,h in((1.05,1.6),(4.42,1.58)):
        with naw(S,20.05,-1.68,0,'S'):
            S.box(m,(-1.55,-.1,z-.14),(1.55,0,z)); S.box(m,(-1.35,-.09,z+h+.05),(1.35,0,z+h+.17))
            for c in(-.62,.62) if z<2 else (0,):
                r=.6 if z<2 else 1.3; S.rura(m,[(c+r*math.cos(t),-.06,z+h+.17+(.36 if z<2 else .42)*math.sin(t)) for t in np.linspace(0,PI,13)],.06,6)
                for t in np.linspace(-.7,.7,5): S.elips(m,(c+r*t*.8,-.03,z+h+.28),(.13*r+.03,.06,.09),7,5)
    for x in(17.95,21.98): S.elips(m,(x,-1.45,6.5),(.17,.2,.4),8,6); S.elips(m,(x,-1.42,6.1),(.1,.12,.2),8,5)
def wieza(S):
    u0,v0,u1,v1=D['wieza']; c='cegla'; e=.4; Z0,Z1=23.4,28.07
    # wsporniki z łuczkami i nadwieszona kondygnacja ceglana
    for kk,X,Y,w in(('S',(u0+u1)/2,v0,u1-u0),('N',(u0+u1)/2,v1,u1-u0),('E',u1,(v0+v1)/2,v1-v0),('W',u0,(v0+v1)/2,v1-v0)):
        with naw(S,X,Y,0,kk):
            W=w+2*e; n=7; g=W/n
            for i in range(n+1): x=-W/2+i*g; x=min(max(x,-W/2+.13),W/2-.13); S.box('piaskowiec',(x-.12,-.2,Z0-.45),(x+.12,.05,Z0-.18)); S.box('piaskowiec',(x-.13,-e,Z0-.18),(x+.13,.05,Z0+.05)); 
            a=sbox(-W/2,Z0+.05,W/2,Z0+.62)
            for i in range(n): a=a.difference(affinity.translate(Polygon(luk(g-.26,Z0-.1,Z0+.42,(g-.26)/2,8)),-W/2+(i+.5)*g,0))
            lico(S,c,a,-e,e); S.arkusz(c,sbox(-W/2,Z0+.6,W/2,Z1),(0,-e,0),FX,FZ)
            for i in range(5): S.box('cegla_ciemna',(-W/2+.5+i*.95,-e-.012,25.6),(-W/2+.88+i*.95,-e,26.7),pomin='n')   # ciemne pola po zamurowanych otworach
            S.arkusz('kamien_wieza',affinity.scale(sbox(-w/2,0,w/2,e),1,1),(0,-e,Z0-.05) if 0 else (0,0,Z0+.0),(1,0,0),(0,-1,0),detal=True)
            S.profil('piaskowiec',[(0,Z1-.06),(.07,Z1),(.07,Z1+.07),(0,Z1+.1)],[(-W/2,-e),(W/2,-e)],-1)
            for i in range(7):
                g2=W/13; a0=-W/2+i*2*g2; S.box(c,(a0,-e,Z1),(a0+g2,-e+.35,Z1+.55),pomin='d',wzdl=(0,0,1)); S.box('piaskowiec',(a0-.03,-e-.04,Z1+.55),(a0+g2+.03,-e+.39,Z1+.63))
            def okw(x,z,w_,h,blenda=False):
                o=[(-w_/2,z),(w_/2,z),(w_/2,z+h*.68),(w_*.3,z+h*.87),(0,z+h),(-w_*.3,z+h*.87),(-w_/2,z+h*.68)]; P=affinity.translate(Polygon(o),x,0); lico(S,'piaskowiec',P.buffer(.13,join_style=2).difference(P),-.03,.06); S.arkusz('szyba_ciemna',P,(0,-.01,0),FX,FZ,detal=True); S.box('rama',(x-.02,-.03,z),(x+.02,-.01,z+h*.95)); S.box('rama',(x-w_/2,-.03,z+h*.55),(x+w_/2,-.01,z+h*.55+.04))
            if kk=='N':
                okw(0,20.9,.42,1.5); okw(-1.05,15.6,.42,1.5); okw(1.05,15.6,.42,1.5)
                S.tocz('zelazo',[(.86,0),(.86,.06),(.78,.08),(.78,.05)],(0,0,0),32,os='y') if 0 else None
                o=S.push(Tr(0,-.02,19.05)@np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]])); S.tocz('zelazo',[(.84,0),(.84,.07),(.76,.09),(.74,.05)],(0,0,0),32); S.arkusz('zegar',Point(0,0).buffer(.76,quad_segs=8),(0,0,.05),(1,0,0),(0,1,0),detal=True)
                for i in range(12): t=i*PI/6; L=.13 if i%3==0 else .09; S.push(Rz(t)); S.box('czarne_tw',(-.02,.7-L,.052),(.02,.7,.06)); S.M=o@Tr(0,-.02,19.05)@np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]])
                q=S.M
                for t,L,b in((-math.radians(310),.4,.03),(-math.radians(120),.6,.022)): S.M=q@Rz(t); S.box('czarne_tw',(-b,-.1,.065),(b,L,.075))
                S.M=o
            if kk=='S': okw(0,20.9,.42,1.5); okw(-1.05,16.2,.42,1.6); okw(1.05,16.2,.42,1.6); okw(0,11.2,.72,1.9); okw(0,7.6,.72,2.2)
            if kk in'EW': okw(0,20.9,.42,1.5); 
    S.box('blacha',(u0-e+.3,v0-e+.3,27.68),(u1+e-.3,v1+e-.3,27.73),pomin='d'); S.box('szyba_ciemna',(6.4,2.4,27.73),(8.0,3.5,27.95))
    for a_,b_ in(((u0-e,v0-e),(u1+e,v0-e+.35)),((u0-e,v1+e-.35),(u1+e,v1+e)),((u0-e,v0-e),(u0-e+.35,v1+e)),((u1+e-.35,v0-e),(u1+e,v1+e))): S.box(c,a_+(27.7,),b_+(Z1+.02,),pomin='d')
    S.box(c,(9.25,.3,27.7),(9.7,.95,29.62),pomin='d'); S.rura('zelazo',[(u0,v1,Z1+.4),(u0,v1,Z1+3)],.015,4); S.rura('zelazo',[(u1+.05,v1+.42,Z1),(u1+.05,v1+.42,23.8),(u1+.05,v1+.08,23.1),(u1+.05,v1+.08,8)],.05,6)
    S.arkusz('kamien_wieza',sbox(v0,6.9,v1,23.4),(u1,0,0),(0,1,0),(0,0,1)); S.arkusz('kamien_wieza',sbox(-u1,6.9,-7.3,23.4),(0,v1,0),(-1,0,0),(0,0,1)) if 0 else None
    S.box('cegla',(u0,v0,Z0-.3),(u1,v1,Z0+.0),pomin='snwed')
def skrzynia_dachu(S):
    """połacie dopasowane do punktów LiDAR (przekroje w model/skrypty/test_lidar.py)"""
    e=6.43; b=7.66; c=12.97; P=lambda *q:polac(S,q); cn=12.98; n=34.75   # proste dopasowane do LiDAR: kalenica główna 12,94, lewe skrzydło 13,02
    So,Si,No,Ni=-.2,1.73,13.0,11.13; Eo,Ei,Do,Di=52.1,50.68,40.0,41.6; kv,ku=6.43,46.1; H=(13.5,kv,c); K=(ku,kv,c)   # okap, załamanie, kalenica
    P((9.6,So,e),(Eo,So,e),(Ei,Si,b),(10.6,Si,b)); P((10.6,Si,b),(Ei,Si,b),K,H)
    polac(S,[(Do,No,e),(9.6,No,e),(10.6,Ni,b),(Di,Ni,b)],dziury=[(9.5,11.9,9.99,13.2),(19.2,12.1,23.1,13.2)]);   # korytarz i wnętrze wieżyczki schodowej
    P((Di,Ni,b),(10.6,Ni,b),H,K)
    polac(S,[(9.6,No,e),(9.6,So,e),(10.6,Si,b),(10.6,Ni,b)],dziury=[(9.5,5.3,9.99,13.2)]);   # okap nie wchodzi w korytarz prawego skrzydła
    P((10.6,Ni,b),(10.6,Si,b),H)
    P((Do,n,e),(Do,No,e),(Di,Ni,b),(Di,n,b)); P((Di,n,b),(Di,Ni,b),K,(ku,n,cn))
    P((Eo,So,e),(Eo,n,e),(Ei,n,b),(Ei,Si,b)); P((Ei,Si,b),(Ei,n,b),(ku,n,cn),K)
    # prawe skrzydło
    n=34.55; w=RZ; m=5.45; r=dach_z(m); ze=8.03; xh=RX+(ze-RZ)/RS; vh=14.3+(r-ze)/1.1; e2=dach_z(-.2); d=[(szyb(s,v),v) for s,v in EYE]; dz=[]
    for (sd,v),((zb,x1,f),_) in zip(EYE,d): h=sorted((f(EYE_X+.02),f(EYE_X+EYE_H/RS*.97))); dz.append((h[0],v-EYE_W,h[1],v+EYE_W))
    P((-.2,n,e2),(-.2,7.3,e2),(RX,7.3,w),(RX,n,w)); polac(S,[(RX,n,w),(RX,14.3,w),(xh,14.3,ze),(m,vh,r),(m,n,r)],dziury=[h for h in dz if h[0]<5])
    P((11.1,12.2,e2),(11.1,n,e2),(10.9-RX,n,w),(10.9-RX,12.2,w)); polac(S,[(10.9-RX,14.3,w),(10.9-RX,n,w),(m,n,r),(m,vh,r),(10.9-xh,14.3,ze)],dziury=[h for h in dz if h[0]>5])
    P((xh,14.3,ze),(10.9-xh,14.3,ze),(m,vh,r)); q=7.5; z1=8.07; P((.75,8.6,q),(9.8,8.6,q),(9.8,14.5,z1),(.75,14.5,z1)); S.poly('lupek',[(.75,14.5,z1),(.75,8.6,q),(.75,8.6,6.7),(.75,14.5,6.7)][::-1]); P((-.2,7.25,6.6),(11.1,7.25,6.6),(9.8,8.6,q),(.75,8.6,q)); S.box('blacha',(1.0,14.25,7.8),(9.8,14.46,8.2))
    P((7.8,5.4,5.98),(9.8,5.4,5.98),(9.8,7.4,6.2),(7.8,7.4,6.2)); S.box('tynk_bialy',(7.9,7.3,5.95),(10.3,7.74,7.0),pomin='d'); S.box('tynk_bialy',(9.75,5.4,5.95),(9.93,7.7,6.9),pomin='d')   # łącznik przy wieży: LiDAR 6,0-6,2 m, niżej niż oba skrzydła
    S.poly('lupek',[(9.8,8.6,q),(9.8,14.5,z1),(9.8,14.5,6.6),(9.8,8.6,6.6)])
    # kalenice, naroża, kosze
    k='blacha_gr'
    for p in([H,K,(ku,34.6,cn)],[(m,vh,r),(m,34.4,r)],[(10.1,(So+Si)/2,(e+b)/2),(10.6,Si,b),H],[(10.1,(No+Ni)/2,(e+b)/2),(10.6,Ni,b),H],[(Eo,So,e),(Ei,Si,b),K],[(xh,14.3,ze),(m,vh,r),(10.9-xh,14.3,ze)]): S.rura(k,np.array(p)+[0,0,.01],.06,6)
    # przeciwśniegowe i podbitka
    for (x0,y0),(x1,y1) in(((10,So),(17.5,So)),((22.45,So),(Eo,So)),((Eo,So),(Eo,34.75)),((Do,34.75),(Do,No)),((Do,No),(23.7,No)),((18.55,No),(10.45,No)),((11.1,12.6),(11.1,23.8)),((11.1,28.3),(11.1,34.55)),((-.2,34.55),(-.2,7.3)),((-.2,7.25),(11.1,7.25))): 
        A,B=np.array([x0,y0]),np.array([x1,y1]); q=(B-A)/np.linalg.norm(B-A); w=np.array([-q[1],q[0]])*.5; S.poly('piaskowiec',[tuple(A)+(6.42,),tuple(A+w)+(6.42,),tuple(B+w)+(6.42,),tuple(B)+(6.42,)]); S.poly('blacha_gr',[tuple(A)+(6.38,),tuple(B)+(6.38,),tuple(B)+(6.455,),tuple(A)+(6.455,)])
def dachy(S):
    S.kaw='dach'; S.koliduje=False; skrzynia_dachu(S)
    for u in(16.0,25.4,31.4,39.4,44.6): wole_oko(S,u,2.6,'S',1.15,.5,8.72,2.9,1.07)
    for sd,v in EYE: zb=dach_z(EYE_X); wole_oko(S,EYE_X if sd=='W' else 10.9-EYE_X,v,sd,2*EYE_W-.06,EYE_H-.05,zb,2.6,RS,True)
    for u,v,kk in((16.2,11.8,'N'),(27.65,11.8,'N'),(35.6,11.8,'N'),(35.5,.8,'S'),(51.3,23.3,'E'),(51.3,13.0,'E'),(40.95,26.3,'W')): lukarna(S,u,v,kk)
    for q in((17.6,6.1,18.85,7.0),(21.25,6.1,22.8,7.1),(31.3,5.9,32.45,6.95),(45.2,17,46.5,18.5),(45.2,27.2,46.5,28.6)): komin(S,*q)
    S.box('tynk_kremowy',(5.6,24.2,11),(6.4,24.9,12.9),pomin='d'); 
    for u in(19.9,): S.box('blacha_br',(u,9.0,9.85),(u+.7,9.9,10.02)) 
    for u in(3.9,6.6): 
        z=7.96+.4+.9*1.15; S.push(np.eye(4)); S.box('szyba_ciemna',(u-.3,15.0,9.47),(u+.3,15.7,9.8))
    belweder(S); wykusz(S); wieza(S); wiezyczka(S); ryzalit(S)
    S.kaw='ext2'; szczyt(S,5.19,34.9); szczyt(S,45.99,35.1); detal_elewacji(S); S.box('wycieraczka',(OP-.65,14.55,0),(OP+.65,15.2,.025))
    with niz(S): portyk(S); portale(S); okno_potrojne(S)
