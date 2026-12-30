"""Willa pałacowa (ul. Główna 2b) i pawilon parkowy: ściany z rzutów w kartach NID, dach z LiDAR, detal ze zdjęć z 2000 r., wnętrza wspólne z filmu z 2023 r.
Moduł działa w osobnym procesie: podmienia tablice sal i otworów pałacu na własne, żeby użyć tych samych narzędzi do ścian, okien i drzwi."""
from okolica import *
DW_=json.load(open(ROOT+'/model/dane/willa.json',encoding='utf8')); PO=DW_['poziomy']; KL=DW_['klatka']; KX,KY=KL['srodek']; KR=KL['r']; EX,EY,ER=KL['zewn']; WX0,WY0,WX1,WY1=KL['dusza']; WR=(WX1-WX0)/2; WC=(WX0+WX1)/2
F0,F1,F2=PO['parter'],PO['pietro'],PO['poddasze']; KAT_W=UKL_W[1]
YH0,YH1=10.3,10.4   # skraj stropu nad prawym biegiem: parter, piętro
T,P_,CI='tynk_wil','profil_wil','dach_wil'
XR0,XR1,YR=6.87,13.41,-.75   # ryzalit
def lukp(c,r,a,b,n): return [(c[0]+r*math.cos(t),c[1]+r*math.sin(t)) for t in np.radians(np.linspace(a,b,n))]
def rozwin(p):
    o=[]
    for q in p:
        if q=='luk0': o+=lukp((KX,KY),KR,0,math.degrees(math.acos((10.43-KX)/KR)),13)[1:]
        elif q=='luk1': o+=lukp((KX,KY),KR,0,180,21)[1:-1]
        elif q=='schowek': o=o[:-1]+lukp((KX,KY),KR,math.degrees(math.acos((10.28-KX)/KR)),math.degrees(math.acos((9.54-KX)/KR)),6)
        elif q=='zaokr': o+=lukp((8.0,10.23),1.32,0,-90,9)
        elif q=='zaokr2': o+=lukp((8.0,10.23),1.2,-90,0,9)[1:-1]
        else: o.append(tuple(q))
    return o
APS=lukp((EX,EY),ER,math.degrees(math.asin((12.77-EY)/ER)),180-math.degrees(math.asin((12.77-EY)/ER)),19); AX1,AX0=APS[0][0],APS[-1][0]
STREFA=sbox(KX-KR,8,KX+KR,KY).union(Point(KX,KY).buffer(KR,quad_segs=24)); DUSZA=sbox(WX0,WY0,WX1,WY1).union(Point(WC,WY0).buffer(WR,quad_segs=12)).union(Point(WC,WY1).buffer(WR,quad_segs=12))
def otwor(yh): return DUSZA.union(sbox(WX1,yh,14,12.1)).union(sbox(8,11.98,14,14)).intersection(STREFA)
DZIURA=[otwor(YH0),otwor(YH1)]
OKUL=[(math.radians(a),.36,.27,7.62) for a in(50,90,130)]   # trzy okulusy bębna klatki
WYW={'W0-HOL':dict(pod='gres_wil',sc=[(None,'biel')],osc_drzwi='biel'),'W1-HOL':dict(pod='lino_wil',sc=[(None,'biel')]),'W2-HOL':dict(pod='lino_wil',sc=[(None,'biel')]),
 'W1-KOR-N':dict(pod='deski_wil',sc=[(None,'biel')]),'W1-WC':dict(pod='plytki_wc_podl',sc=[(1.45,'plytki_wc'),(1.6,'pomaranczowy'),(2.05,'plytki_wc'),(None,'biel')])}
def przygotuj():
    ZP[:]=[F0,F1,F2]; ZS[:]=[PO['sufit0'],PO['sufit1'],PO['sufit2']]; SALE.clear(); KAW.clear(); WY.update(WYW)
    for f in range(3):
        for k,v in DW_[f'sale{f}'].items(): SALE[k]=dict(f=f,p=ccw(rozwin(v[0])),z0=ZP[f],z1=ZS[f],kod=k); KAW[k]=f'w{f}'; POM[k]=tuple(v[1:4])
    STRONY[:]=[(k,s['f'],krawedzie(s['p']),1) for k,s in SALE.items()]
    ob=[(0,0),(XR0,0),(XR0,YR),(XR1,YR),(XR1,0),(21.44,0),(21.44,12.77)]+APS+[(0,12.77)]; ZEWN[:]=[('ext',None,krawedzie(ob),-1),('portyk',0,[(np.array([XR0,0.]),np.array([XR1,0.]))],-1)]; OTW[:]=[]
    for o in DW_['otwory']:
        o=dict(o); o.setdefault('luk',0); f=o['f']
        if o['kind']=='window': o['wew']=o['w']+(.26 if o['w']>.6 else .16)
        else: st=o['styl']; o['z']=[ZP[f],ZP[f]+st[2]]; o['luk']=st[3]; o['wew']=o['w']
        OTW.append(przypisz(o))
# ------------------------------------------------ schody kręte
class Kreta:
    """20 (18) podniesień z linii stopni na rzucie; wewnętrzne końce zabiegu rozłożone równo na obwodzie duszy"""
    def __init__(s,L,prost,ys,z0,z1):
        s.n=len(L); s.h=(z1-z0)/s.n; s.z0=z0; s.O=np.array(L,float); s.O[:,0]=np.where(s.O[:,1]<11.95,np.maximum(s.O[:,0],12.68)*(s.O[:,0]>11)+9.30*(s.O[:,0]<11),s.O[:,0])
        m=s.n-prost; dl=(WY1-ys)+math.pi*WR+(WY1-11.98); s.I=np.array([[WX1,y] for _,y in L[:prost]]+[s.wew(ys,dl*i/(m-1)) for i in range(m)])
    @staticmethod
    def wew(ys,q):
        a=WY1-ys
        if q<=a: return [WX1,ys+q]
        q-=a
        if q<=math.pi*WR: return [WC+WR*math.cos(q/WR),WY1+WR*math.sin(q/WR)]
        return [WX0,WY1-(q-math.pi*WR)]
    def pole(s,i): 
        a,b,c,d=s.I[i],s.O[i],s.O[i+1],s.I[i+1]; e=lambda p,q:q+(q-p)*.35; return Polygon([a,e(a,b),e(d,c),d]).buffer(0).intersection(STREFA).difference(DUSZA)
    def spod(s,x,y):
        """rzędna podsufitki pod biegiem w punkcie (x,y) albo None"""
        p=np.array([x,y])
        for i in range(s.n-1):
            k=[]
            for j in(i,i+1): d=s.O[j]-s.I[j]; d/=np.linalg.norm(d); k.append((-d[1]*(p-s.I[j])[0]+d[0]*(p-s.I[j])[1])*-1)
            # odległość od linii i (dodatnia za nią) i od linii i+1
            a,b=-k[0],k[1]
            if a>=-1e-6 and b>=-1e-6 and np.dot(p-s.I[i],s.O[i]-s.I[i])>-.05: return s.z0+(i+a/(a+b+1e-9))*s.h-.13
        return None
    def buduj(s,S,m='drewno_schody',nadst=(),n0=0):
        S.koliduje=True
        for i in range(s.n):
            z=s.z0+(i+1)*s.h; a,b=s.I[i],s.O[i]; bb=b if i==0 or b[1]<11.95 else a+(b-a)*1.015; q=z-(.045 if i<s.n-1 else 0); S.poly(m,[(a[0],a[1],z-s.h),(a[0],a[1],q),(bb[0],bb[1],q),(bb[0],bb[1],z-s.h)][::-1])
            if i==s.n-1: break
            P=s.pole(i); P=max(P.geoms,key=lambda g:g.area) if hasattr(P,'geoms') else P; P=P.union(Polygon([a,b,b+s._cof(i)*.03,a+s._cof(i)*.03]).buffer(0)) if 0 else P
            if i<len(nadst): P=unary_union([P,nadst[i]])
            S.wyciag(m,shapely.geometry.polygon.orient(P if P.geom_type=='Polygon' else max(P.geoms,key=lambda g:g.area)),(0,0,z),(1,0,0),(0,1,0),.045); d=(b-a)/np.linalg.norm(b-a); nn=np.array([d[1],-d[0]]); nn=nn if np.dot(nn,s.I[max(i-1,0)]+s.O[max(i-1,0)]-a-b)>0 or i==0 and nn[1]<0 else -nn
            S.rura(m,[(a[0]+nn[0]*.012,a[1]+nn[1]*.012,z-.022),(b[0]+nn[0]*.012-d[0]*.02,b[1]+nn[1]*.012-d[1]*.02,z-.022)],.022,6)
        G=[[(*(I*(1-t)+(I+(Q-I)*1.01)*t),s.z0+i*s.h-.13) for t in np.linspace(0,1,5)] for i,(I,Q) in enumerate(zip(s.I,s.O))]; S.siec('sufit',G); S.koliduje=False
    def os_(s,od=0.):
        """łamana wzdłuż duszy z rzędną nosków stopni"""
        L=[]
        for i in range(s.n-1):
            for t in np.linspace(0,1,4)[:-1]:
                q=s.I[i]*(1-t)+s.I[i+1]*t; 
                if q[1]>WY1: v=q-[WC,WY1]; q=np.array([WC,WY1])+v/np.linalg.norm(v)*WR
                L.append((q[0],q[1],s.z0+(i+1+t)*s.h))
        L.append((*s.I[-1],s.z0+s.n*s.h)); return np.array([p for p in L if p[1]>=od or p[0]<WC])
def policzek(S,P,d0=-.34,d1=.05,gr=.055,m='drewno_schody'):
    """belka policzkowa z rokokowym ornamentem (il. 17-19 karty), P po krawędzi duszy; gr w stronę biegu"""
    P=np.asarray(P,float); t=np.gradient(P[:,:2],axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; n=np.stack([t[:,1],-t[:,0]],1)*gr; G=[[(*p[:2],p[2]+d0),(*p[:2],p[2]+d1),(*(p[:2]+q),p[2]+d1),(*(p[:2]+q),p[2]+d0)] for p,q in zip(P,n)]; S.siec(m,G,zamk_j=True)
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]
    for z in(d0+.03,d1-.03): S.rura(m,[(p[0]-q[0]/gr*.008,p[1]-q[1]/gr*.008,p[2]+z) for p,q in zip(P,n)],.018,5)
    for k,x in enumerate(np.arange(.15,l[-1],.21)):
        p=[np.interp(x,l,P[:,j]) for j in range(3)]; q=[np.interp(x,l,n[:,j])/gr for j in range(2)]; 
        for j in range(3): S.elips(m,(p[0]-q[0]*.006,p[1]-q[1]*.006,p[2]+(d0+d1)/2+.05*math.sin(k*1.9+j*2.1)),(.035,.035,.03+.012*((k+j)%2)),6,4)
def tralka(S,m,p,h,r=.021,k=5.5,n=7):
    """tralka skręcona"""
    Z=np.linspace(.12,.86,17); G=[[(p[0]+(r+.008*math.cos(2*(a-k*z*2*PI/2)))*math.cos(a),p[1]+(r+.008*math.cos(2*(a-k*z*2*PI/2)))*math.sin(a),p[2]+z*h) for a in np.arange(n)*2*PI/n] for z in Z]; S.siec(m,G,zamk_j=True,odwr=True)
    S.box(m,(p[0]-r*1.15,p[1]-r*1.15,p[2]),(p[0]+r*1.15,p[1]+r*1.15,p[2]+.12*h),pomin='d'); S.box(m,(p[0]-r*1.15,p[1]-r*1.15,p[2]+.86*h),(p[0]+r*1.15,p[1]+r*1.15,p[2]+h),pomin='g')
def porecz(S,P,h=.92,co=.185,m='drewno_schody',tr=True,podst=.05):
    P=np.asarray(P,float); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]; n=max(1,int(round(l[-1]/co))); f=lambda x:np.array([np.interp(x,l,P[:,j]) for j in range(3)])
    S.rura(m,P+[0,0,h],.036,8); S.rura(m,P+[0,0,h-.045],.028,6)
    if tr:
        for i in range(n+1): p=f(l[-1]*i/n); tralka(S,m,p+[0,0,podst],h-.06-podst)
    o=S.koliduje; S.koliduje=True; L,V=S.L,S.V; S.L,S.V={},{}
    for a,b in zip(P[:-1],P[1:]): S.poly('x',[a,b,b+[0,0,1.05],a+[0,0,1.05]])
    S.L,S.V=L,V; S.koliduje=o
def schody_w(S):
    m='drewno_schody'; A=Kreta(DW_['linie0'],7,11.02,F0,F1); B=Kreta(DW_['linie1'],6,11.3,F1,F2)
    sl=(11.42,9.62); S.kaw='w0'; A.buduj(S,m,[Point(sl).buffer(.52).intersection(sbox(10,9.05,WX1+.02,11)),Point(sl).buffer(.34).intersection(sbox(10,9.2,WX1+.02,11)),Point(sl).buffer(.17).intersection(sbox(10,9.4,WX1+.02,11))])
    q=A.os_(); policzek(S,q[3:]); po=q[(np.arange(len(q))>=5)]; porecz(S,po)
    # słupek początkowy: cokół, gruby skręcony trzon, rzeźbiona głowica (il. 17)
    z=F0+2*A.h; S.tocz(m,[(.13,-.3),(.13,.18),(.15,.2),(.15,.24),(.1,.27)],(*sl,z),14); G=[[(sl[0]+(.075+.02*math.cos(2*(a-t*9)))*math.cos(a),sl[1]+(.075+.02*math.cos(2*(a-t*9)))*math.sin(a),z+.27+t*.62) for a in np.arange(12)*PI/6] for t in np.linspace(0,1,20)]; S.siec(m,G,zamk_j=True,odwr=True)
    S.tocz(m,[(.08,.89),(.12,.92),(.12,.95),(.09,.97),(.125,1.2),(.14,1.24),(0,1.27)],(*sl,z),8); S.kolbox((sl[0]-.12,sl[1]-.12,F0),(sl[0]+.12,sl[1]+.12,z+1.2))
    S.kaw='w1'; B.buduj(S,m); q=B.os_(); policzek(S,q[2:]); g=np.array([p for p in q if not(p[0]>WC and p[1]<WY0)]); S.kaw='w1'
    def kon(z,g0=None):   # poręcz wokół duszy na podeście: prosto, półkole południowe
        e=.014; L=[(WX0+e,11.98,z),(WX0+e,11.0,z),(WX0+e,WY0,z)]+[(WC-(WR-e)*math.cos(t),WY0-(WR-e)*math.sin(t),z) for t in np.linspace(0,PI,11)[1:]]; return np.array(L)
    K=kon(F1); z2=g[0][2]; t=np.linspace(0,1,8); K[-8:,2]+=(z2-F1-.02)*t**2; policzek(S,kon(F1),-.40,.03); porecz(S,np.r_[K,g])
    S.kaw='w2'; K=kon(F2); policzek(S,kon(F2),-.36,.03); porecz(S,np.r_[K,[(WX1,YH1,F2),(12.62,YH1,F2)]])
    S.box(m,(WX1,YH1-.05,F2-.32),(12.67,YH1+.01,F2+.03)); S.kaw='w1'; S.box('sufit',(WX1,YH0-.01,F1-.35),(12.67,YH0+.01,F1),pomin='wedg')
    return A,B
# ------------------------------------------------ ściany, stropy
def mury_w(S,A,B):
    def gora(k,x,y):
        if k=='W0-HOL':
            if y>YH0 and (x>12.6 or y>KY+.001 and x>10.44): return F1
            if y>11.98: return min(F1,(A.spod(min(x,WX0-.02),y) or 3.6)+.07)
        if k=='W0-SCH' and y>11.98: return min(F1,(A.spod(x,y) or A.spod(x+.1,y-.05) or 3.6)+.07)
        if k=='W1-HOL' and (y>YH1 and x>12.6 or y>KY): return F2
        return SALE[k]['z1']
    def dol(k,x,y):
        if k=='W1-HOL' and y>11.98 and x<10.45: return min(F1,(A.spod(x+.03,y-.02) or 3.5)+.05)
        return SALE[k]['z0']
    for k,s in SALE.items():
        S.kaw=KAW[k]; W=WYK(k); S.koliduje=True; dl=0.; st=k in('W0-HOL','W0-SCH','W1-HOL')
        for a,b in krawedzie(s['p']):
            L=np.linalg.norm(b-a); d=(b-a)/L; dl+=L; t=np.unique(np.r_[0,1,np.linspace(0,1,max(2,int(L/.12)))]) if st and max(a[1],b[1])>10 else np.array([0,1.])
            if len(t)>2 and abs(d[1])>.5: t=np.unique(np.r_[t,[c for y in(YH0,YH1,11.98) for c in((y-a[1])/(b-a)[1]-1e-4,(y-a[1])/(b-a)[1]+1e-4) if 0<c<1]])
            Q=[a+(b-a)*q for q in t]; full=Polygon([(q*L,dol(k,*p)) for q,p in zip(t,Q)]+[(q*L,gora(k,p[0],max(p[1],KY+.001) if k=='W1-HOL' and max(a[1],b[1])>KY+.01 and min(a[1],b[1])>KY-.01 else p[1])) for q,p in list(zip(t,Q))[::-1]]).buffer(0)
            for o,P in wyciecia(k,s['f'],a,b,s['z0'],s['z1']): full=full.difference(P)
            if k=='W2-HOL': full=okulusy(full,a,b)
            zz=min(dol(k,*p) for p in Q)
            for top,mat in W['sc']:
                g=99 if top is None else s['z0']+top; band=full.intersection(sbox(-1,zz,L+1,g)); zz=g; band=affinity.scale(band,-1,1,origin=(L/2,0)); S.arkusz(mat,band,(b[0],b[1],0),(-d[0],-d[1],0),(0,0,1),wzdl=(0,0,1),uv=(lambda q,c=dl,t=S.tex(mat):np.stack([(c-q[:,0])/t,q[:,1]/t],1)) if st else None)
        pol=Polygon(s['p']); f=s['f']; S.arkusz(W['pod'],pol.difference(DZIURA[f-1]) if f else pol,(0,0,s['z0']),(1,0,0),(0,1,0),obr=W.get('obr',0)); S.koliduje=False
        if f==0 and pol.centroid.x>13: klein(S,s)
        else: S.arkusz('sufit',affinity.scale(pol.difference(DZIURA[f]) if f<2 else pol,1,-1,origin=(0,0)),(0,0,s['z1']),(1,0,0),(0,-1,0))
    for f in(0,1):   # krawędzie stropów wokół duszy i nad biegami
        S.kaw='w1' if f==0 else 'w2'; c=np.asarray(shapely.geometry.polygon.orient(DZIURA[f]).exterior.coords)[:-1]
        for a,b in zip(c,np.roll(c,-1,0)):
            m=Point((a+b)/2)
            if STREFA.exterior.distance(m)<.03: continue
            S.poly('sufit',[(*b,ZS[f]),(*a,ZS[f]),(*a,ZP[f+1]),(*b,ZP[f+1])])
def klein(S,s):
    """strop odcinkowy na belkach stalowych (linie i łuki na rzucie parteru)"""
    x0,y0,x1,y1=Polygon(s['p']).bounds; Y=[y0]+[y for y in(1.82,3.03,4.25,5.33,6.47,7.7,8.92,10.05,11.17) if y0+.15<y<y1-.15]+[y1]; z=s['z1']
    for a,b in zip(Y,Y[1:]):
        w=.13*min(1,((b-a)/1.15)**2); S.siec('sufit',[[(x,a+(b-a)*t,z-.13+w*4*t*(1-t)) for t in np.linspace(0,1,9)] for x in np.linspace(x0-.02,x1+.02,max(2,int(x1-x0)+1))],odwr=True)
    for y in Y[1:-1]: S.box('sufit',(x0,y-.05,z-.15),(x1,y+.05,z-.125),pomin='g')
def przekroj(th,a,Cx,Cy,R):
    """punkt łuku (środek C, promień R) na prostej równoległej do kierunku th, odsuniętej o a od osi przez środek klatki"""
    d=np.array([math.cos(th),math.sin(th)]); t=np.array([-d[1],d[0]]); T_=np.dot([KX,KY],t)+a; b=T_-np.dot([Cx,Cy],t); return np.array([Cx,Cy])+t*b+d*math.sqrt(max(R*R-b*b,0))
def okulusy(full,p,q,Cz=None):
    e=q-p; L=np.linalg.norm(e); e=e/L
    for th,a,b,z in OKUL:
        d=np.array([math.cos(th),math.sin(th)]); t=np.array([-d[1],d[0]]); et=np.dot(e,t)
        if abs(et)<.3 or np.dot((p+q)/2-[KX,KY],d)<.5: continue
        c=(np.dot([KX,KY],t)-np.dot(p,t)); full=full.difference(Polygon([((c+a*math.cos(u))/et,z+b*math.sin(u)) for u in np.linspace(0,2*PI,33)[:-1]]))
    return full
def okulus_osc(S):
    for th,a,b,z in OKUL:
        U=np.linspace(0,2*PI,33)[:-1]; W=np.array([[*przekroj(th,a*math.cos(u),KX,KY,KR),z+b*math.sin(u)] for u in U]); E=np.array([[*przekroj(th,a*math.cos(u),EX,EY,ER),z+b*math.sin(u)] for u in U]); d=np.array([math.cos(th),math.sin(th),0]); c=W.mean(0)*.35+E.mean(0)*.65; M=W+((c-W)@d)[:,None]*d
        S.kaw='w2'; S.siec('biel',[W,M],zamk_j=True,odwr=False); S.kaw='wext'; S.siec(P_,[M,E],zamk_j=True,odwr=False); n=np.array([d[1],-d[0],0]); S.arkusz('szklo_okno',elipsa(0,0,a,b,32),c,-n,(0,0,1),detal=True)
        for k in(1.,): S.rura('rama_biala',np.r_[M,M[:1]]+0,.03,6,False)
        S.rura('rama_biala',[c-n*a,c+n*a],.014,5); S.rura('rama_biala',[c-[0,0,b],c+[0,0,b]],.014,5); S.rura(P_,np.r_[E,E[:1]]+d*.02+(np.r_[E,E[:1]]-E.mean(0))*.12,.05,6,False)
# ------------------------------------------------ okna
def rama_o(o):
    s=0 if czy_zewn(o['str'][0][1]) else 1; de=strona_g(o,s,o['a']); return s,de,{(0,0):'S',(0,1):'N',(1,0):'W',(1,1):'E'}[(o['ax'],s)]
def lic(S,o):
    """układ lica przy otworze: x wzdłuż ściany (0 = oś otworu), lico patrzy w -y"""
    s,de,k=rama_o(o); return naw(S,*((o['a'],de) if o['ax']==0 else (de,o['a'])),0,k)
def okno_w(S,o):
    s,de,k=rama_o(o); inn=o['str'][1-s][1]; g=rama_glab(o); w=o['w']; z0,z1=o['z']; wi=o['wew']; ob=Polygon(luk(w,z0,z1,o['luk'],12)); W=WYK(inn); r=.05; balk=o.get('balkon')
    S.kaw='wext'; a_=(rampl(o,0),lambda a:g) if s==0 else (lambda a:g,rampl(o,1)); loft(S,P_,o,a_[0],w,(0,0),a_[1],w,(0,0))
    S.kaw=KAW[inn]; dz=(0,.06); mi=W.get('oscieze','biel'); S.koliduje=bool(balk)
    if s==0: loft(S,mi,o,lambda a:g,w,(0,0),rampl(o,1),wi,dz,mat_dol='biale_tw')
    else: loft(S,mi,o,rampl(o,0),wi,dz,lambda a:g,w,(0,0),mat_dol='biale_tw')
    S.koliduje=False; S.kaw='wext'; X=(1,0,0) if o['ax']==0 else (0,1,0); kol=1 if w<.62 else 2; pz=[z0+r,z1-r]
    if o.get('poprzeczka'): pz=[z0+r,z0+(z1-z0)*.68,z1-r]
    cw=(w-2*r)/kol; L=[sbox(-w/2+r+i*cw+(.055 if kol>1 or 1 else 0),pz[j]+.055,-w/2+r+(i+1)*cw-.055,pz[j+1]-.055) for i in range(kol) for j in range(len(pz)-1)]; U=unary_union(L).intersection(ob.buffer(-r-.05,join_style=2)); mr='rama_biala'
    wykroj(S,mr,o,ob.difference(ob.buffer(-r,join_style=2)),g,.09); wykroj(S,mr,o,ob.buffer(-r+.004,join_style=2).difference(U),g,.055); S.arkusz('szklo_okno',U,pt(o,o['a'],g,0),X,(0,0,1),detal=True); S.kolbox(pt(o,o['a']-w/2,g-.05,z0),pt(o,o['a']+w/2,g+.05,z1))
    if not balk: S.kaw=KAW[inn]; di=strona_g(o,1-s,o['a']); q=1 if s==0 else -1; S.box('biale_tw',pt(o,o['a']-wi/2-.04,di-q*.12,z0-.04),pt(o,o['a']+wi/2+.04,di+q*.05,z0+.003))
    S.kaw='wext'
    if o['str'][s][1]!='ext': return
    with lic(S,o):   # opaska: płaska rama, ciemniejszy profil na obwodzie, podokiennik (il. 12)
        if o['id'].startswith('W0-O8'): return
        op=ob.buffer(.15,join_style=2) if not balk else ob.buffer(.15,join_style=2).intersection(sbox(-9,z0,9,99)); lico(S,P_,op.difference(ob),-.03,.05); lico(S,P_,op.difference(op.buffer(-.045,join_style=2)),-.055,.06)
        if not balk: S.box('blacha',(-w/2+.005,-.075,z0-.012),(w/2-.005,.1,z0+.006))
        if not balk and z0>F1: S.wyciag(P_,Polygon([(-.075,z1+.02),(.075,z1+.02),(.1,z1+.25),(-.1,z1+.25)]),(0,-.13,0),(1,0,0),(0,0,1),.14)   # zwornik sięgający gzymsu (il. 1)
# ------------------------------------------------ elewacje
def szczyt_o():
    """prawa połowa sylwety szczytu: (odległość od osi, z). Wysokości: trafienia LiDAR w koronę ściany; kształt: fotografia 11 z karty"""
    return SPLYW+[(1.5,10.22),(1.5,10.42),(1.44,10.44),(1.27,10.55),(1.1,10.68),(.98,10.84),(.93,11.0)]+SKLON
SPLYW=[(2.62,8.14),(2.4,8.3),(2.2,8.55),(2.06,8.85),(1.96,9.2),(1.88,9.6),(1.81,9.88),(1.72,10.07),(1.6,10.18)]
SKLON=[(.98,11.02),(.98,11.44),(.86,11.5),(.76,11.63),(.7,11.8),(.63,11.98),(.51,12.15),(.35,12.27),(.18,12.34),(0,12.36)]
GX=10.13
OC=[(9.27,8.35),(10.98,8.35),(GX,9.55)]   # okulusy szczytu: wysokości z fotografii 1 i 10 oraz kadru z filmu
GG=.68   # grubość ściany szczytu: LiDAR trafia w jej koronę od lica (-0,75) do ok. -0,07
def obramienie_w(S):
    """portfenetr: opaska, belkowanie na konsolkach, przerwany naczółek odcinkowy i kartusz (il. 10; skala z szerokości otworu)"""
    m='kartusz_wil'
    for sg in(-1,1):
        b=lambda x0,x1,g,z0,z1: S.box(P_,(GX+sg*x0,YR-g,z0),(GX+sg*x1,YR,z1),pomin='n')
        b(.79,1.0,.05,F1,6.42); b(1.0,1.1,.11,F1,6.42); b(.72,1.04,.2,6.52,6.72); b(.62,1.12,.27,6.72,6.79); b(.6,1.16,.32,6.79,6.88)
        for x in(.8,.96): S.elips(P_,(GX+sg*x,YR-.2,6.63),(.055,.035,.075),7,5)
        Q=[(sg*x,z) for x,z in [(1.3,6.88),(1.3,7.0),(1.08,7.0)]+[(1.32*math.cos(t),6.14+1.32*math.sin(t)) for t in np.linspace(math.acos(1.0/1.32),math.acos(.4/1.32),9)]+[(1.12*math.cos(t),6.14+1.12*math.sin(t)) for t in np.linspace(math.acos(.36/1.12),math.acos(.82/1.12),7)]]
        lico(S,P_,affinity.translate(Polygon(Q).buffer(0),GX,0),YR-.26,.26); q=[(GX+x,YR-.27,z) for x,z in Q[2:12]]; S.rura('blacha',[(GX+sg*1.31,YR-.27,7.0)]+q,.022,6)
    S.box(P_,(GX-1.1,YR-.05,6.27),(GX+1.1,YR,6.42),pomin='n'); S.box(P_,(GX-1.12,YR-.12,6.42),(GX+1.12,YR,6.52),pomin='n')
    lico(S,P_,Polygon([(GX+x,z) for x,z in [(-.8,6.52),(.8,6.52),(.8,6.95),(.4,7.2),(-.4,7.2),(-.8,6.95)]]),YR-.03,.03)
    # kartusz: gładka wypukła tarcza w rollwerku, muszla u góry, woluty po bokach, akant u dołu
    pl=[(0,7.52),(.2,7.5),(.3,7.38),(.46,7.36),(.52,7.2),(.42,7.02),(.38,6.84),(.4,6.74),(.26,6.6),(.12,6.5),(0,6.46)]
    lico(S,m,Polygon([(GX+x,z) for x,z in pl]+[(GX-x,z) for x,z in pl[::-1][1:-1]]),YR-.3,.3); y=YR-.3
    n=20; tar=lambda k,dy:[(GX+k*(.27-.07*max(0,-math.sin(t)))*math.cos(t),y-dy,7.08+k*.34*math.sin(t)) for t in np.arange(n)*2*PI/n]
    S.siec(P_,[tar(k,.02+.1*math.sqrt(max(0,1-k*k))) for k in(1,.93,.8,.6,.35,.02)],zamk_j=True,odwr=True); S.rura(m,tar(1.06,.02)+tar(1.06,.02)[:1],.035,7,False)
    for i in range(7):   # muszla
        t=PI*(.1+.8*i/6); S.elips(m,(GX+.13*math.cos(t),y-.03,7.55+.13*math.sin(t)),(.055,.07,.11 if 1<i<5 else .075),7,5)
    S.elips(m,(GX,y-.05,7.5),(.17,.09,.08),10,6)
    for sg in(-1,1):
        w=lambda x,z,r0,r1,a0,ob,g,k=1: S.rura(m,[(a,y-.03,b) for a,b in spir(GX+sg*x,z,r0,r1,a0,ob,20,k=sg*k)],np.linspace(g,g*.55,20),6)
        w(.47,7.3,.13,.03,-PI/2,1.4,.045); w(.64,7.42,.1,.025,PI,-1.3,.035); w(.5,6.62,.09,.02,PI,1.3,.035)
        S.rura(m,[(GX+sg*x,y-.03,z) for x,z in((.38,7.16),(.36,7.0),(.33,6.86),(.36,6.72),(.42,6.62))],(.03,.05,.055,.05,.03),7)
        for li,g in(([(0,6.33),(.1,6.4),(.17,6.5),(.27,6.55),(.38,6.52)],.05),([(0,6.45),(.08,6.56),(.17,6.66),(.28,6.7),(.38,6.67)],.055),([(0,6.58),(.08,6.7),(.16,6.78),(.26,6.8)],.05)): S.rura(m,[(GX+sg*x,y+.05,z) for x,z in li],[g,g*1.3,g*1.15,g*.9,g*.5][:len(li)],7)   # liście akantu
    lico(S,m,Polygon([(GX-.3,6.6),(GX-.12,6.38),(GX,6.29),(GX+.12,6.38),(GX+.3,6.6)]),YR-.2,.2)
def elewacje(S):
    S.kaw='ext'; S.koliduje=True; ark=[(8.852,1.903),(11.549,1.903)]; zc=3.24
    A_=[affinity.translate(Polygon(luk(w,-.5,zc,w/2-.001,16)),c,0) for c,w in ark]
    for a,b in ZEWN[0][2]:
        L=np.linalg.norm(b-a); d=(b-a)/L; m=(a+b)/2; aps=m[1]>12.8; top=8.04 if aps else 6.9; full=sbox(0,-.5,L,top)
        for f in(0,1):
            for o,P in wyciecia('ext',f,a,b,0,9): full=full.difference(P)
        fr=abs(m[1]-YR)<.01
        if fr:
            for q in A_: full=full.difference(affinity.translate(q,-a[0],0))
        if aps: full=okulusy(full,a,b)
        S.arkusz(T,full,(a[0],a[1],0),(d[0],d[1],0),(0,0,1))
    # nisze parteru: łuk, ściana tylna, posadzka
    for i,(c,w) in enumerate(ark):
        P=luk(w,F0,zc,w/2-.001,16); P=P[1:]+P[:1]; S.siec(T,[[(c+x,y,z) for x,z in P] for y in(YR,-.375,0)],odwr=True); tyl=affinity.translate(Polygon(luk(w,F0,zc,w/2-.001,16)),c,0)
        for o in OTW:
            if o['str'][0][1]=='portyk': tyl=tyl.difference(Polygon(obrys_otw(o,o['w'])))
        S.arkusz(T,tyl,(0,0,0),(1,0,0),(0,0,1)); S.box('granit',(c-w/2,YR,-.3),(c+w/2,0,F0),pomin='dnwe')
    z=.04; h=(F0-z)/2
    for i,(y0,y1) in enumerate(((-1.6,-1.2),(-1.2,YR))): S.box('granit',(7.08,y0,-.3),(13.25,y1 if i else YR,z+(i+1)*h),pomin='d')
    S.koliduje=False; S.box('blacha',(8.96-.86,-.09,1.255),(8.96+.86,.03,1.28)); S.wyciag(T,Polygon([(-.09,3.02),(.09,3.02),(.12,3.2),(-.12,3.2)]),(8.852,-.1,0),(1,0,0),(0,0,1),.1)   # parapet i zwornik w niszy okiennej (il. 8)
    S.box('zelazo',(18.62,-.056,.13),(19.45,-.04,.73)); [S.box('zelazo',(18.62,-.09,z),(19.45,-.05,z+.03)) for z in np.arange(.16,.7,.09)]   # żaluzja okienka piwnicy (il. 12)
    for a,b in((7.08,7.73),(9.91,10.51),(12.62,13.25)):   # murki schodów z wolutowymi konsolami (il. 8, 9)
        S.koliduje=True; S.box('piaskowiec',(a,-1.62,-.3),(b,YR,.66),pomin='d'); S.koliduje=False; S.box('piaskowiec',(a-.05,-1.68,.66),(b+.05,YR,.75)); c=(a+b)/2
        if a==9.91: continue   # na środkowym murku konsoli nie ma (il. 8)
        P=Polygon([(0,.75),(.62,.75),(.6,.86),(.42,.88),(.27,.95),(.18,1.08),(.14,1.25),(0,1.25)]); S.wyciag('piaskowiec',affinity.scale(P,-1,1,origin=(0,0)),(c+.17,YR,0),(0,1,0),(0,0,1),.34,tyl=True); S.box('piaskowiec',(c-.2,YR-.18,1.25),(c+.2,YR,1.31)); S.rura('piaskowiec',[(c-.18,YR-.52,.84),(c+.18,YR-.52,.84)],.085,10)
    with naw(S,8.852,-.12,F0,'S'):   # kamienna ławka w niszy (il. 8)
        for x in(-.62,.62): S.box('piaskowiec',(x-.08,-.32,0),(x+.08,0,.4))
        S.box('piaskowiec',(-.85,-.36,.4),(.85,.02,.46)); S.kolbox((-.85,-.36,0),(.85,0,.46))
    S.rura('zelazo',[(11.549,YR+.3,zc),(11.549,YR+.3,zc-.06)],.012,5); S.tocz('zelazo',[(.02,.42),(.1,.36),(.12,.34),(.09,.05),(.05,0),(0,-.02)],(11.549,YR+.3,zc-.46),6); S.elips('lampa_d',(11.549,YR+.3,zc-.27),(.07,.07,.12),8,5)
    # boniowanie ryzalitu: ryte spoiny, wysokości i układ z fotografii 8, 10 i 12 oraz kadru z filmu (7,6 s)
    r='rowek'; ryte=lambda G,y: S.arkusz(r,unary_union(G).buffer(.0065,cap_style=2),(0,y-.004,0),(1,0,0),(0,0,1),detal=True); H_=(3.28,2.9,2.5,2.13,1.75,1.36,.98,.77); G=[]; ms=(ark[0][0]+ark[1][0])/2
    for c,w in ark:
        R=w/2; zs=zc-R
        for sg in(-1,1):
            sr=(c<ms)==(sg>0); kr=ms if sr else(XR0 if sg<0 else XR1)
            for a_ in(12,25.5,39,52.5,66,80):
                co,si=math.cos(math.radians(a_)),math.sin(math.radians(a_)); p=(c+sg*R*co,zs+R*si); do=lambda z:(p[0]+sg*(z-p[1])*co/si,z)
                q=[p,do(3.6)] if a_>50 else [p,do(3.28),(kr,3.28)] if a_==39 else ([p,(kr,2.9)] if sr else [p,(p[0]+sg*.4,2.9),(kr,2.9)]) if a_==25.5 else [p,(kr,2.55 if sr else p[1])]
                G.append(LineString(q)); S.rura(r,[(c+sg*(R-.001)*co,y,zs+(R-.001)*si) for y in(YR,-.002)],.006,4,False)
            for z in H_[3:-1]: S.rura(r,[(c+sg*(R-.001),y,z) for y in(YR,-.002)],.006,4,False)
    for x0,x1 in((XR0,ark[0][0]-ark[0][1]/2),(ark[0][0]+ark[0][1]/2,ark[1][0]-ark[1][1]/2),(ark[1][0]+ark[1][1]/2,XR1)):
        G+=[LineString([(x0,z),(x1,z)]) for z in H_[3:-1]]+[LineString([((x0+x1)/2,H_[i]),((x0+x1)/2,H_[i+1])]) for i in(0,2,4,6)]
    ryte(G,YR); G=[]; Pp=szczyt_o(); SY=Polygon([(XR0,3.85),(XR0,8.08)]+[(GX-x,z) for x,z in Pp]+[(GX+x,z) for x,z in Pp[::-1]]+[(XR1,8.08),(XR1,3.85)]).buffer(0)
    pole=SY.buffer(-.18).difference(unary_union([sbox(GX-1.13,3.8,GX+1.13,6.6),sbox(0,6.47,20,6.96),Polygon([(GX-1.35,6.9),(GX+1.35,6.9),(GX+.62,7.55),(GX+.25,7.85),(GX-.25,7.85),(GX-.62,7.55)]),sbox(GX-1.9,10.2,GX+1.9,10.44),elipsa(GX,11.46,.36,.52)]+[elipsa(GX+q*1.32,9.98,.26,.26) for q in(-1,1)]+[elipsa(GX,20,.1,.1)]+[sbox(x-.02,4.4,x+.46,6.5) for x in(XR0,XR1-.44)]+[elipsa(x,z,.42,.34) for x,z in OC]))
    for i,z in enumerate(np.arange(4.0,11.3,.427)):
        G+=[LineString([(XR0,z),(XR1,z)])]+[LineString([(x,z),(x,z+.427)]) for x in np.arange(XR0+(.34 if i%2 else .68),XR1,.68)]
    ryte([g.intersection(pole) for g in G],YR)
    def rowki(k,x,y,L,okna,z0=.77,z1=3.6):
        """podziały tynku parteru według il. 12: pasy pod i nad oknami, a między nimi płycina ze ściętą górą"""
        O_=sorted((c,w/2+.15) for c,w,_ in okna); G=[LineString([(0,z),(L,z)]) for z in(1.3,2.7)]; m=[]
        for c,h in O_: G+=[LineString([(c+q*h,z0),(c+q*h,z1)]) for q in(-1,1)]
        for (a,_),(b,_) in zip(O_,O_[1:]): m.append(((a+b)/2,b-a>2.4))
        if O_: m+=[(q,True) for q in(O_[0][0]-1.5,O_[-1][0]+1.5) if .3<q<L-.3]
        else: m=[(q,True) for q in np.arange(.9,L-.4,1.64)]
        for q,p in m:
            G.append(LineString([(q,z0),(q,2.7 if p else z1)]))
            if p: G+=[LineString([(q+s*.41,z0),(q+s*.41,z1)]) for s in(-1,1)]+[LineString([(q-.41,3.19),(q-.23,3.39),(q+.23,3.39),(q+.41,3.19)])]
        pole=sbox(.02,z0,L-.02,z1).difference(unary_union([Point(-9,0).buffer(.01)]+[sbox(c-w/2-.15,z[0]-.15,c+w/2+.15,z[1]+.15) for c,w,z in okna]))
        with naw(S,x,y,0,k): ryte([g.intersection(pole) for g in G],0)
    ok=lambda ax,st,f=0:[(o['a'],o['w'],o['z']) for o in OTW if o['f']==f and o['kind']=='window' and o['ax']==ax and o['str'][st][1]=='ext']
    rowki('S',0,0,XR0,[q for q in ok(0,0) if q[0]<XR0]); prz=lambda O,f: [(f(a),w,z) for a,w,z in O]; rowki('S',XR1,0,21.44-XR1,prz([q for q in ok(0,0) if q[0]>XR1],lambda a:a-XR1)); rowki('N',21.44,12.77,21.44-AX1,prz([q for q in ok(0,1) if q[0]>AX1],lambda a:21.44-a)); rowki('N',AX0,12.77,AX0,prz([q for q in ok(0,1) if q[0]<AX0],lambda a:AX0-a)); rowki('W',0,12.77,12.77,prz(ok(1,0),lambda a:12.77-a)); rowki('E',21.44,0,12.77,ok(1,1))
    # cokół, gzyms międzypiętrowy, fryz pod okapem; bez apsydy, na której gzymsu międzypiętrowego nie ma (il. 16)
    obw=[(AX0,12.77),(0,12.77),(0,0),(XR0,0),(XR0,YR),(XR1,YR),(XR1,0),(21.44,0),(21.44,12.77),(AX1,12.77)]
    S.profil(P_,[(0,3.6),(.05,3.62),(.07,3.7),(.13,3.75),(.13,3.79),(0,3.83)],obw,-1); S.profil(P_,[(0,6.4),(.04,6.42),(.05,6.48),(.12,6.54),(.2,6.57),(.2,6.62)],obw[:5],-1); S.profil(P_,[(0,6.4),(.04,6.42),(.05,6.48),(.12,6.54),(.2,6.57),(.2,6.62)],obw[5:],-1)
    prz=[1e-3]; ck=[(0,-.4),(.05,-.4),(.05,.72),(.02,.76),(0,.76)]
    for sc in([(AX0,12.77),(0,12.77),(0,0),(XR0,0),(XR0,YR),(7.05,YR)],[(AX1,YR),(XR1,YR),(XR1,0),(21.44,0),(21.44,12.77),(AX1,12.77)]): S.profil('cokol_wil',ck,sc,-1)
    ap=[tuple(p) for p in APS]; i=[j for j,p in enumerate(ap) if abs(p[0]-EX)<1.15]; S.profil('cokol_wil',ck,ap[:i[0]+1],-1); S.profil('cokol_wil',ck,ap[i[-1]:],-1)
    S.profil(P_,[(0,6.62),(.06,6.66),(.1,6.8),(.2,6.9),(.2,6.97),(0,7.05)],[(AX1,12.9)]+ap[1:-1]+[(AX0,12.9)],-1); S.profil(P_,[(0,7.93),(.12,7.98),(.14,8.06),(0,8.08)],[(AX1,12.2)]+ap+[(AX0,12.2)],-1)
    # lizeny narożne z płycinami na piętrze (il. 1, 12-16)
    def lizena(k,x,y):
        with naw(S,x,y,0,k):
            for i in range(5): z=4.42+i*.416; S.box(P_,(0,-.05,z),(.42,.0,z+.375),pomin='n'); S.box(P_,(.09,-.085,z+.1),(.33,-.05,z+.275),pomin='n')
    for a in((('S',0.05,0),('S',20.97,0),('S',XR0+.05,YR),('S',XR1-.47,YR),('N',21.39,12.77),('N',.47,12.77),('N',AX0-.05,12.77),('N',AX1+.5,12.77),('W',0,.47),('W',0,12.72),('E',21.44,.05),('E',21.44,12.3))): lizena(*a)
    # balkon (rzut piętra: wygięta płyta; il. 10: pełna balustrada z owalnymi prześwitami na konsolach)
    f=lambda x:-1.55-.225*(1+math.cos(PI*np.clip((x-10.2)/1.35,-1,1))); X=np.linspace(8.13,12.3,25); O_=[(8.13,YR)]+[(x,f(x)) for x in X]+[(12.3,YR)]; S.koliduje=True; S.wyciag('kamien_wil',Polygon(O_),(0,0,F1),(1,0,0),(0,1,0),.17,tyl=True); S.profil('kamien_wil',[(0,3.44),(.1,3.5),(.1,3.58),(0,3.6)],O_[1:-1],-1); Xb=np.linspace(8.68,11.75,9); B_=[(8.21,YR),(8.21,-1.46)]+[(x,f(x)+.1) for x in Xb]+[(12.22,-1.46),(12.22,YR)]   # osiem owali między filarkami (il. 10)
    for i,(a,b) in enumerate(zip(B_,B_[1:])):
        a,b=np.array(a),np.array(b); L=np.linalg.norm(b-a); d=(b-a)/L; pl=sbox(0,F1,L,F1+.8); pel=i in(0,1,len(B_)-3,len(B_)-2); pl=pl if pel else pl.difference(elipsa(L/2,F1+.45,.115,.27)); S.wyciag('kamien_wil',pl,(a[0],a[1],0),(d[0],d[1],0),(0,0,1),.11,tyl=True)
        if not pel: S.rura('kamien_wil',[(*(a+d*(L/2+.145*math.cos(t))+np.array([d[1],-d[0]])*.008),F1+.45+.3*math.sin(t)) for t in np.linspace(0,2*PI,21)],.026,6,False)
    S.koliduje=False; S.profil('kamien_wil',[(-.15,F1+.8),(.05,F1+.8),(.07,F1+.86),(.05,F1+.93),(-.15,F1+.93),(-.15,F1+.8)],B_,-1); S.profil('kamien_wil',[(-.12,F1),(.04,F1),(.04,F1+.1),(0,F1+.13)],B_,-1)
    for x0 in(8.15,11.8):
        S.box('kamien_wil',(x0,-1.53,F1),(x0+.48,-1.29,F1+.8)); S.box('kamien_wil',(x0-.03,-1.56,F1),(x0+.51,-1.27,F1+.12)); S.box('kamien_wil',(x0+.12,-1.555,F1+.22),(x0+.36,-1.53,F1+.7),pomin='n'); S.elips('kamien_wil',(x0+.24,-1.56,F1+.52),(.08,.035,.12),8,5)
    for x in(8.86,11.56):   # krótkie konsole nad zwornikami arkad: ślimak u góry, zwężenie do łuku (il. 8, 10)
        P=Polygon([(0,3.6),(.52,3.6),(.52,3.56),(.38,3.45),(.22,3.38),(.12,3.31),(.08,zc),(0,zc)]); S.wyciag('kamien_wil',affinity.scale(P,-1,1,origin=(0,0)),(x+.15,YR,0),(0,1,0),(0,0,1),.3,tyl=True); S.rura('kamien_wil',[(x-.17,YR-.47,3.515),(x+.17,YR-.47,3.515)],.085,10); S.rura('kamien_wil',[(x-.16,YR-.12,3.27),(x+.16,YR-.12,3.27)],.035,8)
    obramienie_w(S)
    # attyka i szczyt wolutowy
    Pp=szczyt_o(); sy=Polygon([(XR0,6.9)]+[(XR0,8.08)]+[(GX-x,z) for x,z in Pp]+[(GX+x,z) for x,z in Pp[::-1]]+[(XR1,8.08),(XR1,6.9)]).buffer(0); oc=OC
    lico(S,T,sy.difference(unary_union([elipsa(x,z,.33,.25) for x,z in oc])),YR,GG,True); [oko(S,P_,x,z,.33,.25,YR+.14) for x,z in oc]; [S.rura(P_,[(x+.37*math.cos(t),YR-.02,z+.29*math.sin(t)) for t in np.linspace(0,2*PI,25)],.05,6,False) for x,z in oc]
    for sg in(-1,1):   # listwa spływu zakończona u góry ślimakiem zwiniętym ku osi (il. 11)
        q=[(GX+sg*(x-.07),z-.03) for x,z in SPLYW]+[(GX+sg*1.45,10.13)]; sl=spir(GX+sg*1.32,9.97,.17,.07,PI/2,.95,22,k=sg); S.rura(P_,[(x,YR-.02,z) for x,z in q+sl[1:]],[.085]*(len(q))+list(np.linspace(.08,.05,len(sl)-1)),7); S.rura('blacha',[(GX+sg*x,YR-.03,z+.012) for x,z in SPLYW],.022,5)
        S.tocz(P_,[(.25,0),(.25,.08),(.2,.1),(.085,1.64),(0,1.72)],(GX+sg*2.87,YR+.2,8.16),4,PI/4,2*PI+PI/4)
    S.profil(P_,[(0,7.95),(.08,7.99),(.12,8.08),(.12,8.16),(-.4,8.16)],[(XR0,YR+GG),(XR0,YR),(GX-2.6,YR)],-1); S.profil(P_,[(0,7.95),(.08,7.99),(.12,8.08),(.12,8.16),(-.4,8.16)],[(GX+2.6,YR),(XR1,YR),(XR1,YR+GG)],-1)
    S.box(P_,(GX-1.56,YR-.07,10.2),(GX+1.56,YR+GG,10.3)); S.box(P_,(GX-1.62,YR-.13,10.3),(GX+1.62,YR+GG+.03,10.4)); S.box('blacha',(GX-1.64,YR-.15,10.4),(GX+1.64,YR+GG+.04,10.42))
    lico(S,P_,LineString([(GX-x,z-.05) for x,z in SKLON]+[(GX+x,z-.05) for x,z in SKLON[::-1][1:]]).buffer(.065,cap_style=2,join_style=2),YR-.12,GG+.15,True)
    S.profil(P_,[(0,6.52),(.05,6.54),(.05,6.68),(.1,6.72),(.17,6.82),(.17,6.88),(0,6.94)],[(XR0,YR+.3),(XR0,YR),(GX-1.1,YR)],-1); S.profil(P_,[(0,6.52),(.05,6.54),(.05,6.68),(.1,6.72),(.17,6.82),(.17,6.88),(0,6.94)],[(GX+1.1,YR),(XR1,YR),(XR1,YR+.3)],-1)
    S.rura(P_,[(GX+.17*math.cos(t),YR-.02,11.46+.29*math.sin(t)) for t in np.linspace(0,2*PI,25)],.045,7,False)   # owalny kartusz i waza (il. 11)
    for x,z,a,b in((0,11.8,.07,.06),(-.25,11.42,.06,.06),(.25,11.42,.06,.06),(-.2,11.52,.04,.09),(.2,11.52,.04,.09),(0,11.13,.08,.05)): S.elips(P_,(GX+x,YR-.03,z),(a,.05,b),8,5)
    S.tocz('kamien_wil',[(.12,0),(.13,.06),(.18,.14),(.2,.28),(.17,.41),(.21,.47),(.22,.54),(.19,.58),(.14,.55),(0,.5)],(GX,YR+.2,12.36),14)
    # portal tylny (il. 16): półkolumny jońskie, belkowanie, naczółek odcinkowy
    with naw(S,EX,EY+ER,0,'N'):
        m='piaskowiec'
        for sg in(-1,1): S.box(m,(sg*.86-.17,-.16,-.2),(sg*.86+.17,.35,.62)); S.tocz(m,[(.15,.62),(.15,.7),(.12,.74),(.115,2.25),(.13,2.3)],(sg*.86,-.02,0),12); S.box(m,(sg*.86-.16,-.17,2.36),(sg*.86+.16,.35,2.44)); [S.elips(m,(sg*.86+q*.13,-.1,2.32),(.055,.07,.055),7,5) for q in(-1,1)]
        S.box(m,(-1.06,-.14,2.44),(1.06,.4,2.62)); S.box(P_,(-1.0,-.08,2.62),(1.0,.4,2.86)); S.box(m,(-1.18,-.26,2.86),(1.18,.4,2.96)); R=1.18; lico(S,P_,Polygon([(-1.05,2.96)]+[(1.05*math.cos(t),2.96+.5*math.sin(t)) for t in np.linspace(PI,0,15)]),-.1,.5); S.rura(m,[(1.12*math.cos(t),-.16,2.98+.55*math.sin(t)) for t in np.linspace(0,PI,17)],.075,7)
        S.koliduje=True; S.box('granit',(-1.05,-.5,-.3),(1.05,.05,.19),pomin='d'); S.koliduje=False
    # niska przybudówka przy narożu północno-zachodnim (rzut parteru, il. 14)
    S.koliduje=True; S.box(T,(21.44,8.3,-.4),(21.94,12.77,3.05),pomin='dw',detal=False); S.koliduje=False; S.box('blacha',(21.4,8.22,3.05),(22.02,12.85,3.1),pomin='d')
# ------------------------------------------------ dach
def polac_r(S,mat,P,z0,gx,gy):
    """połać z = z0+gx*x+gy*y nad wielokątem w rzucie"""
    n=math.hypot(1,gx+gy); q=affinity.scale(P,n if gx else 1,n if gy else 1,origin=(0,0)); S.arkusz(mat,q,(0,0,z0),np.array([1,0,gx])/(n if gx else 1),np.array([0,1,gy])/(n if gy else 1))
def dach_w(S):
    S.kaw='wext'; D_=DW_['dach']; x0,y0,x1,y1=D_['okap']; ze=D_['z_okap']; (ye,zE),(yw,zW)=D_['zalam']; a,b,yk,zk=D_['kalenica']; gS=(zk-ze)/(a-x0); gN=(zk-ze)/(x1-b); xs=lambda z:x0+(z-ze)/gS; xn=lambda z:x1-(z-ze)/gN
    e0=(zE-ze)/(ye-y0); e1=(zk-zE)/(yk-ye); w1=(zk-zW)/(yw-yk); w0=(zW-ze)/(y1-yw); yW=lambda z:y1-(z-ze)/w0 if z<zW else yw-(z-zW)/w1
    # lukarna szczytowa (dach poprzeczny za szczytem) i dach apsydy wycinają połacie
    zg=10.79; sg_=1.8; yg=ye+(zg-zE)/e1; hw=lambda z:(zg-z)/sg_; HE=Polygon([(GX-hw(ze),y0-.01),(GX+hw(ze),y0-.01),(GX+hw(zE),ye),(GX,yg),(GX-hw(zE),ye)])
    CH=(AX1-AX0)/2; ED=11.9; PR=[(2.45,8.02),(2.43,8.08),(2.3,8.14),(2.1,8.2),(1.95,8.32),(1.89,8.5),(1.86,9.3),(1.7,9.45),(1.4,9.75),(1.0,10.05),(.6,10.28),(.25,10.42),(.0,10.48)]; HW=Polygon([(EX-CH+.01,14),(EX-CH+.01,yW(8.02))]+[(EX-r,yW(z)) for r,z in PR[1:]]+[(EX+r,yW(z)) for r,z in PR[:0:-1]]+[(EX+CH-.01,yW(8.02)),(EX+CH-.01,14)]).buffer(0)
    polac_r(S,CI,Polygon([(x0,y0),(x1,y0),(xn(zE),ye),(xs(zE),ye)]).difference(HE),ze-y0*e0,0,e0); polac_r(S,CI,Polygon([(xs(zE),ye),(xn(zE),ye),(b,yk),(a,yk)]).difference(HE),zE-ye*e1,0,e1)
    polac_r(S,CI,Polygon([(a,yk),(b,yk),(xn(zW),yw),(xs(zW),yw)]).difference(HW),zk+yk*w1,0,-w1); polac_r(S,CI,Polygon([(xs(zW),yw),(xn(zW),yw),(x1,y1),(x0,y1)]).difference(HW),zW+yw*w0,0,-w0)
    polac_r(S,CI,Polygon([(x0,y0),(xs(zE),ye),(a,yk),(xs(zW),yw),(x0,y1)]),ze-x0*gS,gS,0); polac_r(S,CI,Polygon([(x1,y0),(x1,y1),(xn(zW),yw),(b,yk),(xn(zE),ye)]),ze+x1*gN,-gN,0)
    yf=YR+.3
    for s in(-1,1): polac_r(S,CI,Polygon([(GX,yf),(GX,yg),(GX+s*hw(zE),ye),(GX+s*hw(ze),y0),(GX+s*hw(ze),yf)]),zg+s*sg_*GX,-s*sg_,0)
    # apsyda: dzwonowy dach z iglicą, przedłużony kalenicą do połaci głównej
    th=np.linspace(0,PI,25); G=[[(EX+r,min(yW(z),ED),z) for r,z in PR]]+[[(EX+r*math.cos(t),ED+r*math.sin(t),z) for r,z in PR] for t in th]+[[(EX-r,min(yW(z),ED),z) for r,z in PR]]; S.siec(CI,G); S.tocz(CI,[(.3,10.38),(.16,10.54),(.07,10.75),(.03,11.0),(.05,11.06),(.0,11.25)],(EX,ED,0),10)
    for s in(-1,1):   # policzki bębna nad połacią
        c=yW(8.04); X_=EX+s*CH; Q=[(X_,c,8.04),(X_,12.78,8.04),(X_,12.78,yz(12.78,y1,ze,w0))]; S.poly(T,Q if s<0 else Q[::-1])
    S.siec(P_,[[(EX+r*math.cos(t),ED+r*math.sin(t),8.02) for r in(2.05,2.45)] for t in th],odwr=True)
    # podsufitka okapu i rynny
    ok=Polygon([(x0,y0),(x1,y0),(x1,y1),(x0,y1)]).difference(unary_union([sbox(.05,.05,21.39,12.72),sbox(XR0,-1,XR1,.1),Polygon([(EX,EY)]+APS).buffer(.05)])); S.arkusz(P_,affinity.scale(ok,1,-1,origin=(0,0)),(0,0,ze-.03),(1,0,0),(0,-1,0),detal=True)
    for L in([(XR0,y0-.06),(x0-.06,y0-.06),(x0-.06,y1+.06),(AX0-.3,y1+.06)],[(AX1+.3,y1+.06),(x1+.06,y1+.06),(x1+.06,y0-.06),(XR1,y0-.06)]): S.rura('blacha',[(x,y,ze+.0) for x,y in L],.065,7)
    for x,y,k in((.25,-.02,-1),(21.2,-.02,-1),(.25,12.79,1),(21.2,12.79,1)): S.rura('blacha',[(x,y+k*.45,ze-.05),(x,y+k*.09,ze-.35),(x,y+k*.09,.0)],.05,7)
    for y,z,k in((y0+.35,ze+.36*e0,1),(y1-.35,ze+.36*w0,-1)):   # płotki przeciwśniegowe
        for s,e in(((x0+.3,XR0-.1),(XR1+.1,x1-.3)) if k>0 else ((x0+.3,8.4),(13.9,x1-.3))): [S.rura('zelazo',[(s,y,z+q),(e,y,z+q)],.012,4) for q in(.1,.2)]
    for P in([(xs(ze),y0,ze),(xs(zE),ye,zE),(a,yk,zk)],[(x0,y1,ze),(xs(zW),yw,zW),(a,yk,zk)],[(x1,y0,ze),(xn(zE),ye,zE),(b,yk,zk)],[(x1,y1,ze),(xn(zW),yw,zW),(b,yk,zk)],[(a,yk,zk),(b,yk,zk)],[(GX,yf,zg),(GX,yg,zg)]): S.rura(CI,np.array(P)+[0,0,.02],.07,6)
    for u,d,k in DW_['lukarny']:
        with naw(S,*((u,d) if k in 'SN' else (d,u)),0,k):   # lukarny z łukowym oknem, białe lica i ciemne boki (film 2023; wysokość z LiDAR)
            z0,z1=7.55,9.88; lu=Polygon(luk(1.2,z0,z1,.5,14)); ok=Polygon(luk(.8,z0+.42,z1-.2,.36,14)); lico(S,'rama_biala',lu.difference(ok),0,.12); S.arkusz('szyba_ciemna',ok,(0,.07,0),FX,FZ,detal=True); S.box('rama_biala',(-.03,.03,z0+.42),(.03,.08,z1-.2)); S.box('rama_biala',(-.4,.03,z0+1.25),(.4,.08,z0+1.31)); S.box('rama_biala',(-.66,-.08,z0+.32),(.66,.02,z0+.4))
            c=luk(1.26,z0,z1+.04,.52,14); c=c[1:]+c[:1]; S.siec('blacha_gr',[[(x,y,z) for x,z in c] for y in(-.06,2.4)]); S.rura('rama_biala',[(x,-.03,z) for x,z in c],.04,6)
    for u0,v0,u1,v1,zt in DW_['kominy']: S.box(P_,(u0,v0,9.6),(u1,v1,zt),pomin='d',detal=False); S.box('blacha_gr',(u0-.07,v0-.07,zt),(u1+.07,v1+.07,zt+.07)); S.box(P_,(u0-.04,v0-.04,zt-.3),(u1+.04,v1+.04,zt-.2))
def yz(y,y1,ze,w0): return ze+(y1-y)*w0
# ------------------------------------------------ wnętrza wspólne
def sym4(cx,cy,Q):
    # trzecia liczba = ostry narożnik; łuki między narożnikami są wygładzane
    I=sorted({0,len(Q)-1}|{i for i,p in enumerate(Q) if len(p)>2}); q=[]
    for i,j in zip(I,I[1:]):
        c=[np.array(p[:2],float) for p in Q[i:j+1]]
        for _ in range(3 if len(c)>2 else 0): c=[c[0]]+[v for a,b in zip(c,c[1:]) for v in(a*.75+b*.25,a*.25+b*.75)][1:-1]+[c[-1]]
        q+=[tuple(p) for p in c][(1 if q else 0):]
    P=q+[(-x,y) for x,y in q[::-1][1:]]; P=P+[(x,-y) for x,y in P[::-1][1:-1]]; return [(cx+x,cy+y) for x,y in P]
def tabliczka(S,z=1.62): S.box('drewno_ciemne',(-.19,-.02,z),(.19,0,z+.1),pomin='n'); S.box('mosiadz',(-.17,-.024,z+.012),(.17,-.02,z+.088),pomin='n')
def wnetrza_w(S,A,B):
    z0,z1,z2=ZS; r=lambda a,b,c,d:[(a,b),(c,b),(c,d),(a,d)]; pl=lambda P,z,q=.03:pierscien(S,P,z,'stiuk',q)
    S.kaw='w0'; pl(r(1.07,1.05,7.16,3.8),z0); k=K0=21.44/20.95; pl([(x*k,y) for x,y in((1.38,1.85),(1.38,3.05),(1.6,3.2),(1.78,3.48),(6.2,3.48),(6.4,3.2),(6.67,3.05),(6.67,1.85),(6.4,1.65),(6.2,1.38),(1.85,1.38),(1.6,1.65))],z0)
    S.kaw='w1'
    for kod in('W11','W1-GASTR','W1-N2','W1-S4','W12'): gzyms(S,kod,'stiuk',.2,.33)
    for c,Q in(((15.1,9.83),[(1.38,0),(1.38,.45),(1.05,1.0,1),(1.03,1.43,1),(.78,1.43,1),(.45,1.8),(0,1.82)]),((15.1,2.95),[(1.33,0),(1.33,.55),(1.0,1.0,1),(1.0,1.35,1),(.45,1.78),(0,1.8)]),((19.15,9.85),[(1.2,0),(1.18,.5),(.8,1.0),(.92,1.5,1),(.55,1.55),(.25,1.83),(0,1.83)]),((19.15,2.95),[(1.2,0),(1.18,.5),(.8,1.0),(.92,1.5,1),(.55,1.55),(.25,1.83),(0,1.83)]),((4.0,2.87),[(2.82,0),(2.75,.35),(2.4,.85,1),(1.9,1.15,1),(1.35,1.2),(.8,1.8),(0,1.8)]),((10.15,2.6),[(1.5,0,1),(1.95,.4),(1.9,1.1),(1.55,1.35,1),(1.85,1.95,1),(1.25,1.65,1),(1.0,2.05),(.35,2.05),(0,1.68,1)]),((10.35,8.57),[(1.75,0),(1.45,.3),(1.2,.38),(1.2,.55),(0,.55)])): pl(sym4(*c,Q),z1); pl(sym4(*c,[(p[0]*.95,p[1]*.95,*p[2:]) for p in Q]),z1,.018)
    pl([(8.22,7.92),(12.38,7.92),(12.38,9.32),(9.2,9.32),(8.22,8.75)],z1); pl(r(8.05,5.8,12.4,7.12),z1); pl([(8.05,6.85),(9.15,6.85),(9.55,6.43),(9.15,6.0),(8.05,6.0)],z1); pl([(9.55,6.43),(9.95,6.85),(11.5,6.85),(11.5,6.7),(11.75,6.65),(12.1,6.43),(11.75,6.2),(11.5,6.15),(11.5,6.0),(9.95,6.0)],z1)
    for a,b in(((7.87,7.33),(12.66,7.63)),((9.31,9.55),(12.67,9.8)),((6.2,7.33),(7.7,7.63))): S.box('sufit',(*a,z1-.24),(*b,z1),pomin='g')
    S.kaw='w2'; [pl([(10.97+a*math.cos(t),10.6+b*math.sin(t)) for t in np.arange(40)*PI/20],z2) for a,b in((1.1,2.0),(.95,1.82))]
    for k in('W0-HOL','W1-HOL','W2-HOL','W1-KOR-N'):
        S.kaw=KAW[k]; s=SALE[k]; 
        for M,L,fr in sciany_(k):
            if L<.12: continue
            o=S.push(M); mid=M[:3,3]+M[:3,0]*L/2
            if not(k!='W0-HOL' and STREFA.buffer(.05).contains(Point(mid[0],mid[1])) and (mid[1]>9.5)): lico(S,'drewno_schody',fr.intersection(sbox(0,s['z0'],L,s['z0']+.11)),-.018,.018)
            S.M=o
    def oku(k,s,t,dz=0): S.kaw=KAW[k]; return nas(S,k,s,t,dz)
    # sień (film 10-16 s): drzwi z ogłoszeniem, tablica, białe rozdzielnie, kula, maty
    S.kaw='w0'; kula(S,'W0-HOL',11.55,3.0,.25,12,.16); kula(S,'W0-HOL',11.55,7.4,.25,12,.16)
    for y in(7.35,7.95):
        with oku('W0-HOL','W',y): obraz(S,.36,.55,1.45,'niebieskawy','szare_tw',.02)
    with oku('W0-HOL','E',7.7): S.box('szare_tw',(-.38,-.03,1.2),(.38,0,2.15),pomin='n')
    with oku('W0-HOL','E',7.85): S.box('biale_tw',(-.3,-.05,.72),(.3,0,1.1),pomin='n')
    with oku('W0-HOL','E',5.0): S.box('zielone_znak',(-.15,-.01,2.15),(.15,0,2.3),pomin='n')
    with naw(S,10.43-.02,6.4,F0,'E'): S.box('papier',(-.12,-.001,1.45),(.12,.0,1.8),pomin='n')
    for x,y,a,b in((11.55,1.35,.6,.4),(10.78,6.4,.3,.35),(12.35,6.4,.28,.42),(12.1,8.72,.5,.26)): S.box('wycieraczka',(x-a,y-b,F0),(x+a,y+b,F0+.012),pomin='d')   # maty: film 11-12 s
    with oku('W0-HOL','W',7.2): kosze(S,('niebieskie_tw','zolty','zielone_tw'))
    # hol I piętra (17-20 s): ławka, kosz, gaśnica, tabliczki
    with oku('W1-HOL','S',11.0): lawa(S,1.5,'drewno_schody')
    with oku('W1-HOL','S',11.6): S.box('szare_tw',(-.2,-.015,1.55),(.2,0,1.72),pomin='n')
    with oku('W1-HOL','S',10.25): S.box('biale_tw',(-.1,-.01,1.5),(.1,0,1.62),pomin='n'); S.tocz('czerwone_tw',[(.055,.75),(.065,.78),(.065,1.12),(.03,1.2),(0,1.22)],(0,-.08,0),10)
    S.kaw='w1'
    with naw(S,8.32,5.85,F1,'S'): S.tocz('szare_tw',[(.13,0),(.16,.42)],(0,0,0),10); S.tocz('zielone_tw',[(.17,.42),(.17,.5),(.1,.53)],(0,0,0),10); S.kolbox((-.15,-.15,0),(.15,.15,.5))
    for x,y in((10.2,6.45),(10.3,8.55)): kula(S,'W1-HOL',x,y,0,17,.15)
    with naw(S,7.88,8.35,F1,'E'): lawa(S,.95,'drewno_schody')
    # korytarz północny (21-24 s): kinkiety, grafiki, tabliczki sal
    for s,dy,x in(('N',-1,13.25),('S',1,13.45)):
        with oku('W1-KOR-N',s,x): obraz(S,.42,.3,1.75,'papier','szare_tw',.035); tabliczka(S,1.5)
    kula(S,'W1-KOR-N',13.9,6.36,0,18,.15); kula(S,'W1-WC',6.9,6.5,0,14,.14)
    S.kaw='w1'; b=rm('W1-WC')
    with naw(S,b[0],7.6,F1,'E'): S.box('ceramika',(-.27,-.42,.72),(.27,0,.86)); S.kolbox((-.27,-.42,0),(.27,0,.86))
    # podest II piętra (27-30 s): zdjęcia, hydrant, biała skrzynka, siatka z doniczkami na poręczy
    S.box('biel',(9.31,7.55,z2-.32),(12.67,8.0,z2),pomin='gsew'); S.box('zielone_znak',(9.32,9.0,F2+2.0),(9.325,9.3,F2+2.15))
    with oku('W2-HOL','S',9.72): obraz(S,.5,.36,1.35)
    with oku('W2-HOL','S',11.3): obraz(S,.28,.2,1.5); 
    with oku('W2-HOL','S',9.62): S.box('biale_tw',(-.28,-.05,.12),(.28,0,.68),pomin='n')
    with oku('W2-HOL','W',7.95): S.box('czerwone_tw',(-.17,-.12,.95),(.17,0,1.6)); S.box('biale_tw',(-.05,-.125,1.35),(.05,-.12,1.48))
    S.kaw='w2'
    with naw(S,12.05,YH1-.02,F2,'S'):
        for x in np.linspace(-.56,.58,12): S.rura('zelazo',[(x,0,.95),(x,0,2.0)],.004,3,False)
        for z in np.linspace(.98,2.0,7): S.rura('zelazo',[(-.56,0,z),(.58,0,z)],.004,3,False)
        for i,(x,z) in enumerate(((-.35,1.55),(.05,1.6),(.4,1.5))): kwiat(S,x,-.1,z,'bluszcz',.3,'biale_tw',.07,.12,i)
    kula(S,'W2-HOL',11.0,8.4,0,17,.13)
    for th,a,b_,z in OKUL: p=przekroj(th,0,KX,KY,KR+.12); S.kaw='w2'; kwiat(S,p[0],p[1],z-b_+.01,'bluszcz',.28,'donica',.06,.09,int(th*9))
    S.kaw='w1'; p=(10.8,KY+KR+.05); [kwiat(S,p[0]+i*.28,p[1]-.0,4.0+.01,'sansew',.45,'donica',.07,.12,i+4) for i in range(3)]
    # pozostałe sale: puste; proste lampy tylko po to, żeby pomieszczenia bez okien nie były czarne (założenie)
    for k,m in(('W0-WIATR',14),('W0-Z1',22),('W0-SCH',8),('W0-N3',14),('W0-N4',10),('W0-KOR-N',18),('W0-KOR-N2',14),('W0-KOR-S',18),('W1-WC-N',18)): S.kaw=KAW[k]; c=Polygon(SALE[k]['p']).representative_point(); y=c.y if k!='W0-SCH' else 11.0; kula(S,k,c.x,y,.1 if k[1]=='0' and c.x>13 else 0,m,.13)
    for k in ZAL_LAMPA: S.kaw=KAW[k]; P=Polygon(SALE[k]['p']); c=P.centroid if P.buffer(-.4).contains(P.centroid) else P.representative_point(); kula(S,k,c.x,c.y,.05 if k[1]=='0' else 0,min(30,8+.7*P.area),.14)
# ------------------------------------------------ pawilon parkowy
KP_={ord(k):v for k,v in dict(N=3.76,S=3.80,W=4.05,E=3.74).items()}   # średnia korona ścian z LiDAR, nad poziomem pawilonu
def pawilon(S):
    """stan po 2000 r.: mury bez dachu (LiDAR 2019), korony ok. 3,5-4 m, w środku ziemia i gruz; elewacje ze zdjęć karty"""
    M,_,(W,H),z=UKL_P; o=S.push(M@Tr(0,0,z)); S.kaw='pawilon'; x,y=W/2-.05,H/2-.05; g=DW_['pawilon']['mur']-.05; tk,ce='tynk_paw','cegla'; zp=.5; zg=.35
    kr=lambda w,z0,z1,s,n=7:Polygon([(-w/2,z0),(w/2,z0)]+[(w/2-(w)*(1-math.cos(t))*1.0,z1-s+s*math.sin(t)/math.sin(PI/3)) for t in np.linspace(0,PI/3,n)]+[(-w/2+w*(1-math.cos(t)),z1-s+s*math.sin(t)/math.sin(PI/3)) for t in np.linspace(PI/3,0,n)][1:])   # ostrołuk równoboczny o strzałce s
    R=np.random.default_rng(5); kor=lambda L,sd:[(L*t,KP_[sd]+.08*math.sin(sd+t*7)+R.uniform(-.07,.07)) for t in np.linspace(1,0,14)]
    ot={'N':[affinity.translate(Polygon(luk(1.25,-.6,2.35,.22)),1.51,0)],'W':[affinity.translate(kr(1.25,1.12,2.95,1.0),0-.04,0)],'E':[affinity.translate(Polygon(luk(.62,.95,1.5,.1)),-1.5,0)],'S':[]}   # x od osi ściany, w prawo patrząc z zewnątrz
    D_={'N':(PI,x,y),'S':(0,x,y),'W':(-PI/2,y,x),'E':(PI/2,y,x)}; J=lambda t,k,w=0:None
    S.koliduje=True
    for k,(a,hl,d) in D_.items():
        with naw(S,0,0,0,a):   # lico patrzy w -y w odległości d
            L=2*hl; K=kor(L,ord(k)); c=Polygon([(-hl,-.8),(hl,-.8)]+[(q-hl,w) for q,w in K]).buffer(0); O_=unary_union(ot[k]) if ot[k] else Polygon()
            lic_=c.difference(O_); nag=[(sbox(-9,-1,9,zp),1)]   # odsłonięta cegła: cokół, wieniec i łaty (il. 1, 7-9)
            lat=[sbox(-9,3.2,9,9)]+{'W':[elipsa(-1.2,2.9,.75,.5),elipsa(1.0,3.1,.8,.3)],'N':[elipsa(-1.9,1.1,.35,.5),elipsa(1.6,2.9,.5,.4)],'S':[elipsa(-.9,.75,1.6,.35),elipsa(1.9,1.0,.7,.6)],'E':[elipsa(-.2,1.1,2.1,.75),elipsa(-1.2,1.5,1.0,.6),elipsa(1.7,2.9,.5,.4)]}[k]
            ce_=unary_union(lat+[sbox(-9,-1,9,zp)]).buffer(0); S.arkusz(ce,lic_.intersection(ce_),(0,-d,0),FX,FZ); S.arkusz(tk,lic_.difference(ce_),(0,-d,0),FX,FZ)
            wn=Polygon([(-hl+g,zg-.3),(hl-g,zg-.3)]+[(min(max(q-hl,-hl+g),hl-g),w) for q,w in K]).buffer(0).difference(O_); S.arkusz('tynk_paw',affinity.scale(wn,-1,1,origin=(0,0)),(0,-d+g,0),(-1,0,0),FZ)
            for a_,b_ in zip(K,K[1:]): S.poly(ce,[(b_[0]-hl,-d,b_[1]),(a_[0]-hl,-d,a_[1]),(a_[0]-hl,-d+g,a_[1]),(b_[0]-hl,-d+g,b_[1])])
            for q in ot[k]:
                C=np.asarray(shapely.geometry.polygon.orient(q).exterior.coords)[:-1]
                for p0,p1 in zip(C,np.roll(C,-1,0)): S.poly(ce,[(p0[0],-d,max(p0[1],-.6)),(p0[0],-d+g,max(p0[1],-.6)),(p1[0],-d+g,max(p1[1],-.6)),(p1[0],-d,max(p1[1],-.6))][::-1])
            S.koliduje=False; S.box(ce,(-hl-.06,-d-.06,-.8),(hl+.06 if k in 'NS' else hl,-d,zp),pomin='dn') if k!='N' else [S.box(ce,(p,-d-.06,-.8),(q_,-d,zp),pomin='dn') for p,q_ in((-hl-.06,.86),(2.16,hl+.06))]
            for sg in(-1,1):   # lizeny narożne; na elewacji zachodniej i południowej kanelowane
                x0,x1=sorted((sg*hl,sg*(hl-.62))); S.box(tk,(x0,-d-.07,zp),(x1,-d,3.2),pomin='n')
                if k in 'WS': [S.rura(tk,[(x0+.06+i*.1,-d-.075,zp+.12),(x0+.06+i*.1,-d-.075,3.1)],.03,5) for i in range(6)]
            def opas(P,w=.12,m=tk,y_=.05): lico(S,m,P.buffer(w,join_style=2).difference(P).intersection(sbox(-9,P.bounds[1],9,9)),-d-y_,y_)
            if k=='W': P=ot['W'][0]; opas(P,.1,y_=.09); opas(P.buffer(.1,join_style=2),.22,y_=.05); opas(P.buffer(.32,join_style=2),.08,y_=.09); [S.box(tk,(s*(.625+.21)-.05-.04,-d-.08,1.2+i*.2),(s*(.625+.21)+.05-.04,-d-.03,1.32+i*.2)) for s in(-1,1) for i in range(5)]; S.box(tk,(-1.1,-d-.12,1.0),(1.02,-d,1.12))
            bl={'N':[(0,1.05)],'S':[(-1.0,1.15),(1.0,1.15)],'E':[(0,1.25)],'W':[]}[k]
            for c_,w in bl: P=affinity.translate(kr(w,.95,2.95,.9),c_,0); opas(P,.12)
            if k=='N': opas(ot['N'][0],.12); opas(affinity.translate(Polygon(luk(1.1,.8,2.35,.2)),-1.45,0),.12)
            if k=='W':   # resztki ościeżnicy okna (il. 1)
                S.box('drewno_ciemne',(-.665,-d+.2,1.12),(-.6,-d+.28,2.0)); S.box('drewno_ciemne',(.52,-d+.2,1.12),(.585,-d+.28,2.0)); S.box('drewno_ciemne',(-.665,-d+.2,1.95),(.585,-d+.28,2.03)); S.kolbox((-.66,-d+.1,.3),(.58,-d+.3,2.9))
            S.koliduje=True
    i=(x-g,y-g); X=np.linspace(-i[0],i[0],12); Y=np.linspace(-i[1],i[1],11); R=np.random.default_rng(8); Z_=np.array([[zg+.06*math.sin(a*2.1+b*1.7)+R.uniform(-.04,.04)+(.17 if a>.4 else 0)-(.28 if a<-.9 and b>i[1]-.7 and a>-2.1 else 0) for b in Y] for a in X]); S.siec('ziemia_paw',[[(a,b,Z_[n,m]) for m,b in enumerate(Y)] for n,a in enumerate(X)])
    S.box('ziemia_paw',(-2.13,y-g-.02,-.5),(-.9,y+.02,.1),pomin='d'); S.koliduje=False
    for n in range(34): a,b=R.uniform(-i[0]+.2,i[0]-.2),R.uniform(-i[1]+.2,i[1]-.9); q=S.push(Tr(a,b,zg+.0)@Rz(R.uniform(0,3))); S.box(ce,(-.13,-.065,-.03),(.13,.065,.07)); S.M=q
    # resztka zapadniętego stropu/dachu wzdłuż ściany zachodniej: pas punktów LiDAR na 3-4 m, forma nieustalona
    for q,s_ in((-1.77,.06),(-1.27,.52),(-1.0,.88)):
        P=[(q+R.uniform(-.03,.03),b,3.93-s_*max(0,1-abs(b-.3)/1.7)**.8) for b in np.linspace(-2.45,2.45,9)]; S.rura('drewno_stare',P,.07,5)
    S.M=o
# ------------------------------------------------ całość
def scal_luki(S):
    """wąskie płaty ściany łukowej łączy w jeden rozwinięty arkusz mapy światła; osobno odszumiane dawały pionowe smugi"""
    for D in S.L.values():
        I={}
        for n,(p,_,q) in enumerate(D):
            v=np.cross(p[1]-p[0],p[2]-p[0]); v/=np.linalg.norm(v)+1e-12; i,j=q[:,0].argmin(),q[:,0].argmax(); w=q[j,0]-q[i,0]; c=p[:,2]-q[:,1]
            if abs(v[2])<1e-3 and w<.7 and np.ptp(c)<1e-3: I[n]=(p[i,:2],p[j,:2],v,round(float(c[0]),3))
        nast={}
        for a,(_,e,v,c) in I.items():
            for b,(s,_,u,d) in I.items():
                if a!=b and c==d and np.linalg.norm(e-s)<.003 and .8<v@u<.99999 and b not in nast.values(): nast[a]=b; break
        for a in [a for a in I if a in nast and a not in nast.values()]:
            P,U,Q=[],[],[]; x=0.; n=a; ile=0
            while n is not None and ile<len(I): p,u,q=D[n]; m=q[:,0].min(); Q.append(q+[x-m,0]); x+=np.ptp(q[:,0]); P.append(p); U.append(u); D[n]=None; n=nast.get(n); ile+=1
            D[a]=(np.concatenate(P),np.concatenate(U),np.concatenate(Q))
        D[:]=[d for d in D if d is not None]
def odcinek(M,p): return (M@np.array([*p,1.]))[:3]
def willa_(S):
    przygotuj(); M=UKL_W[0]; o_=S.push(M); A,B=schody_w(S); mury_w(S,A,B); okulus_osc(S)
    for o in OTW: okno_w(S,o) if o['kind']=='window' else drzwi(S,o,WYK)
    elewacje(S); dach_w(S); wnetrza_w(S,A,B); scal_luki(S); S.M=o_
    # atrapy drzwi II piętra: za nimi układ znany tylko z opisu, więc pozostają zamknięte
    o_=S.push(M); S.kaw='w2'
    for x in(10.62,11.95):
        with nas(S,'W2-HOL','S',x): S.box('drzwi_braz',(-.45,-.045,0),(.45,0,2.02),pomin='nd'); [S.box('drewno_schody',(a,-.06,0),(b,0,2.08),pomin='nd') for a,b in((-.51,-.45),(.45,.51))]; S.box('drewno_schody',(-.51,-.06,2.02),(.51,0,2.08),pomin='n'); S.box('chrom',(.33,-.055,.92),(.38,-.045,1.14)); S.box('chrom',(.24,-.09,1.05),(.37,-.075,1.07)); S.box('zielone_tw',(-.08,-.05,1.62),(.08,-.045,1.72))
    S.M=o_
    for D in(S.L,S.V):
        for k in list(D):
            if k[0]=='ext': D.setdefault(('wext',k[1]),[]).extend(D.pop(k))
    for d in S.drzwi: p=odcinek(M,[d['piwot'][0],d['piwot'][1],d['piwot'][2]-DZ]); d['piwot']=[float(v) for v in p]; d['obr']=KAT_W
    pawilon(S)
ZAL_LAMPA=('W0-S1','W0-S2','W0-S3','W0-NISZA','W0-Z2','W0-N1','W0-N2','W0-KOR-N3','W0-N5','W0-N6','W1-S1','W1-S2','W1-S3','W1-KOR-S','W1-S4','W12','W1-KOR-N3','W11','W1-N2','W1-GASTR','W1-N4','W1-N5')   # bez zdjęć: jedna prosta lampa, założenie
def dane_w():
    """sale, otwory i portale światła willi w układzie pałacu"""
    M=UKL_W[0]; c=lambda x,y:[round(float(v),3) for v in odcinek(M,(x,y,0))[:2]]; sale=[]; otw=[]; okna=[]; foto={k for f in range(3) for k,v in DW_[f'sale{f}'].items() if v[4]}
    for k,s in SALE.items(): q=POM[k]; sale.append(dict(id=k,f=s['f'],b='willa',p=[c(*p) for p in s['p']],z0=s['z0'],z1=s['z1'],nazwa=q[0],zrodlo=q[1],pewnosc=q[2],foto=k in foto))
    for o in OTW:
        d0,d1=o['str'][0][0],o['str'][1][0]; p=(o['a'],(d0+d1)/2) if o['ax']==0 else ((d0+d1)/2,o['a']); otw.append(dict(id=o['id'],f=o['f'],b='willa',s=c(*p),kat=round(KAT_W+(0 if o['ax']==0 else PI/2),5),gr=round(abs(d1-d0),3),w=o['w'],z=[round(q,2) for q in o['z']],typ=o['kind'],str=[o['str'][0][1],o['str'][1][1]],zr=o['zr']))
        e=[czy_zewn(q[1]) for q in o['str']]
        if any(e) and (o['kind']=='window' or o['id']=='W0-D1'):
            s=0 if e[0] else 1; g=rama_glab(o)+(-.08 if s==0 else .08); n=np.array(pt(o,0,1 if s==0 else -1,0),float); okna.append(dict(p=[float(v) for v in odcinek(M,pt(o,o['a'],g,sum(o['z'])/2))],n=[float(v) for v in M[:3,:3]@n],w=o['w'],h=o['z'][1]-o['z'][0]))
    MP,_,(W,H),z=UKL_P; g=DW_['pawilon']['mur']; q=lambda x,y:[round(float(v),3) for v in odcinek(MP,(x,y,0))[:2]]; sale.append(dict(id='PAWILON',f=0,b='pawilon',p=[q(-W/2+g,-H/2+g),q(W/2-g,-H/2+g),q(W/2-g,H/2-g),q(-W/2+g,H/2-g)],z0=round(z+.25,3),z1=round(z+3.6,3),nazwa='Pawilon parkowy, ok. 1857 (dopisek na karcie: kaplica grobowa?), bez dachu',zrodlo=DW_['pawilon']['zr'],pewnosc='potwierdzone',foto=False,niebo=True))
    return dict(sale=sale,otwory=otw,okna=okna)
