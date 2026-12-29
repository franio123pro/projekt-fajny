"""Ściany, podłogi, sufity, schody, okna i drzwi."""
from sciany import *
from shapely import affinity
def skrz(p): 
    c=Polygon(p).centroid; return 'W' if c.x<10.4 and c.y>5.6 else 'E' if c.x>40.9 else 'M1' if c.x<21 else 'M2'
KAW={k:f"p{s['f']}{skrz(s['p'])}" for k,s in SALE.items()}
KAW['SCHODY-G']='p0M1'
OTWORY_STROP={0:[('W',sbox(5.1,27.05,7.95,28.2).union(sbox(5.1,25.9,6.25,28.2))),('E',sbox(42.8,22.3,46.35,23.72).union(sbox(45.2,23.6,46.35,24.2))),('S',sbox(33.3,2.45,35.3,4.7))],1:[('A',sbox(.65,23.2,3.7,24.55).union(sbox(.65,24.5,1.95,25.3)))]}
def dach_z(u):  # wierzch połaci prawego skrzydła
    x=u if u<=5.45 else 10.9-u; return 6.4+(x+.2)*.8235 if x<1.5 else 7.8+1.1*(x-1.5)   # dopasowane do LiDAR
def spod(u): return max(6.94,min(Z['sufit2'],dach_z(u)-.32))
EYE=[('E',21.3),('E',31.0),('W',18.8),('W',25.9),('W',31.0)]   # wole oka prawego skrzydła z wnętrzem (orto, zdjęcie 7. pracowni)
EYE_X=1.75; EYE_H=.8; EYE_W=.75
def szyb(sd,v): 
    zb=dach_z(EYE_X); x1=EYE_X+(EYE_H+.32)/1.1; f=(lambda x:x) if sd=='W' else (lambda x:10.9-x); return zb,x1,f
def mury(S,WYK):
    # --- ściany pomieszczeń ---
    for k,s in SALE.items():
        S.kaw=KAW[k]; W=WYK(k); p=s['p']; fl=[s['f']]+([1] if k=='SCHODY-G' else []); S.koliduje=True
        for a,b in krawedzie(p):
            L=np.linalg.norm(b-a); z0,z1=s['z0'],s['z1']; full=sbox(0,z0,L,z1)
            if s['f']==2:
                xs=np.linspace(0,L,max(2,int(L/.1))); full=Polygon([(0,z0),(L,z0)]+[(x,spod(a[0]+(b-a)[0]*x/L)) for x in xs[::-1]]); z1=9.45
            for f in fl:
                for o,P in wyciecia(k,f,a,b,z0,z1): full=full.difference(P)
            zz=z0
            for top,mat in W['sc']:
                t=z1+.01 if top is None else z0+top; band=full.intersection(sbox(-1,zz,L+1,t)); zz=t
                band=affinity.scale(band,-1,1,origin=(L/2,0)); d=(b-a)/L; S.arkusz(mat,band,(b[0],b[1],0),(-d[0],-d[1],0),(0,0,1),wzdl=(0,0,1))
        # podłoga i sufit
        pol=Polygon(p); dn,up=pol,pol
        if s['f']>0:
            for _,h in OTWORY_STROP[s['f']-1]: dn=dn.difference(h)
        if s['f']<2:
            for _,h in OTWORY_STROP[s['f']]: up=up.difference(h)
        S.arkusz(W['pod'],dn,(0,0,s['z0']),(1,0,0),(0,1,0),obr=W.get('obr',0))
        S.koliduje=False
        if s['f']<2:
            if W.get('suf')!='sklepienie' and k!='SCHODY-G': S.arkusz(W.get('sufm','sufit'),affinity.scale(up,1,-1,origin=(0,0)),(0,0,s['z1']),(1,0,0),(0,-1,0))
        else: skosy(S,k,pol,WYK(k)['sc'][-1][1])
    # --- krawędzie otworów w stropach ---
    for f,H in OTWORY_STROP.items():
        for n,h in H:
            S.kaw={'W':'p0W','E':'p0E','S':'p0M2','A':'p1W'}[n]; c=np.asarray(shapely.geometry.polygon.orient(h).exterior.coords)[:-1]
            for i in range(len(c)):
                a,b=c[i],c[(i+1)%len(c)]; S.poly('krem',[(b[0],b[1],ZS[f]),(a[0],a[1],ZS[f]),(a[0],a[1],ZP[f+1]),(b[0],b[1],ZP[f+1])])
    # --- lico zewnętrzne ---
    S.kaw='ext'; S.koliduje=True
    for nm,_,E,_ in ZEWN:
        for a,b in E:
            L=np.linalg.norm(b-a); d=(b-a)/L; top={'ext':6.6,'portyk':3.55,'wieza':23.4}[nm]; m=(a+b)/2; full=sbox(0,-.4,L,top)
            for f in(0,1):
                for o,P in wyciecia(nm,f,a,b,0,9): full=full.difference(P)
            if nm=='ext' and abs(a[1]-12.1)<.01 and abs(b[1]-12.1)<.01 and m[0]>24:  # portyk zasłania
                xs=sorted(abs(x-a[0]) for x in(23.1,26.35)); full=full.difference(sbox(max(xs[0],0),-1,xs[1],3.5))
            if nm=='wieza': bands=[(.85,'kamien_wieza'),(None,'kamien_wieza')]
            elif nm=='portyk': bands=[(None,'piaskowiec_ciosy')]
            elif m[1]<0.24: bands=[(None,'piaskowiec_ciosy')]
            elif m[0]>10.4 and 23.3<m[1]<28.01 and m[0]<12: 
                front=abs(m[0]-11.85)<.02; bands=[(3.75,'piaskowiec_ciosy'),(None,'piaskowiec_ciosy' if front else 'tynk_bialy')]
            elif 17.6<m[0]<23.5 and m[1]>12.2: bands=[(1.0,'granit'),(None,'tynk_bialy')]
            else: bands=[(.85,'cokol'),(None,'tynk_bialy')]
            zz=-.5
            for t,mat in bands:
                t=t or 99; S.arkusz(mat,full.intersection(sbox(-1,zz,L+1,t)),(a[0],a[1],0),(d[0],d[1],0),(0,0,1)); zz=t
    S.koliduje=False
def skosy(S,k,pol,mat):
    """sufit poddasza: dwa skosy i płaski strop"""
    x9=1.5+(9.45+.32-7.8)/1.1; cuts=[-1,.78,1.5,x9,10.9-x9,9.4,12]
    for a,b in zip(cuts,cuts[1:]):
        P=pol.intersection(sbox(a,0,b,40)); 
        if P.is_empty or P.area<.01: continue
        for sd,v in EYE:
            zb,x1,f=szyb(sd,v); u0,u1=sorted((f(EYE_X-.4),f(x1)))
            if (sd=='W')==(a<5) and not(a>=x9-.01 and b<=10.9-x9+.01): P=P.difference(sbox(u0,v-EYE_W,u1,v+EYE_W))
        za,zb_=spod(max(a,.0)+1e-6),spod(min(b,10.4)-1e-6); a0,b0=max(a,0),min(b,10.4); X=np.array([b0-a0,0,zb_-za]); X/=X[0]
        q=affinity.scale(P,1,-1,origin=(0,0)); n=math.hypot(1,X[2]); q=affinity.scale(affinity.translate(q,-a0,0),n,1,origin=(0,0)); S.arkusz(mat,q,(a0,0,za),X/n,(0,-1,0))
    for sd,v in EYE:
        if not pol.contains(Point(5.2 if k!='PODD-15' else 7,v)) and not (k in('PODD-14','PODD-18') and pol.intersects(Point(3,v))): continue
        zb,x1,f=szyb(sd,v); zt=zb+EYE_H; xi=EYE_X-.02; e=EYE_W
        x_in=EYE_X+.32/1.1+EYE_H/1.1
        A=lambda x,y,z:(f(x),y,z); o=1 if sd=='W' else -1
        def P_(pts): S.poly('biel',pts if o>0 else pts[::-1])
        P_([A(xi,v+e,zt),A(x_in,v+e,zt),A(x_in,v-e,zt),A(xi,v-e,zt)])               # strop wnęki (w dół)
        zs=lambda x:dach_z(x)-.32
        P_([A(xi,v-e,zb-.02),A(x_in,v-e,zt),A(xi,v-e,zt)][::-1]) ; P_([A(xi,v+e,zb-.02),A(x_in,v+e,zt),A(xi,v+e,zt)])
        xk=EYE_X-.4; P_([A(xk,v-e,zs(xk)),A(xi,v-e,zb),A(x_in,v-e,zt)][::-1]); P_([A(xk,v+e,zs(xk)),A(xi,v+e,zb),A(x_in,v+e,zt)]); P_([A(xk,v-e,zs(xk)),A(xi,v-e,zb),A(xi,v+e,zb),A(xk,v+e,zs(xk))])
def loft(S,mat,o,dA,wA,zA,dB,wB,zB,dol=True,mat_dol=None):
    """ościeże między płaszczyznami; dA,dB: funkcje głębokości; wA: szerokość, zA: (dz_dół,dz_góra)"""
    a=luk(wA,o['z'][0]-zA[0],o['z'][1]+zA[1],o['luk'],10); b=luk(wB,o['z'][0]-zB[0],o['z'][1]+zB[1],o['luk'],10); n=max(1,int(math.ceil(abs(dA(o['a'])-dB(o['a']))/.4)))
    def rz(t,idx): return [pt(o,o['a']+a[i][0]*(1-t)+b[i][0]*t,dA(o['a']+a[i][0])*(1-t)+dB(o['a']+b[i][0])*t,a[i][1]*(1-t)+b[i][1]*t) for i in idx]
    N=list(range(len(a))); G=[rz(t,N[1:]+[0]) for t in np.linspace(0,1,n+1)]; S.siec(mat,G,odwr=o['ax']==0)
    if dol: G=[[tuple(np.array(r[0])*(1-q)+np.array(r[1])*q) for q in np.linspace(0,1,4)] for r in (rz(t,[0,1]) for t in np.linspace(0,1,n+1))]; A_,B_,C_=(np.array(q,float) for q in(G[0][0],G[1][0],G[0][-1])); S.siec(mat_dol or mat,G,odwr=np.cross(B_-A_,C_-A_)[2]<0)
def rampl(o,s): return lambda a:strona_g(o,s,a)
def kawalek(o):
    for s in(0,1):
        n=o['str'][s][1]
        if not czy_zewn(n): return KAW[n]
def wykroj(S,mat,o,poly,d,gr,tyl=True):
    """wielokąt (a względem osi otworu, z) jako płyta o grubości gr wyśrodkowana w głębokości d"""
    X=(1,0,0) if o['ax']==0 else (0,1,0); n=np.cross(X,(0,0,1)); O=np.array(pt(o,o['a'],d,0))+n*gr/2; S.wyciag(mat,poly,O,X,(0,0,1),gr,tyl=tyl)
def okno(S,o,WYK):
    s=0 if czy_zewn(o['str'][0][1]) else 1; g=rama_glab(o); ex=o['str'][s][1]; inn=o['str'][1-s][1]; ob=Polygon(luk(o['w'],o['z'][0],o['z'][1],o['luk'],10)); w,z0,z1=o['w'],*o['z']
    kam=ex in('portyk',) or o['id'] in('F1-045','F1-069','F1-041','F0-049','F0-050','F0-051','F0-052','F1-035','F1-036','F1-037','F1-038')
    S.kaw='ext'; loft(S,'piaskowiec' if kam else 'tynk_bialy' if ex!='wieza' else 'kamien_wieza',o,rampl(o,0) if s==0 else (lambda a:g),w,(0,0),(lambda a:g) if s==0 else rampl(o,1),w,(0,0))
    S.kaw=KAW[inn]; W=WYK(inn); mi=W.get('oscieze','biel'); wi=o['wew']; dz=(0,.06)
    if s==0: loft(S,mi,o,lambda a:g,w,(0,0),rampl(o,1),wi,dz,mat_dol=W.get('parapet','biale_tw'))
    else: loft(S,mi,o,rampl(o,0),wi,dz,lambda a:g,w,(0,0),mat_dol=W.get('parapet','biale_tw'))
    # stolarka
    S.kaw='ext'; r=.055; kol=1 if w<.62 else 3 if o['id'] in('F1-041','F1-045') else 2; wier=3 if z1-z0<2 else 4; slup=.13 if kol==3 else .10; panes=[]; cw=(w-2*r-(kol-1)*slup)/kol; s2=.035
    zs=np.linspace(z0+r,z1-r,wier+1) if o['id']!='F1-045' else np.array([z0+r,z0+.95,z0+1.85,z0+2.4,z1-r])
    for i in range(kol):
        x0=-w/2+r+i*(cw+slup)
        for j in range(len(zs)-1):
            b=s2 if 0<j else 0; t=s2 if j<len(zs)-2 else 0
            if o['id']=='F1-045' and j in(2,3): b,t=(s2,.07) if j==2 else (.07,0)
            q=sbox(x0+s2,zs[j]+(s2 if j==0 else .014 if b==s2 else b),x0+cw-s2,zs[j+1]-(s2 if j==len(zs)-2 else .014 if t==s2 else t)); panes.append(q)
    U=unary_union(panes).intersection(ob.buffer(-r-.02,join_style=2)); kr=ob.difference(U); wykroj(S,'rama' if ex!='wieza' or True else 'rama',o,kr,g,.06)
    ram=ob.difference(ob.buffer(-r,join_style=2)); wykroj(S,'rama',o,ram.buffer(-.001),g,.10)
    X=(1,0,0) if o['ax']==0 else (0,1,0); S.arkusz('witraz_szklo' if o['id']=='F1-045' else 'szklo_okno',U,pt(o,o['a'],g,0),X,(0,0,1),detal=True)
    a0,a1=o['a']-w/2,o['a']+w/2; S.kolbox(pt(o,a0,g-.05,z0),pt(o,a1,g+.05,z1))
    # parapet zewnętrzny i uchwyt
    sg=-1 if s==0 else 1; de=strona_g(o,s,o['a'])
    if ex in('ext','portyk') and o['id'] not in('F1-045',):
        S.box('piaskowiec',pt(o,a0-.07,de+sg*.09,z0-.075),pt(o,a1+.07,de-sg*.12,z0)); 
    wi2=wi/2; di=strona_g(o,1-s,o['a']); S.kaw=KAW[inn]
    if inn not in('SCHODY-G',) : S.box(W.get('parapet','biale_tw'),pt(o,o['a']-wi2-.04,di-(-sg)*.0+(-sg)*.06,z0-.04),pt(o,o['a']+wi2+.04,di-(-sg)*.18,z0+.003))
    if not kam and ex=='ext' and de<1 and o['ax']==0: # elewacja ogrodowa: kamienne opaski ze zwornikiem (karta il. 23)
        S.kaw='ext'; op=ob.buffer(.15,join_style=2).difference(ob).intersection(sbox(-9,z0,9,99)); wykroj(S,'piaskowiec',o,op,de-.03,.06,tyl=False); S.box('piaskowiec',(o['a']-.1,de-.13,z1-.02),(o['a']+.1,de,z1+.2)); S.box('piaskowiec',(a0-.2,de-.1,z1+.15),(a1+.2,de,z1+.2))
def skrzydlo(S,o,typ,poly,d,zaw,kier,nr):
    """jedno skrzydło drzwi: poly w (x względem osi, z). Zapisywane jako osobny ruchomy obiekt."""
    x0,z0,x1,z1=poly.bounds; S.kaw=f"D|{o['id']}|{nr}"; f=o['f']; gr=.05
    mat={'stylowe':'drewno_dab','biale':'biale_tw','plyta':'drewno_jasne','krata':'zelazo','kaseton':'drewno_ciemne','szklane_ciemne':'drewno_ciemne','szklane_jasne':'drewno_jasne','ciemne_gl':'drewno_ciemne'}[typ]
    if o['id'] in('F0-023','F0-019','F0-024') : mat='boazeria_hol'
    W_=x1-x0; H=z1-z0; n=np.cross((1,0,0) if o['ax']==0 else (0,1,0),(0,0,1))
    def pl(m,q,dd,g): wykroj(S,m,o,q,d+dd*(-1 if o['ax']==0 else 1),g)
    wzd=(0,0,1)
    if typ in('krata','szklane_ciemne','szklane_jasne'):
        b=.1 if typ!='krata' else .085; dol=z0+(.55 if typ=='krata' else .8); szy=poly.buffer(-b,join_style=2).intersection(sbox(-9,dol+.05,9,99)); pan=poly.buffer(-b,join_style=2).intersection(sbox(-9,-9,9,dol-.05))
        pl(mat,poly.difference(szy).difference(pan),0,gr); pl(mat,pan,0,.025); pl(mat,pan.buffer(-.05,join_style=2),0,.04); X=(1,0,0) if o['ax']==0 else (0,1,0); O=np.array(pt(o,o['a'],d,0)); S.arkusz('szklo',szy,O,X,(0,0,1),detal=True)
        if typ=='krata':
            bx=szy.bounds
            for sg in(1,-1):
                XX=np.array(X,float)*sg; Q=affinity.scale(szy,sg,1,origin=(0,0)); lo,hi=sorted((bx[0]*sg,bx[2]*sg)); S.arkusz('krata',Q,O+np.cross(XX,(0,0,1))*.03,XX,(0,0,1),detal=True,uv=lambda q:np.stack([(q[:,0]-lo)/(hi-lo),(q[:,1]-bx[1])/(bx[3]-bx[1])],1))
            pp=pan.buffer(-.03,join_style=2)
            for i in range(5): xx=x0+b+(W_-2*b)*(i+.5)/5; S.tocz(mat,[(.018,z0+.12),(.03,z0+.3),(.018,dol-.1)],pt(o,o['a']+xx,d,0),6)
    elif typ=='stylowe':
        pl(mat,poly,0,.035); zm=z0+H*.42
        for q in(sbox(x0+.09,z0+.14,x1-.09,zm-.05),poly.buffer(-.09,join_style=2).intersection(sbox(-9,zm+.05,9,99))): pl(mat,q.difference(q.buffer(-.035,join_style=1)),0,.062); pl(mat,q.buffer(-.075,join_style=1,quad_segs=3),0,.052)
    elif typ=='biale':
        pl(mat,poly,0,.03)
        for a,b in((.12,.42),(.47,.62),(.67,.94)): q=sbox(x0+.11,z0+H*a,x1-.11,z0+H*b); pl(mat,poly.intersection(q.buffer(.02)).difference(q),0,.045)
        pl(mat,poly.difference(sbox(x0+.09,z0+.2,x1-.09,z1-.1)),0,.042)
    elif typ=='kaseton':
        pl(mat,poly,0,.04)
        for i in range(2 if W_<.7 else 3):
            for j in range(5): c=(W_-.16)/(2 if W_<.7 else 3); h=(H-.2)/5; q=sbox(x0+.08+i*c+.03,z0+.1+j*h+.03,x0+.08+i*c+c-.03,z0+.1+j*h+h-.03); pl(mat,q.difference(q.buffer(-.03,join_style=2)),0,.07); pl(mat,q.buffer(-.06,join_style=2),0,.06)
    else: pl(mat,poly,0,.045)
    xk=x1-.07 if zaw<0 else x0+.07; zk=z0+1.05; km='mosiadz' if typ in('stylowe','szklane_ciemne') else 'chrom'
    for sg in(-1,1): S.box(km,pt(o,o['a']+xk-.018,d+sg*.024,zk-.09),pt(o,o['a']+xk+.018,d+sg*.034,zk+.09)); q=xk+(.06 if zaw>0 else -.06)*1; S.box(km,pt(o,o['a']+min(xk,xk-(.11 if zaw<0 else -.11)),d+sg*.06,zk+.0),pt(o,o['a']+max(xk,xk-(.11 if zaw<0 else -.11)),d+sg*.078,zk+.02)); S.box(km,pt(o,o['a']+xk-.01,d+sg*.03,zk),pt(o,o['a']+xk+.01,d+sg*.07,zk+.02))
    zx=(x0 if zaw<0 else x1); S.drzwi.append(dict(n=S.kaw,piwot=[float(v) for v in pt(o,o['a']+zx,d,z0)],kier=kier,os=o['ax'],zaw=zaw,szer=W_,wys=H,kawalek=kawalek(o),otwor=o['id']))
def drzwi(S,o,WYK):
    n0,n1=o['str'][0][1],o['str'][1][1]; g=rama_glab(o); z0,z1=o['z']; w=o['w']; typ,ile=o['styl'][0],o['styl'][1]; fm=WYK(n0 if not czy_zewn(n0) else n1)['pod']
    for a,b,nm in((rampl(o,0),lambda a:g,n0),(lambda a:g,rampl(o,1),n1)):
        S.kaw='ext' if czy_zewn(nm) else KAW[nm]; m='piaskowiec' if czy_zewn(nm) else WYK(nm).get('osc_drzwi','biel'); wA=o['wew'] if o['id']=='F0-010' else w
        S.koliduje=True; loft(S,m,o,a,wA,(0,0),b,wA,(0,0),mat_dol='granit' if czy_zewn(nm) else (fm if fm not in('szachownica','parkiet') else 'marmur_szary')); S.koliduje=False
    if typ is None or ile==0:
        if o['id']!='F1-001': return
    ob=Polygon(luk(w,z0,z1,o['luk'],10)); r=.07 if w>.8 else .045
    # ościeżnica
    S.kaw=kawalek(o); fr=ob.difference(ob.buffer(-r,join_style=2).union(sbox(-w/2+r,z0-.1,w/2-r,z0+.3))); cm={'stylowe':'drewno_dab','biale':'biale_tw','plyta':'drewno_jasne','krata':'zelazo','kaseton':'drewno_ciemne','szklane_ciemne':'drewno_ciemne','szklane_jasne':'drewno_jasne','ciemne_gl':'drewno_ciemne'}[typ]
    if o['id'] in('F0-023','F0-019','F0-024'): cm='boazeria_hol'
    wykroj(S,cm,o,fr,g,.12); X=(1,0,0) if o['ax']==0 else (0,1,0)
    if o['id']=='F1-001': # szeroko otwarte skrzydła jak w filmie 26-28 s
        return
    inn=ob.buffer(-r,join_style=2).union(ob.intersection(sbox(-w/2+r,z0,w/2-r,z0+.4))).intersection(ob)
    if o['id']=='F0-007': # naświetle
        zt=z0+2.05; top=inn.intersection(sbox(-9,zt,9,99)); inn=inn.intersection(sbox(-9,-9,9,zt-.01)); pp=unary_union([sbox(top.bounds[0]+.05+i*(w-2*r-.1)/6+.015,zt+.06+j*.2,top.bounds[0]+.05+(i+1)*(w-2*r-.1)/6-.015,zt+.24+j*.2) for i in range(6) for j in range(2)]).intersection(top.buffer(-.02)); wykroj(S,cm,o,top.difference(pp),g,.05); S.arkusz('szklo',pp,pt(o,o['a'],g,0),X,(0,0,1),detal=True)
    # kierunek otwierania: do większego pomieszczenia, wejścia do środka
    A=[0 if czy_zewn(n) else Polygon(SALE[n]['p']).area for n in(n0,n1)]; kier=1 if A[1]>A[0] else -1
    if o['id'] in('F0-012','F0-084','F2-20','F1-015','F0-016','F1-005'): kier=-kier
    inn=inn.buffer(-.004,join_style=2)
    if ile==2:
        c=0 if o['id']!='F0-007' else -.12
        skrzydlo(S,o,typ,inn.intersection(sbox(-9,-9,c-.002,99)),g,-1,kier,0); skrzydlo(S,o,typ,inn.intersection(sbox(c+.002,-9,9,99)),g,1,kier,1)
    else: skrzydlo(S,o,typ,inn,g,-1,kier,0)
    # opaski
    for s,nm in((0,n0),(1,n1)):
        if czy_zewn(nm) or typ in('szklane_jasne','plyta','ciemne_gl'): continue
        S.kaw=KAW[nm]; dd=strona_g(o,s,o['a']); sg=1 if s==0 else -1; sg=-sg; op=ob.buffer(.11,join_style=2).difference(ob).intersection(sbox(-9,z0,9,99)); wykroj(S,cm,o,op,dd-sg*.0+(.015 if s==1 else -.015),.03)
        if typ=='stylowe' and ile==2 and o['luk'] and (o['f']==1): # zwieńczenie muszlowe, karta il. 82
            for t in np.linspace(-1,1,7): S.elips(cm,pt(o,o['a']+t*.26,dd+(.03 if s==1 else -.03),z1+.15+.09*(1-t*t)),(.05,.03,.075) if o['ax']==0 else (.03,.05,.075),6,4)
# ------------------------------------------------ schody
def bieg(P0,kier,bok,n,gl,szer):
    """prostokątne stopnie: P0 róg początku, kier: kierunek wznoszenia, bok: wektor w poprzek"""
    P0,k,b=np.array(P0,float),np.array(kier,float),np.array(bok,float); return [Polygon([P0+k*i*gl,P0+k*i*gl+b*szer,P0+k*(i+1)*gl+b*szer,P0+k*(i+1)*gl]) for i in range(n)]
def zabieg(piw,a0,a1,n,obszar):
    r=9; o=[]
    for i in range(n): t0,t1=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n; o.append(Polygon([piw]+[(piw[0]+r*math.cos(t),piw[1]+r*math.sin(t)) for t in np.linspace(t0,t1,4)]).buffer(0).intersection(obszar))
    return o
def stopnie(S,L,z0,z1,mt,mr,gr=.06,nos=.03):
    h=(z1-z0)/(len(L)+1); S.koliduje=True
    for i,P in enumerate(L):
        P=shapely.geometry.polygon.orient(P); z=z0+(i+1)*h; S.wyciag(mt,P,(0,0,z),(1,0,0),(0,1,0),.045 if mt!='marmur' else .05,mat_bok=mt)
        # podstopnica i spód
        c=np.asarray(P.exterior.coords)[:-1]; b=z-h-(.02 if i else 0)-.09
        for j in range(len(c)):
            a,q=c[j],c[(j+1)%len(c)]; S.poly(mr,[(a[0],a[1],b),(q[0],q[1],b),(q[0],q[1],z-.045),(a[0],a[1],z-.045)],uv=[(0,0),(np.linalg.norm(q-a)/1.0,0),(np.linalg.norm(q-a)/1.0,1),(0,1)] if mr=='podstopnica' else None)
        S.arkusz(mr if mr!='podstopnica' else 'zelazo',affinity.scale(P,1,-1,origin=(0,0)),(0,0,b),(1,0,0),(0,-1,0),detal=True)
    S.koliduje=False; return h
def balustrada(S,mat,P,styl='drewno',h=.9,co=.14,slup=(True,True)):
    """P: łamana 3D po krawędzi biegu"""
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]; n=max(2,int(d[-1]/co)); Q=np.stack([np.interp(np.linspace(0,d[-1],n+1),d,P[:,i]) for i in range(3)],1)
    S.rura(mat,Q+[0,0,h],.032,8); m='zelazo' if styl=='metal' else mat
    for i,q in enumerate(Q):
        if styl=='metal': S.tocz(m,[(.009,0),(.009,.25*h),(.02,.3*h),(.009,.35*h),(.009,.62*h),(.02,.66*h),(.009,.7*h),(.009,h)],q,5)
        else: S.tocz(m,[(.014,0),(.014,.12*h),(.024,.2*h),(.012,.35*h),(.022,.5*h),(.012,.68*h),(.022,.8*h),(.014,.9*h),(.014,h)],q,6)
    for e,k in zip((0,-1),slup):
        if k: q=Q[e]; S.box(mat,q-[.05,.05,0],q+[.05,.05,h*.98]); S.elips(mat,q+[0,0,h+.07],.065,8,5)
    for a,b in zip(P[:-1],P[1:]): 
        o=S.koliduje; S.koliduje=True; L,V=S.L,S.V; S.L,S.V={},{}; S.poly('x',[a,b,b+[0,0,1.1],a+[0,0,1.1]]); S.L,S.V=L,V; S.koliduje=o
def schody(S):
    p,q=ZP[0],ZP[1]
    # główna klatka: 20 stopnic, 21 podniesień po 15,9 cm (założenie; rzut 1983 pokazuje ok. 20)
    S.kaw='p0M1'; cx,cy,r=AP; ob=Polygon(SALE['SCHODY-G']['p']).union(sbox(20.6,11.1,22.55,12.2)); jad=Point(cx,cy).buffer(.17); ob2=ob.difference(sbox(cx-.17,11.0,cx+.17,cy)).difference(jad)
    L=[P.intersection(sbox(20.95,11,22.55,14)) for P in bieg((cx+.17,11.2),(0,1),(1,0),7,(cy-11.2)/7,1.95)]
    kat=[0,20,40,60,120,140,160,180]; L+=[zabieg((cx,cy),math.radians(a),math.radians(b),1,ob2)[0] for a,b in zip(kat,kat[1:])]
    L+=[P.intersection(ob2.union(sbox(18.61,11.4,19.95,12.2))) for P in bieg((cx-.17,cy),(0,-1),(-1,0),6,(cy-11.42)/6,1.95)]
    h=(q-p)/21
    S.koliduje=True
    for i,P in enumerate(L):
        for g in (P.geoms if hasattr(P,'geoms') else [P]):
            if g.area<.01: continue
            g=shapely.geometry.polygon.orient(g); z=p+(i+1)*h; S.wyciag('marmur',g,(0,0,z),(1,0,0),(0,1,0),.05); inn=g.buffer(-.001)
            c=np.asarray(g.exterior.coords)[:-1]; b=z-h-.16
            for j in range(len(c)): S.poly('marmur',[(c[j][0],c[j][1],b),(c[(j+1)%len(c)][0],c[(j+1)%len(c)][1],b),(c[(j+1)%len(c)][0],c[(j+1)%len(c)][1],z-.05),(c[j][0],c[j][1],z-.05)])
            S.arkusz('marmur_szary',affinity.scale(g,1,-1,origin=(0,0)),(0,0,b),(1,0,0),(0,-1,0),detal=True)
            # szary pas środkowy stopnia (film 22-24 s)
            pas=g.intersection(Point(cx,cy).buffer(1.62).difference(Point(cx,cy).buffer(.62)) if 7<=i<14 else (sbox(cx+.62,0,cx+1.62,40) if i<7 else sbox(cx-1.62,0,cx-.62,40))); S.arkusz('marmur_szary',pas,(0,0,z+.004),(1,0,0),(0,1,0),detal=True)
    # ściana międzybiegowa: na parterze od wejścia do apsydy, góra wznosi się za biegiem
    zt=lambda i:p+i*h
    prof=[(11.35,p),(cy,p),(cy,zt(14)+.75),(12.9,zt(14)+.8),(12.4,zt(9)+.75),(11.9,zt(5)+.85),(11.5,zt(3)+.6),(11.38,zt(2)+.35)]
    S.wyciag('marmur',affinity.scale(Polygon(prof),-1,1,origin=(0,0)),(cx-.15,0,0),(0,-1,0),(0,0,1),.3,tyl=True)
    S.tocz('marmur',[(.15,p),(.15,zt(14)+.75),(.0,zt(14)+.78)],(cx,cy,0),14,0,math.pi)
    # przy górnym biegu: niski murek
    G=[(cy,zt(14)+.02),(cy,zt(14)+.78),(11.6,q+.72),(11.45,q+.72),(11.45,q-.15),(11.6,q-.15)]; S.wyciag('marmur',affinity.scale(Polygon(G),-1,1,origin=(0,0)),(cx-.36,0,0),(0,-1,0),(0,0,1),.16,tyl=True)
    S.koliduje=False; lew(S,(cx,12.55,zt(11)+.62)); 
    S.koliduje=True; S.box('marmur',(18.61,11.0,q-.3),(19.95,11.44,q-.002)); S.koliduje=False
    # konsola z ornamentem (il. 79)
    for t in np.linspace(0,1,7): S.elips('marmur',(cx+.1*math.sin(t*9),11.33-.02,p+.35+t*.5),(.07,.05,.06),7,5)
    # prawe skrzydło: 18 x 18,6 cm (rysunek 2006)
    S.kaw='p0W'; pk=(6.25,27.05); nar=sbox(5.1,27.05,6.25,28.2); L=bieg((5.1,25.3),(0,1),(1,0),7,.25,1.15)+zabieg(pk,math.pi,math.pi/2,3,nar)+bieg((6.25,27.05),(1,0),(0,1),7,.243,1.15)
    h=stopnie(S,L,p,q,'deski','drewno_ciemne'); balustrada(S,'drewno_ciemne',[(6.25,25.35,p+h),(6.25,27.05,p+8*h),(6.25,27.05,p+11*h),(7.95,27.05,q)],slup=(True,False))
    bok=Polygon([(25.45,p),(27.05,p),(27.05,p+7.6*h)]); S.wyciag('drewno_ciemne',bok,(6.262,0,0),(0,1,0),(0,0,1),.03); 
    for i in range(3): x=25.95+i*.38; zz=p+(x-25.3)/.25*h; S.box('drewno_ciemne',(6.262,x,p+.1),(6.28,x+.05,zz))
    S.kaw='p1W'; balustrada(S,'drewno_jasne',[(7.95,27.05,q),(6.25,27.05,q),(6.25,25.9,q),(5.1,25.9,q)][0:4]); 
    # na poddasze 19 x 16,84 cm
    S.kaw='p1W'; L=bieg((.65,26.15),(0,-1),(1,0),6,.2583,1.3)+zabieg((1.95,24.6),math.pi,1.5*math.pi,5,sbox(.65,23.2,1.95,24.6))+bieg((1.95,23.2),(1,0),(0,1),7,.25,1.35)
    h=stopnie(S,L,q,ZP[2],'drewno_jasne','drewno_jasne'); balustrada(S,'drewno_jasne',[(1.95,26.1,q+h),(1.95,24.6,q+7*h)],slup=(True,True))
    # lewe skrzydło: 19 podniesień (założenie z rzutu)
    S.kaw='p0E'; naro=Polygon(SALE['SCHODY-E']['p']).intersection(sbox(45.2,22.3,46.35,23.7)); L=bieg((46.3,25.0),(0,-1),(-1,0),5,.26,1.1)+zabieg((45.2,23.7),0,-math.pi/2,4,naro.union(sbox(45.2,22.6,45.4,23.7)))+bieg((45.2,22.45),(-1,0),(0,1),9,.2667,1.25)
    h=stopnie(S,L,p,q,'deski','drewno_ciemne'); balustrada(S,'drewno_ciemne',[(45.2,24.95,p+h),(45.2,23.7,p+6*h),(45.2,23.7,p+10*h),(42.8,23.72,q)],styl='metal',slup=(True,False))
    S.kaw='p1E'; balustrada(S,'drewno_ciemne',[(42.8,22.35,q),(42.8,23.75,q),(45.15,23.75,q),(45.15,24.22,q),(46.3,24.22,q)][1:]); 
    # boczne metalowe (il. 7-8 opisu, film 48-50 s): 19 podniesień
    S.kaw='p0M2'; ob=sbox(33.3,3.75,35.15,4.7); L=bieg((33.3,2.5),(0,1),(1,0),5,.25,.88)+zabieg((34.22,3.75),math.pi,0,8,ob)+bieg((35.15,3.75),(0,-1),(-1,0),5,.26,.9)
    h=stopnie(S,L,p,q,'deski','podstopnica'); balustrada(S,'drewno_dab',[(34.2,2.5,p+h),(34.2,3.75,p+6*h)],styl='metal'); balustrada(S,'drewno_dab',[(34.24,3.75,p+13*h),(34.24,2.45,q)],styl='metal'); S.kaw='p1M2'; balustrada(S,'drewno_dab',[(33.3,2.45,q),(34.22,2.45,q)],styl='metal')
    # wieża, I piętro: bieg przy ścianie, dalej brak rzutu
    S.kaw='p1M1'; L=bieg((5.55,3.4),(0,-1),(1,0),0,.25,.8) ; L=bieg((8.5,3.5),(-1,0),(0,1),8,.25,.8); stopnie(S,L,q,q+1.75,'deski','drewno_ciemne'); S.wyciag('deski',sbox(5.55,3.5,6.5,4.3),(0,0,q+1.75),(1,0,0),(0,1,0),.08,tyl=True)
def lew(S,c):
    """uproszczona marmurowa figura lwa z rogiem obfitości (il. 77-78)"""
    x,y,z=c; m='marmur'
    S.elips(m,(x,y+.05,z+.2),(.14,.34,.17),12,8); S.elips(m,(x,y-.2,z+.3),(.15,.17,.2),12,8); S.elips(m,(x,y-.3,z+.47),(.13,.14,.14),12,8); S.elips(m,(x,y-.41,z+.43),(.07,.09,.07),8,6)
    for t in np.linspace(0,2*math.pi,9)[:-1]: S.elips(m,(x+.12*math.cos(t),y-.24,z+.47+.13*math.sin(t)),(.055,.09,.055),6,4)
    for s in(-1,1): S.rura(m,[(x+s*.1,y-.2,z+.2),(x+s*.11,y-.33,z+.1),(x+s*.1,y-.42,z+.0)],[.06,.05,.055],7); S.rura(m,[(x+s*.11,y+.25,z+.2),(x+s*.13,y+.12,z+.02),(x+s*.12,y-.02,z)],[.09,.06,.05],7); S.elips(m,(x+s*.09,y-.26,z+.6),(.03,.03,.045),6,4)
    P=[(x,y-.36,z-.12),(x,y-.42,z+.1),(x,y-.45,z+.35),(x,y-.47,z+.62)]; S.rura(m,P,[.03,.055,.085,.13],12); S.tocz(m,[(.13,0),(.16,.03),(.15,.05),(.10,.04),(.0,-.02)],(x,y-.47,z+.62),12)
def stolarka(S,WYK):
    for o in OTW: (okno if o['kind']=='window' else drzwi)(S,o,WYK)
