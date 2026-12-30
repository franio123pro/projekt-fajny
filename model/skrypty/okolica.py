"""Najbliższa okolica: teren z NMT, mapa nawierzchni z ortofotomapy, budynki kampusu z pomiarów, drzewa z LiDAR, dziedziniec."""
from wnetrza import *
naw=naw_   # bez przeliczania obrysów sal
import cv2
O_W=np.array([-27.647,-8.994]); A_W=math.radians(-10.074); C_,S_=math.cos(A_W),math.sin(A_W)
def loc(p): d=np.asarray(p,float)-O_W; return np.stack([d[...,0]*C_+d[...,1]*S_,-d[...,0]*S_+d[...,1]*C_],-1)
def swiat(u,v): return O_W[0]+u*C_-v*S_,O_W[1]+u*S_+v*C_
NMT=np.load(ROOT+'/pomiary/nmt_grid_z.npy')-.263     # wiersz 0 = południe (sprawdzone z rzędnymi budynków)
PAL=Polygon(OBRYS).union(Polygon(WIEZA)).union(Polygon(PORTYK)); STREFA=PAL.union(Polygon([(10,12),(41,12),(41,30),(10,33)]))
def z_ter(u,v):
    u,v=np.asarray(u,float),np.asarray(v,float); x,y=swiat(u,v); i,j=np.clip((x+260)/2,0,259.99),np.clip((y+260)/2,0,259.99); a,b=i.astype(int),j.astype(int); p,q=i-a,j-b
    z=NMT[b,a]*(1-p)*(1-q)+NMT[b,a+1]*p*(1-q)+NMT[b+1,a]*(1-p)*q+NMT[b+1,a+1]*p*q; d=shapely.distance(shapely.points(u,v),STREFA); w=np.clip((d-1.5)/9,0,1); w=w*w*(3-2*w); return z*w-.0
def teren(S):
    """siatka zagęszczona przy pałacu"""
    def os_(a,b): return np.unique(np.round(np.r_[np.arange(-235,-60,8),np.arange(-60,-14,2.5),np.arange(-14,56,1.0),np.arange(56,110,2.5),np.arange(110,236,8)],2))
    U=V=os_(0,0); X,Y=np.meshgrid(U,V,indexing='ij'); Zt=z_ter(X,Y); lim=loc(np.array([[-255,-255],[255,-255],[255,255],[-255,255]])); G=np.stack([X,Y,Zt],-1); S.kaw='teren'; S.koliduje=True
    ins=shapely.contains(Polygon(lim),shapely.points(X,Y)); nx,ny=len(U),len(V)
    W=PAL.buffer(-.35); 
    P=[]; cz=ins[:-1,:-1]&ins[1:,:-1]&ins[1:,1:]&ins[:-1,1:]
    for i,j in zip(*np.nonzero(cz)):
        q=sbox(U[i],V[j],U[i+1],V[j+1]) 
        if -2<U[i]<53 and -3<V[j]<37 and W.contains(q): continue
        P+=[G[i,j],G[i+1,j],G[i+1,j+1],G[i,j],G[i+1,j+1],G[i,j+1]]
    P=np.array(P); S._add(S.V,'teren',(P,P[:,:2])); S.kol.append(P); S.koliduje=False
ROZ=128.; SRO=(24.,18.)   # mapa nawierzchni: środek i połowa boku
def nawierzchnie(out):
    n=2048; k=n/(2*ROZ); px=lambda P:np.round(np.stack([(np.asarray(P,float)[:,0]-SRO[0]+ROZ)*k,(np.asarray(P,float)[:,1]-SRO[1]+ROZ)*k],-1)*16).astype(np.int32)
    M={m:np.zeros((n,n),np.uint8) for m in('bruk','ziemia','asfalt','sciolka','pole')}
    def pl(m,P,v=255): cv2.fillPoly(M[m],[px(P)],v,cv2.LINE_AA,4)
    def dr(m,P,w): cv2.polylines(M[m],[px(P)],False,255,int(round(w*k)),cv2.LINE_AA,4)
    J=json.load(open(ROOT+'/pomiary/site_vectors_local.json',encoding='utf8'))
    for r in J['roads']: P=loc(r['pts']); dr('asfalt' if r.get('surface')=='asphalt' or r['highway'] in('tertiary','residential') else 'ziemia',P,6.6 if r['highway']=='tertiary' else 4)
    pl('bruk',[(10,11.8),(41,11.8),(41,30),(17,32.5),(13,37),(11.5,42),(8.5,42),(10,34)]); pl('bruk',[(60,47),(66,38),(75,33),(85,36),(86,62),(78,60),(66,60)])
    pl('ziemia',[(41,29),(17,32.5),(13,37),(15,39),(24,36),(36,35.5),(39,39),(43,47),(52,55),(60,54),(62,47),(54,49),(47,43),(43,36),(41,34)])
    dr('ziemia',[(-14,43),(0,42.5),(8,43.5),(12,42)],4); dr('ziemia',[(8,44),(10,50),(7,60),(2,71)],4); pl('ziemia',[(-12,71),(1,71),(-1,82),(0,118),(-9,136),(-12,136)]); pl('ziemia',[(-36,70),(-28,70),(-27,136),(-36,136)])
    dr('ziemia',[(-36.3,-44),(-36.3,40),(-46,41)],2.6); dr('ziemia',[(-46,-2),(-24,-2)],2.6); dr('ziemia',[(-90,-52),(12,-51)],4); dr('ziemia',[(60,64),(62,120)],5); pl('ziemia',[(94,54),(125,40),(135,62),(100,62)]); pl('ziemia',[(96,80),(130,80),(128,96),(97,94)])
    dr('bruk',[(81.5,60),(82.5,120)],2.0); dr('ziemia',[(19,-14),(25,-14),(25,-28),(19,-28),(19,-14)],1.1); dr('ziemia',[(24.8,-1),(24,-14)],2.0); dr('ziemia',[(4,-3),(24.8,-3),(50,-3.4),(56,2),(56,36)],1.4)
    pl('pole',[(-104,-54),(2,-54),(-6,-110),(-104,-110)]); pl('pole',[(110,-50),(152,-50),(152,-110),(110,-110)])
    rng=np.random.default_rng(1); T=drzewa()
    for t in T:
        if t['typ']!='tuja': cv2.circle(M['sciolka'],tuple(int(q) for q in px([(t['u'],t['v'])])[0]//16),int(t['r']*k*.95),200,-1,cv2.LINE_AA)
    N=sum(cv2.resize(rng.random((s,s)).astype('f4'),(n,n),interpolation=cv2.INTER_CUBIC)*w for s,w in((40,.4),(130,.3),(420,.3))); N=(N-.5)*2
    M['sciolka']=np.clip(cv2.GaussianBlur(M['sciolka'],(0,0),9).astype('f4')*(.75+.9*N),0,235).astype(np.uint8)
    for m in('ziemia','pole'): f=cv2.GaussianBlur(M[m],(0,0),3.5).astype('f4')/255; M[m]=(np.clip((f-.5+.35*N)*4+.5,0,1)*255).astype(np.uint8)
    for m in('bruk',): f=cv2.GaussianBlur(M[m],(0,0),1.2).astype('f4')/255; M[m]=(np.clip((f-.5+.12*N)*5+.5,0,1)*255).astype(np.uint8)
    tw=np.maximum(M['bruk'],np.maximum(M['asfalt'],M['ziemia'])); M['sciolka']=(M['sciolka']*(1-tw/255.*.85)).astype(np.uint8); M['ziemia']=np.minimum(M['ziemia'],255-np.maximum(M['bruk'],M['asfalt'])); M['asfalt']=np.minimum(M['asfalt'],255-M['bruk'])
    cv2.imwrite(out+'/splat_a.png',np.dstack([M['asfalt'],M['ziemia'],M['bruk']])[::-1]); cv2.imwrite(out+'/splat_b.png',np.dstack([np.zeros((n,n),np.uint8),M['pole'],M['sciolka']])[::-1])
def drzewa():
    T=[]; B=[Polygon(loc(b['footprint'])) for b in json.load(open(ROOT+'/pomiary/campus_buildings_measured.json',encoding='utf8'))]; BB=unary_union([b.buffer(0) for b in B]); R=np.random.default_rng(7)
    dod=[(23,35.3,9,3.4),(33.4,34.6,13,5.0)]; Q=[(*loc((t['x'],t['y'])),t['height_m'],t['crown_r_m']) for t in json.load(open(ROOT+'/pomiary/park_trees_lidar.json'))]
    for u,v,h,r in dod+[q for q in Q if not any(math.hypot(q[0]-d[0],q[1]-d[1])<4 for d in dod)]:
        p=Point(u,v)
        if BB.distance(p)<1.2 or PAL.distance(p)<2.2: continue
        if 10<u<41 and 12<v<32: continue
        ty='swierk' if (R.random()<.09 and h>9) or (abs(u-24)<2 and abs(v-45)<3) else 'lisc'; T.append(dict(u=float(u),v=float(v),z=float(z_ter(u,v))-.05,h=float(h),r=float(r),typ=ty,obr=float(R.uniform(0,6.28)),czerw=bool((52<u<66 and 33<v<45) or (78<u<92 and 90<v<104))))
    for v in(22.5,27,31,35.5): T.append(dict(u=-6.5,v=v,z=float(z_ter(-6.5,v)),h=4.2,r=1.25,typ='tuja',obr=v,czerw=False))
    return T
def dziedziniec(S):
    S.kaw='dziedz'; j='bruk_jasny'; z=.012; c=(27.5,23.5)
    def pier(r0,r1): S.arkusz(j,Point(c).buffer(r1,quad_segs=20).difference(Point(c).buffer(r0,quad_segs=20)),(0,0,z),(1,0,0),(0,1,0),detal=True)
    pier(3.0,3.22); pier(7.2,7.45)
    D=Polygon([(11.8,13.6),(39.0,13.6),(39.0,29.6),(17,31.6),(12.2,31)]).difference(Point(AP[0],13).buffer(4.6)); 
    P=[LineString([(c[0]+3.2*math.cos(t),c[1]+3.2*math.sin(t)),(c[0]+30*math.cos(t),c[1]+30*math.sin(t))]).buffer(.11,cap_style=2).intersection(D) for t in np.arange(8)*PI/4+.39]
    for q in P: S.arkusz(j,q,(0,0,z),(1,0,0),(0,1,0),detal=True)
    R=np.random.default_rng(2)   # pas płyt kamiennych i opaska żwirowa przy ścianach
    for (x0,y0),(x1,y1) in(((39.85,14),(39.85,34.8)),((28,12.65),(39.2,12.65)),((10.95,16),(10.95,23)),((10.95,28.6),(10.95,34.6)),((11.4,12.65),(17.0,12.65))):
        a,b=np.array([x0,y0]),np.array([x1,y1]); L=np.linalg.norm(b-a); d=(b-a)/L; s=0
        while s<L-.4: w=min(R.uniform(.7,1.3),L-s); p=a+d*(s+w/2); o=S.push(Tr(p[0],p[1])@Rz(math.atan2(d[1],d[0])+R.normal(0,.006))); S.box('granit',(-w/2+.012,-.42,-.05),(w/2-.012,.42,.03+R.uniform(0,.012)),pomin='d'); S.M=o; s+=w
    # rzeźba głowy konia na cokole (film 60 s, zdjęcie z remontu)
    with naw(S,13.6,33.4,0,PI*.8):
        S.box('piaskowiec',(-.42,-.42,-.1),(.42,.42,.35)); S.box('piaskowiec',(-.3,-.3,.35),(.3,.3,1.75)); S.box('piaskowiec',(-.38,-.38,1.75),(.38,.38,1.88)); S.kolbox((-.42,-.42,0),(.42,.42,1.9)); m='braz_rz'
        S.rura(m,[(0,.22,1.86),(0,.2,2.1),(0,.08,2.38),(0,-.1,2.55),(0,-.3,2.48),(0,-.46,2.34),(0,-.54,2.27)],[.17,.16,.13,.125,.1,.07,.05],12); S.rura(m,[(0,.36,1.95),(0,.33,2.2),(0,.17,2.52),(0,-.0,2.68)],[.05,.06,.055,.03],6)
        for i in(-1,1): S.rura(m,[(i*.06,-.0,2.62),(i*.08,.0,2.74),(i*.07,-.03,2.8)],[.035,.028,.005],6); S.elips(m,(i*.095,-.17,2.53),(.02,.03,.025),6,4)
    # drewniane donice i kosze (zdjęcie dziedzińca)
    for i,(x,y,r,h,t) in enumerate(((39.2,14.7,.42,.62,'krzew'),(39.1,16.0,.4,.55,'krzew'),(38.6,13.5,.35,.6,'stozek'),(27.7,13.3,.3,.45,'krzew'))):
        with naw(S,x,y,0,i): 
            S.tocz('drewno_ciemne',[(r*.86,0),(r,h),(r*.92,h),(r*.9,h-.06),(0,h-.06)],(0,0,0),18); S.kolbox((-r*.8,-r*.8,0),(r*.8,r*.8,h)); [S.box('drewno_ciemne',(r*.95*math.cos(q)-.02,r*.95*math.sin(q)-.02,.02),(r*.95*math.cos(q)+.02,r*.95*math.sin(q)+.02,h+.02)) for q in np.arange(18)*PI/9]
            krzak(S,(0,0,h),(r*1.25,r*1.25,.62) if t=='krzew' else (.3,.3,.55),i+3,90)
    for x,y in((26.75,13.75),(12.35,24.0),(11.3,13.4)):
        with naw(S,x,y,0,0): S.tocz('drewno_ciemne',[(.17,.02),(.19,.62),(.16,.62),(.15,.3),(0,.3)],(0,0,0),14); S.kolbox((-.17,-.17,0),(.17,.17,.62))
    for x,y,kk in((13.15,26.05,'E'),(11.5,14.36,'E'),(39.5,25.91,'W')):
        with naw(S,x,y,0,kk): S.box('wycieraczka',(-.75,-.35,.0),(.75,.35,.03),pomin='d')
    rower(S)
    with naw(S,29.5,31.2,0,PI*.05): lawka_park(S)
    with naw(S,37.2,30.8,0,-.2): lawka_park(S)
    # studzienki
    for x,y in((24.6,21.0),(30.8,24.4)): S.box('zelazo',(x-.3,y-.3,.0),(x+.3,y+.3,.018),pomin='d')
def lawka_park(S):
    for i in range(4): S.box('zielona_farba',(-.95,-.5+i*.11,.43),(.95,-.41+i*.11,.47))
    for i in range(3): S.box('zielona_farba',(-.95,-.03+i*.03,.55+i*.13),(.95,-.0+i*.03,.65+i*.13))
    for x in(-.75,.75): S.box('zelazo',(x-.025,-.47,0),(x+.025,-.43,.43)); S.rura('zelazo',[(x,.06,0),(x,-.02,.43),(x,.07,.92)],.022,5)
    S.kolbox((-.95,-.5,0),(.95,.1,.9))
def rower(S):
    with naw(S,23.0,16.0,0,-PI*.72):
        c='czarne_tw'
        for x in(-.52,.52):
            S.rura(c,[(x+.33*math.cos(t),0,.34+.33*math.sin(t)) for t in np.linspace(0,2*PI,25)],.017,6,False); S.rura('chrom',[(x+.31*math.cos(t),0,.34+.31*math.sin(t)) for t in np.linspace(0,2*PI,25)],.008,4,False)
            for t in np.arange(14)*PI/7: S.rura('chrom',[(x,0,.34),(x+.31*math.cos(t),0,.34+.31*math.sin(t))],.0018,3,False)
        f='zelazo'
        for a,b in(((-.52,.34),(-.08,.33)),((-.52,.34),(-.2,.78)),((-.08,.33),(-.22,.86)),((-.2,.78),(.36,.82)),((-.08,.33),(.38,.72)),((.34,.92),(.52,.34))): S.rura(f,[(a[0],0,a[1]),(b[0],0,b[1])],.018,6)
        S.elips(c,(-.23,0,.9),(.14,.07,.035),8,5); S.rura(c,[(.34,-.28,.98),(.33,-.1,.96),(.34,.1,.96),(.33,.28,.98)],.014,6); S.tocz('chrom',[(.085,-.01),(.085,.01)],(-.08,.33,0),14,os='y') if 0 else None; S.kolbox((-.8,-.15,0),(.8,.15,.9))
def krzak(S,c,r,sd=1,n=140,m='liscie',sz=.26):
    """krzew/żywopłot z kart liści, normalne na zewnątrz ustawia eksport"""
    R=np.random.default_rng(sd); q=R.normal(size=(n,3)); q/=np.linalg.norm(q,axis=1,keepdims=True); q[:,2]=np.abs(q[:,2])*1.0-.1; S.elips('zarosla',(c[0],c[1],c[2]+r[2]*.45),(r[0]*.78,r[1]*.78,r[2]*.5),10,6); karty(S,m,np.array(c)+[0,0,r[2]*.45]+q*[r[0]*.86,r[1]*.86,r[2]*.6],q,sz,R)
def karty(S,m,P,N,sz,R):
    """karty liści: kwadraty zwrócone ogólnie na zewnątrz"""
    n=len(P); N=N+R.normal(0,.45,(n,3)); N/=np.linalg.norm(N,axis=1,keepdims=True); a=cr(N,R.normal(size=(n,3))); a/=np.linalg.norm(a,axis=1,keepdims=True); b=cr(N,a); s=(np.broadcast_to(sz,n)*R.uniform(.7,1.25,n))[:,None]; i=R.integers(0,4,n); ox,oy=(i%2)*.5,(i//2)*.5
    c=[(-1,-1),(1,-1),(1,1),(-1,1)]; V=[P+(a*x+b*y)*s for x,y in c]; U=[np.stack([ox+(x*.5+.5)*.5,oy+(y*.5+.5)*.5],1) for x,y in c]; idx=(0,1,2,0,2,3); S._add(S.V,m,(S.t(np.stack([V[j] for j in idx],1).reshape(-1,3)),np.stack([U[j] for j in idx],1).reshape(-1,2)))
def zywoplot(S,P,h,w,sd=0,ges=16):
    P=[np.array(p,float) for p in P]; R=np.random.default_rng(sd)
    for a,b in zip(P,P[1:]):
        L=np.linalg.norm(b-a); d=(b-a)/L; n=np.array([-d[1],d[0]]); m=int(L/3)+1
        for i in range(m):
            p0,p1=a+d*L*i/m,a+d*L*(i+1)/m; z0=min(z_ter(*p0),z_ter(*p1))-.1; o=S.push(np.block([[np.array([[d[0],n[0],0],[d[1],n[1],0],[0,0,1]]),np.array([[p0[0]],[p0[1]],[z0]])],[np.zeros((1,3)),np.ones((1,1))]])); l=L/m; S.box('zarosla',(0,-w/2*.82,0),(l,w/2*.82,h*.94),pomin='d'); S.kolbox((0,-w/2,0),(l,w/2,h+.6))
            k=int(l*ges*(h+w)/1.5); t=R.uniform(0,2*h+w,k); x=R.uniform(0,l,k); gd=(t<h),(t<2*h)&(t>=h),(t>=2*h); Q=np.zeros((k,3)); N=np.zeros((k,3)); Q[:,0]=x
            Q[gd[0],1]=-w/2; Q[gd[0],2]=t[gd[0]]; N[gd[0],1]=-1; Q[gd[1],1]=w/2; Q[gd[1],2]=t[gd[1]]-h; N[gd[1],1]=1; Q[gd[2],1]=t[gd[2]]-2*h-w/2; Q[gd[2],2]=h; N[gd[2],2]=1; karty(S,'liscie',Q,N,.13,R); S.M=o
def budynki(S):
    B={b['uid'][5:]:b for b in json.load(open(ROOT+'/pomiary/campus_buildings_measured.json',encoding='utf8'))}
    ST={'067':('tynk_zolty','lupek','h',2),'010':('tynk_zolty','lupek','g',2),'066':('tynk_zolty','eternit','g',2),'023':('tynk_zolty','dachowka','g',2),'061':('tynk_szary','eternit','g',2),'055':('cegla','eternit','g',1),'104':('tynk_zolty','blacha_gr','p',2),'057':('tynk_szary','eternit','g',2),'012':('tynk_zolty','dachowka','h',3),
        '137':('cegla','szklo_z2','g',0),'138':('cegla','szklo_z2','g',0),'139':('tynk_szary','blacha_gr','p',0)}
    for i,b in B.items():
        if b.get('is_palace') or b['dist_from_palace_m']>215: continue
        q=loc(b['centroid']); 
        if abs(q[0])>232 or abs(q[1])>232: continue
        L,W=b['length_m'],b['width_m']; a=math.radians(b['angle_deg'])-A_W; h,r=b['h_eave_m'],b['h_ridge_m']; z=float(z_ter(*q)); s,d,typ,kon=ST.get(i,('tynk_szary' if int(i)%2 else 'tynk_zolty','dachowka' if int(i)%3 else 'eternit','g' if r-h>1.3 else 'p',2 if h>5 else 1)); S.kaw='bud'
        with naw(S,q[0],q[1],z,a if i!='067' else PI/2): dom(S,L,W,h,r,s,d,typ,kon,i)
def dom(S,L,W,h,r,s,d,typ,kon,uid):
    x,y=L/2,W/2; S.koliduje=True; S.box(s,(-x,-y,-1.2),(x,y,h),pomin='dg',detal=False); S.koliduje=False; e=.45
    if typ=='p': S.box(d,(-x-.15,-y-.15,h),(x+.15,y+.15,h+.25),pomin='d'); S.poly(d,[(-x-.15,-y-.15,h),(-x-.15,y+.15,h),(x+.15,y+.15,h),(x+.15,-y-.15,h)])
    else:
        k=(r-h)/y; ze=h-e*k*.5; hx=min(x*.8,y*.9) if typ=='h' else -e; g=lambda *p:S.poly(d,p,detal=False)
        g((-x-e,-y-e,ze),(x+e,-y-e,ze),(x-hx,0,r),(-x+hx,0,r)); g((x+e,y+e,ze),(-x-e,y+e,ze),(-x+hx,0,r),(x-hx,0,r))
        if typ=='h': g((x+e,-y-e,ze),(x+e,y+e,ze),(x-hx,0,r)); g((-x-e,y+e,ze),(-x-e,-y-e,ze),(-x+hx,0,r))
        else:
            for sg in(-1,1): S.poly(s,[(sg*x,-sg*y,h),(sg*x,sg*y,h),(sg*x,0,r-.1)],detal=False)
        S.poly('piaskowiec',[(-x-e,-y-e,ze),(-x-e,y+e,ze),(x+e,y+e,ze),(x+e,-y-e,ze)]); 
        for sg in(-1,1): S.rura('braz',[(-x-e,sg*(y+e+.05),ze),(x+e,sg*(y+e+.05),ze-.03)],.07,6)
        for t in(-.5,.45) if L>14 else (.2,): S.box('cegla',(t*x-.4,-.35,r-1.0),(t*x+.4,.35,r+.9),pomin='d')
    if kon==0: return
    fl=[1.0+ (h/kon)*i for i in range(kon)]; wh=min(1.55,h/kon-1.5)
    if wh<.5: return
    blisko=uid in('067','010','066','023','055','104','061')
    for kk,Xs,yy,ln in((0,1,-y,L),(PI,1,-y,L),(PI/2,0,-x,W),(-PI/2,0,-x,W)):
        with naw(S,0,0,0,kk):
            n=max(1,int(ln/ (3.1 if blisko else 3.6))); 
            for zz in fl:
                for i in range(n):
                    c=-ln/2+ln*(i+.5)/n
                    if uid=='067' and kk==0 and abs(c)<3.4: continue
                    w=1.05
                    if blisko: okienko_z(S,c,zz,w,wh,yy)
                    else: S.box('szyba_ciemna',(c-w/2,yy-.015,zz),(c+w/2,yy,zz+wh),pomin='n'); S.box('biale_tw',(c-.03,yy-.03,zz),(c+.03,yy-.01,zz+wh),pomin='n')
            if blisko and kon==2: S.box('piaskowiec',(-ln/2-.05,yy-.1,h/2+.1),(ln/2+.05,yy,h/2+.28),pomin='n'); S.box('cokol' if uid!='067' else 'piaskowiec',(-ln/2-.05,yy-.05,-.8),(ln/2+.05,yy,.55),pomin='n')
    if uid=='010':
        for i in range(9):
            for sg in(-1,1):
                with naw(S,-x+5+i*6.8,sg*(y-1.6),0,0 if sg<0 else PI): zz=h+1.0; S.box('blacha_gr',(-1.0,0,zz-.6),(1.0,3.6,zz+1.35),pomin='dg'); okienko(S,0,zz+.1,1.1,1.1,-.02,0,'szyba_ciemna',2,1); [S.poly('lupek',[(0,-.2,zz+2.4),(0,4.4,zz+2.4),(q*1.3,4.4,zz+1.25),(q*1.3,-.2,zz+1.25)][::-q]) for q in(-1,1)]; S.poly('lupek',[(-1.15,-.02,zz+1.35),(1.15,-.02,zz+1.35),(0,-.02,zz+2.35)])
    if uid=='067': willa(S,x,y,h,r)
    if uid=='055':
        with naw(S,0,-y,0,0): S.box('drewno_ciemne',(-1.6,-.06,-.2),(1.6,0,3.0))
def okienko_z(S,c,z,w,h,y): S.box('biale_tw',(c-w/2,y-.0,z),(c+w/2,y+.01,z+h),pomin='nsdg'); S.box('szyba_ciemna',(c-w/2+.07,y-.02,z+.07),(c+w/2-.07,y-.012,z+h-.07),pomin='nwedg'); S.box('biale_tw',(c-w/2,y-.03,z),(c-w/2+.07,y,z+h),pomin='n'); S.box('biale_tw',(c+w/2-.07,y-.03,z),(c+w/2,y,z+h),pomin='n'); S.box('biale_tw',(c-.05,y-.035,z),(c+.05,y,z+h),pomin='n'); [S.box('biale_tw',(c-w/2,y-.03,q),(c+w/2,y,q+.07),pomin='n') for q in(z,z+h*.66,z+h-.07)]; S.box('piaskowiec',(c-w/2-.12,y-.1,z-.12),(c+w/2+.12,y,z),pomin='n'); [S.box('piaskowiec',(c+q*(w/2+.09)-.08,y-.05,z),(c+q*(w/2+.09)+.08,y,z+h+.1),pomin='n') for q in(-1,1)]; S.box('piaskowiec',(c-w/2-.17,y-.07,z+h),(c+w/2+.17,y,z+h+.16),pomin='n')
def willa(S,x,y,h,r):
    """front (il. z karty willi): ryzalit z wolutowym szczytem, loggia arkadowa, balkon"""
    with naw(S,0,-y,0,0):
        s='tynk_zolty'; p='piaskowiec'; P=[(3.1,h),(3.0,h+.9),(2.5,h+1.5),(1.9,h+1.9),(1.6,h+2.8),(1.3,h+3.6),(1.0,h+3.75),(.95,h+4.4),(.6,h+4.9),(0,h+5.05)]
        F=Polygon([(-3.1,-1),(3.1,-1)]+P+[(-a,b) for a,b in P[::-1][1:]]); ar=[affinity.translate(Polygon(luk(1.7,.2,3.1,.8,12)),c,0) for c in(-1.15,1.15)]; dz=sbox(-.6,4.35,.6,6.5); oc=[Point(0,h+1.9).buffer(.33),Point(-.9,h+.9).buffer(.33),Point(.9,h+.9).buffer(.33)]
        lico(S,s,F.difference(unary_union(ar+[dz]+oc)),-.9,.5,True); S.box(s,(-3.1,-.45,-1),(-3.05,0,h),pomin='sn'); S.box(s,(3.05,-.45,-1),(3.1,0,h),pomin='sn'); S.box('tynk_szary',(-3,-.02,-.2),(3,0,3.6),pomin='n'); S.box('drewno_ciemne',(-.6,-.05,.2),(.6,0,2.4)); S.box('granit',(-2.6,-2.0,-.8),(2.6,-.0,.15))
        okienko(S,0,4.35,1.2,2.15,-.75); [okienko(S,q.centroid.x,q.centroid.y-.33,.66,.66,-.8,0,'szyba_ciemna',1,1) for q in oc]
        for a in ar: S.rura(p,[(X,-.93,Z_) for X,Z_ in a.exterior.coords[2:-1]],.08,6)
        for sg in(-1,1): S.rura(p,[(sg*a,-.85,b) for a,b in P],.12,6); obelisk(S,p,(sg*2.95,-.6,h+1.0),1.5); wazon(S,p,(sg*0,-.6,h+5.05),.8)
        S.box(p,(-1.7,-1.9,3.95),(1.7,-.9,4.15)); tralki(S,p,(-1.6,-1.8,4.15),(1.6,-1.8,4.15),.9); [tralki(S,p,(q*1.6,-1.7,4.15),(q*1.6,-1.0,4.15),.9,sl=False) for q in(-1,1)]; S.koliduje=True; S.box('granit',(-1.6,-2.4,-.8),(1.6,-2.0,.0)); S.koliduje=False
def okolica(S):
    teren(S); dziedziniec(S); budynki(S); S.kaw='bud'
    # żywopłoty (orto): ścieżka zachodnia, okolice willi, parter bukszpanowy
    for i,(P,h,w) in enumerate((([(-38.3,-38),(-38.3,-4)],1.1,.7),([(-38.3,0),(-38.3,38)],1.1,.7),([(-34.4,-38),(-34.4,-4)],1.1,.7),([(-34.4,0),(-34.4,38)],1.1,.7),([(2.6,47),(2.6,56)],.9,.6),([(2.6,59),(2.6,69)],.9,.6),([(9,59),(3,59)],.9,.6),([(10.2,40.2),(1,40.4)],1.0,.7),([(41.5,36.5),(47,43.5)],1.1,.8),([(-29,69),(-18,69.5)],1.0,.7))): zywoplot(S,P,h,w,i)
    for cy in(-18,-24.5):
        zywoplot(S,[(20.2+1.6*math.cos(t)+1.6,cy+2.4*math.sin(t)) for t in np.linspace(0,2*PI,13)],.4,.35,3,26); zywoplot(S,[(21.8+.8*(1-t)*math.cos(t*7),cy+1.3*(1-t)*math.sin(t*7)) for t in np.linspace(0,.8,9)],.35,.3,4,26)
    # wiata przystanku i ogrodzenie wzdłuż Głównej
    z=float(z_ter(75,57)); 
    with naw(S,75.4,56.8,z,PI/2): S.box('niebieskie_wiata',(-3,-1.4,2.25),(3,.3,2.4)); S.box('niebieskie_wiata',(-2.9,.1,0),(2.9,.16,2.25)); [S.box('niebieskie_wiata',(q-.04,-1.2,0),(q+.04,-1.12,2.25)) for q in(-2.8,2.8)]; [S.box('szklo',(q-.01,-1.1,.3),(q+.01,.1,2.1)) for q in(-2.85,2.85)]; S.box('drewno_jasne',(-2.2,-.4,.42),(2.2,-.05,.47)); S.kolbox((-2.9,-.1,0),(2.9,.16,2.2))
    P=[(80,32),(81,20),(80.6,5),(80,-12),(78,-30),(76.5,-50)]
    for a,b in zip(P,P[1:]):
        a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); n=int(L/2.4)
        for i in range(n):
            p,q=a+(b-a)*i/n,a+(b-a)*(i+1)/n; z=float(z_ter(*p)); an=math.atan2(*(q-p)[::-1]); o=S.push(Tr(p[0],p[1],z)@Rz(an)); w=L/n; S.box('cegla',(-.18,-.18,-.4),(.18,.18,1.45)); S.box('piaskowiec',(-.23,-.23,1.45),(.23,.23,1.55)); S.box('cegla',(.18,-.12,-.4),(w-.18,.12,.4)); [S.box('zielona_farba',(.18,-.02,h),(w-.18,.02,h+.04)) for h in(.5,1.25)]; [S.box('zielona_farba',(.18+j*(w-.36)/14,-.01,.42),(.2+j*(w-.36)/14,.01,1.38)) for j in range(15)]; S.kolbox((0,-.15,0),(w,.15,1.8)); S.M=o
    # latarnia parkowa przy podjeździe, tablica
    for u,v in((44,41),(12.8,44),(60,52)): z=float(z_ter(u,v)); S.tocz('zelazo',[(.09,z-.2),(.09,z+.4),(.05,z+.5),(.04,z+3.4),(.1,z+3.45)],(u,v,0),8); S.elips('lampa_d',(u,v,z+3.65),(.2,.2,.22),12,7)
# ------------------------------------------- drzewa: warianty geometrii w układzie h=15, r=4.5
def wariant(typ,sd,blisko=True):
    S=Siatka(); R=np.random.default_rng(sd); S.kaw=typ; kn=5 if blisko else 3
    if typ=='lisc':
        S.rura('kora',[(0,0,-.3),(.03,0,.3),(.1,.05,2),(.0,.1,4.5),(-.1,0,8),(.1,.1,12)],[.42,.33,.27,.22,.13,.03],9 if blisko else 5); P=[]; 
        for i in range(17):
            t=i*2.39+R.uniform(-.3,.3); z=3.0+i*.55; L=(4.1-abs(z-6.5)*.33)*R.uniform(.75,1.05); d=np.array([math.cos(t),math.sin(t),.45+.05*i]); a=np.array([0,0,z]); b=a+d*L*[.5,.5,.5]; c=a+d*L*[.95,.95,.8]; 
            if blisko or i%2==0: S.rura('kora',[a,b,c],[.1,.06,.02],kn)
            for j in range(4 if blisko else 0): e=b+(c-b)*R.uniform(0,1)+R.normal(0,.7,3); S.rura('kora',[b+(c-b)*.3*j/2,e],[.03,.008],3,False)
            P+=[b,c,(b+c)/2]
        n=3600 if blisko else 420; C=np.array(P); q=C[R.integers(0,len(C),n)]+R.normal(0,.85,(n,3))*[1,1,.8]; m=n//2; f=R.normal(size=(m,3)); f/=np.linalg.norm(f,axis=1,keepdims=True); q[:m]=[0,0,8.8]+f*[4.1,4.1,5.3]*R.uniform(.74,1.0,(m,1)); q[:,2]=np.maximum(q[:,2],2.9+R.uniform(0,.8,n)); N=q-np.array([0,0,7.5]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-6; karty(S,'liscie',q,N,.34 if blisko else .95,R); S.V[('lisc','liscie')][-1]+=(np.repeat(N,6,0),) if False else (); S.norm=np.repeat(N,6,0)
    else:
        S.rura('kora',[(0,0,-.3),(0,0,7),(0,0,14.8)],[.28,.17,.02],7); n=2300 if blisko else 420; z=15*(1-R.uniform(0,1,n)**.55*.93); t=R.uniform(0,2*PI,n); r=(15-z)/15*4.3*R.uniform(.35,1,n)+.1; q=np.stack([r*np.cos(t),r*np.sin(t),z-.12*r],1); N=np.stack([np.cos(t),np.sin(t),np.full(n,.35)],1); N/=np.linalg.norm(N,axis=1,keepdims=True); karty(S,'igly',q,N*[.4,.4,1]+[0,0,.8],.55 if blisko else 1.15,R); S.norm=np.repeat(N,6,0)
    return S
