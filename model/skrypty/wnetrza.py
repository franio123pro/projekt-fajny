"""Wykończenie i wyposażenie pomieszczeń. Każde pomieszczenie ma źródło i pewność w POM; bez zdjęcia zostaje neutralne i puste („nieustalone”)."""
from dachy import *
PASY=lambda z=0:[(.88,'jasny_pas'),(1.38,'braz_pas'),(None,'krem')]
N0=dict(pod='linoleum',sc=[(None,'neutral')])
WY={
 'HALL-0':dict(pod='szachownica',obr=PI/4,sc=[(None,'boazeria_hol')],sufm='boaz_strop',oscieze='boazeria_hol',parapet='boazeria_hol',osc_drzwi='boazeria_hol'),
 'OGROD-0':dict(pod='szachownica',obr=PI/4,sc=[(1.15,'boazeria_hol'),(2.62,'flizy_sciana'),(None,'biel')],osc_drzwi='boazeria_hol'),
 'DELFT':dict(pod='plytki_marmur',sc=[(None,'biel')]),
 'GAB-DYR':dict(pod='parkiet_d',sc=[(None,'boazeria')],oscieze='boazeria',parapet='boazeria',osc_drzwi='boazeria'),
 'GAB-W0':dict(pod='parkiet_d',sc=[(2.35,'boazeria_hol'),(None,'biel')],oscieze='boazeria_hol',parapet='boazeria_hol',osc_drzwi='boazeria_hol'),
 'SAL-E0':dict(pod='szachownica',obr=PI/4,sc=[(None,'biel')]),'BIBL':dict(pod='deski',sc=[(None,'biel')]),
 'KOMINK':dict(pod='plytki_marmur',sc=[(None,'biel')]),'KL-S0':dict(pod='lastriko',sc=[(1.4,'jasny_pas'),(1.9,'krem'),(None,'krem')]),'KL-S1':dict(pod='deski',sc=[(None,'krem')]),
 'WIEZA-0':dict(pod='lastriko',sc=[(None,'biel')],suf='sklepienie'),'7':dict(pod='linoleum',sc=[(None,'neutral')],suf='sklepienie'),'SKLEP-W':dict(pod='linoleum',sc=[(None,'neutral')],suf='sklepienie'),'SKLEP-W2':dict(pod='linoleum',sc=[(None,'neutral')],suf='sklepienie'),
 'SKLEP-E':dict(pod='deski',sc=[(None,'biel')],suf='sklepienie'),'14':dict(pod='linoleum',sc=[(None,'neutral')],suf='sklepienie'),
 'SCHODY-G':dict(pod='marmur_szary',sc=[(None,'szary_marmur_sc')],oscieze='szary_marmur_sc',parapet='marmur',osc_drzwi='szary_marmur_sc'),'PORTAL':dict(pod='granit',sc=[(None,'tynk_bialy')]),
 'KOR-0W':dict(pod='lastriko',sc=[(None,'neutral')]),'KOR-W0':dict(pod='lastriko',sc=PASY()),
 'SCHODY-W':dict(pod='lastriko',sc=PASY()),'WIATR-W':dict(pod='lastriko',sc=PASY()),'SCHODY-W1':dict(pod='linoleum',sc=PASY(),parapet='drewno_dab'),'ZAP-W1':dict(pod='linoleum',sc=PASY(),parapet='drewno_dab'),'22-P':dict(pod='linoleum',sc=PASY()),'21-P':dict(pod='linoleum',sc=PASY(),parapet='drewno_dab'),
 'SCHODY-E':dict(pod='lastriko',sc=PASY()),'SCHODY-E1':dict(pod='linoleum',sc=PASY(),parapet='drewno_dab'),
 'HALL-1':dict(pod='parkiet',sc=[(1.2,'krem'),(None,'biel')]),'18':dict(pod='parkiet',sc=[(1.2,'krem'),(None,'biel')]),'HIST':dict(pod='parkiet_d',sc=[(1.05,'braz_ciemny'),(None,'biel')]),
 '15':dict(pod='linoleum',sc=[(None,'biel')]),'17':dict(pod='linoleum',sc=[(None,'biel')]),'16':dict(pod='linoleum',sc=[(None,'biel')]),'24':dict(pod='linoleum',sc=[(1.2,'krem'),(None,'biel')]),'WIEZA-1':dict(pod='deski',sc=[(None,'tynk_szary')]),
 '21':dict(pod='linoleum',sc=[(1.2,'limonka'),(None,'biel')]),'22':dict(pod='linoleum',sc=[(1.2,'krem'),(None,'biel')]),'22a':dict(pod='linoleum',sc=[(1.2,'niebieskawy'),(None,'biel')]),'PN':dict(pod='plytki_marmur',sc=[(1.2,'krem'),(None,'biel')]),
 'PODD-14':dict(pod='linoleum',sc=[(None,'zielony')]),'PODD-15':dict(pod='linoleum',sc=PASY()),'PODD-20':dict(pod='linoleum',sc=[(None,'krem')]),'PODD-18':dict(pod='linoleum',sc=[(None,'morelowy')]),
}
for k in('WC-0A','WC-0B'): WY[k]=dict(pod='plytki_wc_podl',sc=[(2.05,'plytki_wc'),(None,'biel')])
def WYK(k): return WY.get(k,N0)
# --- źródła: (nazwa, źródło, pewność)
POM={}
def opis(csv_path=ROOT+'/sale.csv'):
    import csv
    for r in csv.DictReader(open(csv_path,encoding='utf8')): POM[r['id_w_planie']]=(r['ustalenie'],r['podstawa'],r['pewnosc'])
    return POM
# ================= narzędzia
def rm(k): return Polygon(SALE[k]['p']).bounds
# Współrzędne wyposażenia w wnetrza() zapisano w obrysach sal z meble_ref; mp() przenosi punkt do aktualnego obrysu tej samej sali,
# więc korekta ścian w palac.json przesuwa też meble, lampy i belki. Sam mebel zachowuje wymiary.
REF=D['meble_ref']; AKT=[None]
def mp(x,y,k=None):
    k=k or AKT[0]
    if k not in REF: return x,y
    a,b=REF[k],rm(k); return b[0]+(x-a[0])*(b[2]-b[0])/(a[2]-a[0]),b[1]+(y-a[1])*(b[3]-b[1])/(a[3]-a[1])
naw_=naw
def naw(S,x,y,z,a,k=None): x,y=mp(x,y,k); return naw_(S,x,y,z,a)
def SB(S,m,a,b,**q): (x0,y0),(x1,y1)=mp(*a[:2]),mp(*b[:2]); S.box(m,(x0,y0,a[2]),(x1,y1,b[2]),**q)
def nas(S,k,s,t,dz=0):
    b=rm(k); z=SALE[k]['z0']+dz; x,y=mp(t,t,k); return {'N':naw_(S,x,b[3],z,'S'),'S':naw_(S,x,b[1],z,'N'),'E':naw_(S,b[2],y,z,'W'),'W':naw_(S,b[0],y,z,'E')}[s]
def stoi(S,k,x,y,a=0): return naw(S,x,y,SALE[k]['z0'],a,k)
def swiatlo(S,x,y,z,moc,kol=(1,.93,.82),r=.12): p=S.t([(x,y,z)])[0]; S.swiatla.append(dict(p=[float(v) for v in p],moc=moc,kol=kol,r=r))
def sciany_(k):
    s=SALE[k]
    for a,b in krawedzie(s['p']):
        L=np.linalg.norm(b-a); fr=sbox(0,s['z0'],L,s['z1'])
        for f in ([0,1] if k=='SCHODY-G' else [s['f']]):
            for o,P in wyciecia(k,f,a,b,s['z0'],s['z1']): fr=fr.difference(P)
        d=(b-a)/L; M=np.eye(4); M[:3,0]=(-d[0],-d[1],0); M[:3,1]=(d[1],-d[0],0); M[:3,3]=(b[0],b[1],0); yield M,L,affinity.scale(fr,-1,1,origin=(L/2,0))
def listwa(S,k,mat='drewno_ciemne',h=.1,gr=.018):
    z0=SALE[k]['z0']
    for M,L,fr in sciany_(k):
        if L<.12: continue
        o=S.push(M); lico(S,mat,fr.intersection(sbox(0,z0,L,z0+h)),-gr,gr); S.M=o
def boazeria(S,k,pietra,mat,dw=.8,gr=.035,odst=.1):
    """płycinowa boazeria: ramy i płyciny w rzędach pietra=[(z0,z1),...] (od podłogi)"""
    z0=SALE[k]['z0']
    for M,L,fr in sciany_(k):
        if L<.15: continue
        o=S.push(M); fr=fr.buffer(-.0); n=max(1,int(round(L/dw)))
        for a,b in pietra:
            R=fr.intersection(sbox(0,z0+a,L,z0+b)); C=[sbox(i*L/n+odst/2,z0+a+odst*.6,(i+1)*L/n-odst/2,z0+b-odst*.6) for i in range(n)]; ok=[c for c in C if c.intersection(R).area>c.area*.985 and min(c.bounds[2]-c.bounds[0],c.bounds[3]-c.bounds[1])>.12]
            lico(S,mat,R.difference(unary_union(ok)) if ok else R,-gr,gr)
            for c in ok: 
                w=min(c.bounds[2]-c.bounds[0],c.bounds[3]-c.bounds[1]); lico(S,mat,c.buffer(-.012,join_style=2).difference(c.buffer(-.035,join_style=2)),-gr*.72,.02)
                if w>.25: lico(S,mat,c.buffer(-.085,join_style=2),-gr*.62,.02)
        z=z0+pietra[-1][1]; S.M=o
        o=S.push(M); lico(S,mat,fr.intersection(sbox(0,z-.05,L,z)),-gr-.045,gr+.045); lico(S,mat,fr.intersection(sbox(0,z0,L,z0+.13)),-gr-.02,gr+.02); S.M=o
def gzyms(S,k,mat='stiuk',h=.14,w=.14,z=None,p=None):
    z=z or SALE[k]['z1']; P=p or SALE[k]['p']; S.profil(mat,[(0,z-h),(w*.15,z-h*.95),(w*.2,z-h*.7),(w*.55,z-h*.35),(w*.75,z-h*.25),(w*.8,z-h*.1),(w,z-h*.06),(w,z)],P,1,zamk=True)
def pierscien(S,P,z,m='stiuk',r=.035): S.rura(m,[(x,y,z) for x,y in P]+[(P[0][0],P[0][1],z)],r,6,False)
def czterolisc(cx,cy,a,b,n=64,k=.22,plat=4): return [(cx+a*(1+k*abs(math.cos(plat*t/2))-k)*math.cos(t),cy+b*(1+k*abs(math.cos(plat*t/2))-k)*math.sin(t)) for t in np.arange(n)*2*PI/n]
def sztukateria(S,k,cx,cy,a,b,styl=0):
    cx,cy=mp(cx,cy,k); z=SALE[k]['z1']; pierscien(S,czterolisc(cx,cy,a,b),z); pierscien(S,czterolisc(cx,cy,a*.9,b*.9),z,r=.02)
    if styl:
        rg=np.random.default_rng(3); 
        for i in range(8): 
            t=PI/8+i*PI/4; x,y=cx+a*.98*math.cos(t),cy+b*.98*math.sin(t); S.rura('stiuk',[(x+.32*(1-q)*math.cos(t+q*7),y+.32*(1-q)*math.sin(t+q*7),z) for q in np.linspace(0,.92,16)],.025,5)
            for j in range(3): S.elips('stiuk',(x+.12*math.cos(t+j*2.1),y+.12*math.sin(t+j*2.1),z),(.09,.05,.025),7,4)
        S.tocz('stiuk',[(0,z-.06),(.12,z-.05),(.2,z-.02),(.34,z-.015),(.36,z)],(cx,cy,0),20)
def sklepienie(S,k,x0,y0,x1,y1,zs=1.75,zt=None,n=22,m='biel',zebra=False):
    s=SALE[k]; z0=s['z0']; T=(zt or s['z1']-.04); cx,cy,a,b=(x0+x1)/2,(y0+y1)/2,(x1-x0)/2,(y1-y0)/2; h=T-z0-zs
    t=np.sin(np.linspace(-1,1,n+1)*PI/2); X,Y=np.meshgrid(cx+a*t,cy+b*t,indexing='ij'); f=lambda q:z0+zs+h*np.sqrt(np.clip(1-q*q,0,1)); Zz=np.maximum(f(t)[:,None],f(t)[None,:])
    for o in OTW:
        if o['f']!=s['f'] or not any(c[1]==k for c in o['str']): continue
        q=np.abs((X if o['ax']==0 else Y)-o['a'])/(o['wew']/2+.12); Zz=np.maximum(Zz,np.where(q<1,o['z'][1]+.06+(.12*np.sqrt(np.clip(1-q*q,0,1))),0))
    S.siec(m,np.stack([X,Y,np.minimum(Zz,s['z1']-.005)],-1),odwr=True)
    if zebra:
        for sg in(-1,1): S.rura('stiuk',[(cx+a*q,cy+sg*b*q,f(abs(q))-.02) for q in t],.05,6,False)
# ================= meble
def nogi(S,m,w,d,h,r=.02,x0=0,y0=0):
    for i in(-1,1):
        for j in(-1,1): S.box(m,(x0+i*(w/2-r)-r,y0+j*(d/2-r)-r,0),(x0+i*(w/2-r)+r,y0+j*(d/2-r)+r,h),pomin='dg')
def stol(S,w,d,h=.75,blat='zoltobrazowe',nog='szare_tw',gr=.03,r=.02):
    S.box(blat,(-w/2,-d/2,h-gr),(w/2,d/2,h)); nogi(S,nog,w-.06,d-.06,h-gr,r); S.box(nog,(-w/2+.05,-d/2+.05,h-gr-.05),(w/2-.05,d/2-.05,h-gr),pomin='g'); S.kolbox((-w/2,-d/2,0),(w/2,d/2,h))
def krzeslo(S,sie='zoltobrazowe',nog='szare_tw',kol=False):
    S.box(sie,(-.2,-.2,.43),(.2,.2,.455)); G=[[(x,.19+.05*(z-.6)+.02*math.cos(x*8),z) for x in(-.19,-.1,0,.1,.19)] for z in(.62,.72,.82)]; S.siec(sie,G); S.siec(sie,np.array(G)+[0,.014,0],odwr=True)
    for i in(-1,1): S.rura(nog,[(i*.18,-.2,0),(i*.18,-.17,.43)],.012,5); S.rura(nog,[(i*.18,.24,0),(i*.18,.17,.43),(i*.18,.215,.84)],.012,5)
    if kol: S.kolbox((-.2,-.2,0),(.2,.22,.8))
def krzeslo_dr(S,m='drewno_dab',t='tkan_kremowa'):
    nogi(S,m,.44,.42,.44,.02); S.box(m,(-.23,-.22,.4),(.23,.22,.45)); S.elips(t,(0,-.01,.455),(.21,.2,.045),12,5)
    for i in(-1,1): S.box(m,(i*.2-.022,.18,.44),(i*.2+.022,.225,1.0))
    S.box(m,(-.22,.18,.92),(.22,.225,1.02)); S.box(t,(-.13,.185,.55),(.13,.215,.9)); S.box(m,(-.2,.185,.5),(.2,.215,.55)); S.kolbox((-.2,-.2,0),(.2,.22,.9))
def krzeslo_tap(S,m='niebieskie_tw',n='biale_tw'):
    nogi(S,n,.42,.44,.42,.02); S.box(m,(-.23,-.24,.3),(.23,.24,.48)); S.siec(m,[[(x,.2+.08*(z-.45),z) for x in(-.23,.23)] for z in(.45,.7,.98)]); S.siec(m,[[(x,.27+.08*(z-.45),z) for x in(-.23,.23)] for z in(.45,.7,.98)],odwr=True)
    for i in(-1,1): S.poly(m,[(i*.23,.2,.45),(i*.23,.27,.45),(i*.23,.3124,.98),(i*.23,.2424,.98)][::i])
    S.poly(m,[(-.23,.2424,.98),(.23,.2424,.98),(.23,.3124,.98),(-.23,.3124,.98)]); S.kolbox((-.23,-.24,0),(.23,.3,.95))
def krzeslo_bi(S):
    m='biale_tw'; S.tocz(m,[(.0,.43),(.19,.43),(.2,.45),(.19,.47),(0,.475)],(0,0,0),14)
    for t in(.6,2.54,3.9,5.5): S.rura(m,[(.17*math.cos(t),.17*math.sin(t),.44),(.21*math.cos(t),.21*math.sin(t),0)],.014,5)
    S.rura(m,[(-.18,.12,.45),(-.19,.2,.75),(-.1,.24,.88),(.1,.24,.88),(.19,.2,.75),(.18,.12,.45)],.013,6); S.rura(m,[(-.1,.17,.46),(-.1,.22,.75),(.1,.22,.75),(.1,.17,.46)],.01,5)
def krzeslo_ob(S,m='czarne_tw'):
    for t in np.arange(5)*2*PI/5: S.rura('czarne_tw',[(0,0,.12),(.28*math.cos(t),.28*math.sin(t),.06)],[.03,.018],5); S.elips('czarne_tw',(.28*math.cos(t),.28*math.sin(t),.03),.03,6,4)
    S.tocz('chrom',[(.025,.1),(.025,.42)],(0,0,0),8); S.box(m,(-.24,-.24,.42),(.24,.24,.5)); S.siec(m,[[(x,.25-.05*math.cos(x*5),z) for x in(-.22,-.1,0,.1,.22)] for z in(.55,.75,1.0,1.08)]); S.siec(m,[[(x,.29-.05*math.cos(x*5),z) for x in(-.22,-.1,0,.1,.22)] for z in(.55,.75,1.0,1.08)],odwr=True); S.box(m,(-.03,.2,.44),(.03,.25,.6)); S.kolbox((-.25,-.25,0),(.25,.28,1))
def lawka_szk(S,ucz=2):
    stol(S,1.3 if ucz==2 else .7,.5)
    for x in((-.32,.32) if ucz==2 else (0,)): o=S.push(Tr(x,.42)); krzeslo(S,kol=False); S.M=o
def klasa(S,k,x0,y0,x1,y1,nx,ny,a):
    """ławki w siatce; a: kierunek zwrotu uczniów"""
    for i in range(nx):
        for j in range(ny): 
            with stoi(S,k,x0+(x1-x0)*(i/(nx-1) if nx>1 else .5),y0+(y1-y0)*(j/(ny-1) if ny>1 else .5),a): lawka_szk(S)
def fotel(S,m='tkanina'):
    S.box(m,(-.42,-.38,.08),(.42,.4,.38)); S.elips(m,(0,-.05,.4),(.32,.36,.12),14,6); G=[[(.47*math.cos(t),.05+.42*math.sin(t),z) for t in np.linspace(-.35,PI+.35,15)] for z in(.1,.5,.62)]
    for i in(-1,1): S.elips(m,(i*.4,-.02,.5),(.13,.42,.14),10,7)
    S.elips(m,(0,.36,.62),(.44,.14,.27),14,8); S.kolbox((-.5,-.42,0),(.5,.5,.8))
def sofa(S,w=1.7,m='czarne_tw'):
    S.box(m,(-w/2,-.4,.06),(w/2,.42,.36)); 
    for i in range(3): S.elips(m,(-w/2+w*(i+.5)/3,-.05,.38),(w/6,.36,.1),12,5); S.elips(m,(-w/2+w*(i+.5)/3,.3,.6),(w/6,.14,.26),12,7)
    for i in(-1,1): S.elips(m,(i*w/2,0,.45),(.13,.42,.17),10,7)
    S.kolbox((-w/2-.1,-.42,0),(w/2+.1,.45,.8))
def stolik(S,w=1.1,d=.6,h=.5,m='drewno_ciemne'): S.box(m,(-w/2,-d/2,h-.05),(w/2,d/2,h)); S.box(m,(-w/2+.1,-d/2+.08,0),(-w/2+.16,d/2-.08,h-.05)); S.box(m,(w/2-.16,-d/2+.08,0),(w/2-.1,d/2-.08,h-.05)); S.box(m,(-w/2+.16,-.02,.12),(w/2-.16,.02,h-.05)); S.kolbox((-w/2,-d/2,0),(w/2,d/2,h))
def doniczka(S,r=.1,h=.18,m='donica'): S.tocz(m,[(r*.7,0),(r,h),(r*1.05,h),(r*1.05,h+.01),(r*.9,h-.01),(0,h-.02)],(0,0,0),12); S.tocz('ziemia_don',[(0,h-.015),(r*.95,h-.015)][::-1],(0,0,0),10)
def lisc(S,p,k,L,w,gi=.4,m='roslina',n=5):
    """liść: zakrzywiony pas"""
    k=np.array(k,float); k/=np.linalg.norm(k); b=np.cross(k,(0,0,1)); b=b/np.linalg.norm(b) if np.linalg.norm(b)>.05 else np.array([1.,0,0]); G=[]
    for t in np.linspace(0,1,n): c=np.array(p)+k*L*t+np.array([0,0,-gi*L*t*t]); q=w*math.sin(PI*min(.98,.12+.86*t))**.8/2; G.append([c-b*q,c+[0,0,-.12*q],c+b*q])
    S.siec(m,G); S.siec(m,G,odwr=True)
def roslina(S,typ='fikus',h=1.0,z=0,sd=1):
    R=np.random.default_rng(sd)
    if typ=='sansew':
        for i in range(11): t=R.uniform(0,2*PI); lisc(S,(.05*math.cos(t),.05*math.sin(t),z),(.16*math.cos(t),.16*math.sin(t),1),h*R.uniform(.6,1),.05,.02)
    elif typ=='trawa':
        for i in range(22): t=R.uniform(0,2*PI); lisc(S,(0,0,z),(math.cos(t),math.sin(t),1.3),h*R.uniform(.7,1.1),.022,.9)
    elif typ=='bluszcz':
        for i in range(26): t=R.uniform(0,2*PI); q=R.uniform(.05,1); p=(.22*math.cos(t)*q**.5,.22*math.sin(t)*q**.5,z+.12-h*q*R.uniform(.2,1)); lisc(S,p,(math.cos(t),math.sin(t),.2),.1,.08,.8)
    else:
        nl=46 if typ=='fikus' else 16; S.rura('kora_d',[(0,0,z),(.02,.01,z+h*.4),(-.02,.02,z+h*.9)],[.018,.012,.006],5)
        for i in range(nl):
            t=i*2.4+R.uniform(0,.5); q=.3+.7*i/nl; r=h*(.32 if typ=='fikus' else .42)*(1.25-q)*R.uniform(.6,1.1); c=np.array([r*math.cos(t),r*math.sin(t),z+h*q]); S.rura('kora_d',[(0,0,z+h*q*.8),c],.005,3,False); lisc(S,c,(math.cos(t),math.sin(t),.35),.14 if typ=='fikus' else .3,.07 if typ=='fikus' else .25,.6)
def kwiat(S,x,y,z,typ,h,m='donica',r=.1,hd=.18,sd=1): o=S.push(Tr(x,y,z)); doniczka(S,r,hd,m); roslina(S,typ,h,hd-.02,sd); S.M=o
def na_parapecie(S,id_,typy=('trawa','bluszcz','sansew'),sd=0,m='biale_tw'):
    o=next(q for q in OTW if q['id']==id_); s=1 if czy_zewn(o['str'][0][1]) else 0; d=(o['str'][s][0]*.65+rama_glab(o)*.35)
    for i,t in enumerate(typy): x=o['a']+(i-(len(typy)-1)/2)*.36; p=pt(o,x,d,o['z'][0]+.005); kwiat(S,*p,t,.26,m,.065,.11,sd+i)
def swietlowka(S,k,x,y,a=0,L=1.25,moc=26):
    with naw(S,x,y,SALE[k]['z1'],a,k):
        S.box('biale_tw',(-L/2,-.15,-.075),(L/2,.15,-.001),pomin='gd'); S.box('chrom',(-L/2+.02,-.13,-.02),(L/2-.02,.13,-.015),pomin='gsnwe'); S.poly('lampa',[(-L/2+.04,.09,-.05),(L/2-.04,.09,-.05),(L/2-.04,.05,-.05),(-L/2+.04,.05,-.05)]); S.poly('lampa',[(-L/2+.04,-.05,-.05),(L/2-.04,-.05,-.05),(L/2-.04,-.09,-.05),(-L/2+.04,-.09,-.05)])
        for i in range(13): xx=-L/2+.04+i*(L-.08)/12; S.box('chrom',(xx-.004,-.13,-.074),(xx+.004,.13,-.045))
        for yy in(-.13,0,.13): S.box('chrom',(-L/2+.02,yy-.004,-.074),(L/2-.02,yy+.004,-.045))
        swiatlo(S,0,0,-.16,moc,(1,.95,.88),.25)
def zyrandol(S,k,x,y,n=6,r=.33,z=.75,m='mosiadz',moc=22):
    with naw(S,x,y,SALE[k]['z1'],0,k):
        S.tocz(m,[(0,-.06),(.06,-.04),(.07,0)],(0,0,0),12); S.rura(m,[(0,0,-.02),(0,0,-z+.35)],.007,5); S.tocz(m,[(0,-z-.05),(.03,-z-.02),(.075,-z+.05),(.03,-z+.12),(.02,-z+.2),(.045,-z+.26),(.015,-z+.32),(0,-z+.36)],(0,0,0),12)
        for i in range(n):
            t=2*PI*i/n; c,q=math.cos(t),math.sin(t); S.rura(m,[(.04*c,.04*q,-z+.1),(r*.4*c,r*.4*q,-z-.03),(r*.8*c,r*.8*q,-z-.01),(r*c,r*q,-z+.09)],.009,5); S.tocz(m,[(.012,-z+.08),(.045,-z+.1),(.045,-z+.105),(.013,-z+.11)],(r*c,r*q,0),8); S.tocz('biale_tw',[(.012,-z+.11),(.012,-z+.19)],(r*c,r*q,0),6); S.elips('lampa',(r*c,r*q,-z+.225),(.017,.017,.038),6,5)
        swiatlo(S,0,0,-z+.32,moc,(1,.85,.62),.16)
def kula(S,k,x,y,z=0,moc=18,r=.15,m='biale_tw'):
    with naw(S,x,y,SALE[k]['z1'],0,k): kula_g(S,z,moc,r,m)
def kula_g(S,z=0,moc=18,r=.15,m='biale_tw'):
    if 1:
        if z>.1: S.rura('mosiadz',[(0,0,0),(0,0,-z)],.008,5)
        S.tocz(m,[(r*.7,-z-.03),(r*.75,-z)],(0,0,0),12); S.elips('lampa',(0,0,-z-.03-r*.45),(r,r,r*.6),14,7); swiatlo(S,0,0,-z-r*1.2-.06,moc,(1,.92,.8),.12)
def kula_(S,k,x,y,z1,z,moc,r):
    with naw_(S,x,y,z1,0): kula_g(S,z,moc,r)
def grzejnik(S,w=1.0,h=.6,z=.12):
    m='biale_tw'; S.box(m,(-w/2,-.11,z),(w/2,-.05,z+h)); n=int(w/.05)
    for i in range(n): x=-w/2+(i+.5)*w/n; S.box(m,(x-.012,-.118,z+.03),(x+.012,-.11,z+h-.03),pomin='ndg')
    S.box(m,(-w/2,-.11,z+h),(w/2,-.05,z+h+.006)); S.rura(m,[(w/2-.05,-.08,z),(w/2-.05,-.08,0)],.01,5); S.box('chrom',(w/2,-.1,z+h-.08),(w/2+.06,-.06,z+h-.04)); S.kolbox((-w/2,-.13,0),(w/2,0,z+h))
def grzejniki(S,ks):
    """pod oknami; obecność grzejników potwierdzają kadry filmu tylko w części sal"""
    for o in OTW:
        if o['kind']!='window' or o['z'][0]-ZP[o['f']]<.6: continue
        s=1 if czy_zewn(o['str'][0][1]) else 0; k=o['str'][s][1]
        if k not in ks: continue
        S.kaw=KAW[k]; d=o['str'][s][0]; x,y=(o['a'],d) if o['ax']==0 else (d,o['a']); kk=('N' if s==1 else 'S') if o['ax']==0 else ('E' if s==1 else 'W')
        with naw_(S,x,y,ZP[o['f']],kk): grzejnik(S,min(1.2,max(.6,o['w'])),.45,.1)
def obraz(S,w,h,z,tex='papier',ram='drewno_ciemne',r=.03): S.box(ram,(-w/2-r,-.025,z-r),(w/2+r,0,z+h+r),pomin='n'); S.arkusz(tex,sbox(-w/2,z,w/2,z+h),(0,-.027,0),FX,FZ,detal=True)
def plakat(S,w,h,z,sd=1):
    """tablica ze zdjęciami (treść nieodtworzona)"""
    S.box('papier',(-w/2,-.008,z),(w/2,0,z+h),pomin='n'); R=np.random.default_rng(sd); n=max(2,int(w/.28)); m=max(2,int(h/.24))
    for i in range(n):
        for j in range(m): c=['niebieskawy','braz_pas','limonka','szare_tw','jasny_pas','czerwone_tw'][R.integers(0,6)]; a,b=w/n,h/m; S.poly(c,[(x,-.0095,q) for x,q in((-w/2+i*a+.03,z+j*b+.03),(-w/2+(i+1)*a-.03,z+j*b+.03),(-w/2+(i+1)*a-.03,z+(j+1)*b-.05),(-w/2+i*a+.03,z+(j+1)*b-.05))])
def tablica(S,w=2.6,h=1.1,z=.95,m='tablica'): S.box('blacha',(-w/2-.03,-.03,z-.03),(w/2+.03,0,z+h+.03),pomin='n'); S.arkusz(m,sbox(-w/2,z,w/2,z+h),(0,-.032,0),FX,FZ,detal=True); S.box('blacha',(-w/2,-.1,z-.04),(w/2,-.03,z-.02))
def monitor(S): S.box('czarne_tw',(-.27,-.02,.12),(.27,.02,.45)); S.arkusz('ekran',sbox(-.25,.14,.25,.43),(0,-.0215,0),FX,FZ,detal=True); S.box('czarne_tw',(-.03,0,.0),(.03,.04,.2)); S.box('czarne_tw',(-.11,-.08,0),(.11,.09,.012)); S.box('czarne_tw',(-.21,-.34,0),(.21,-.2,.018)); S.elips('czarne_tw',(.29,-.27,.012),(.03,.05,.015),6,4)
def stan_komp(S,sie='krzeslo'): 
    stol(S,1.1,.6); o=S.push(Tr(-.1,.05,.75)); monitor(S); S.M=o; S.box('czarne_tw',(.36,-.2,.05),(.52,.22,.45)); o=S.push(Tr(0,-.55)@Rz(PI)); krzeslo_ob(S) if sie=='ob' else krzeslo(S); S.M=o
def regal(S,w,h=2.0,d=.3,m='drewno_ciemne',pol=6,ks=True,dw=False):
    S.box(m,(-w/2,-d,0),(-w/2+.025,0,h)); S.box(m,(w/2-.025,-d,0),(w/2,0,h)); S.box(m,(-w/2,-.012,0),(w/2,0,h),pomin='')
    for i in range(pol+1): z=.05+i*(h-.07)/pol; S.box(m,(-w/2+.025,-d,z-.02),(w/2-.025,-.012,z+.002))
    if ks:
        for i in range(pol): z=.05+i*(h-.07)/pol; H=min((h-.07)/pol-.05,.27); a,b=-w/2+.03,w/2-.03; u=np.array([(a,0),(b,0),(b,1),(a,1)]); uv=[(x/1.6+i*.37,(i%6+q)/6) for x,q in((a,0),(b,0),(b,.95),(a,.95))]; S.poly('ksiazki',[(a,-d+.05,z+.003),(b,-d+.05,z+.003),(b,-d+.05,z+H),(a,-d+.05,z+H)],uv=uv); S.poly('papier',[(a,-d+.05,z+H),(b,-d+.05,z+H),(b,-.03,z+H),(a,-.03,z+H)])
    S.kolbox((-w/2,-d,0),(w/2,0,h))
def szafa(S,w=.8,h=1.9,d=.42,m='zoltobrazowe'): S.box(m,(-w/2,-d,.05),(w/2,0,h)); S.box('czarne_tw',(-w/2+.03,-d+.03,0),(w/2-.03,-.03,.05)); S.box('czarne_tw',(-.002,-d-.002,.07),(.002,-d,h-.02),pomin='n'); [S.box('chrom',(i*.04-.006,-d-.025,h*.5),(i*.04+.006,-d-.012,h*.5+.12)) for i in(-1,1)]; S.kolbox((-w/2,-d,0),(w/2,0,h))
def lawa(S,w=1.4,m='drewno_dab',n='zelazo'):
    for i in range(3): S.box(m,(-w/2,-.36+i*.115,.42),(w/2,-.26+i*.115,.45))
    for x in(-w/2+.15,w/2-.15): S.box(n,(x-.018,-.35,.0),(x+.018,-.315,.42)); S.box(n,(x-.018,-.07,.0),(x+.018,-.035,.42)); S.box(n,(x-.018,-.35,.385),(x+.018,-.035,.42)); S.box(n,(x-.018,-.35,.1),(x+.018,-.035,.13))
    S.kolbox((-w/2,-.38,0),(w/2,0,.45))
def kosze(S,kol=('niebieskie_tw','zolty','zielone_tw')):
    for i,c in enumerate(kol): o=S.push(Tr((i-1)*.27,-.2)); S.tocz('biale_tw',[(.14,0),(.17,.5)],(0,0,0),4,PI/4,2*PI+PI/4); S.tocz(c,[(.18,.5),(.18,.56),(.0,.58)],(0,0,0),4,PI/4,2*PI+PI/4); S.M=o
    S.kolbox((-.42,-.36,0),(.42,0,.55))
def znak(S,x,z,w=.3): S.box('zielone_znak',(x-w/2,-.012,z),(x+w/2,0,z+w*.42),pomin='n'); S.poly('biale_tw',[(x-w*.3,-.0135,z+w*.17),(x+.0,-.0135,z+w*.17),(x+.0,-.0135,z+w*.25),(x-w*.3,-.0135,z+w*.25)]); S.poly('biale_tw',[(x,-.0135,z+w*.09),(x+w*.25,-.0135,z+w*.21),(x,-.0135,z+w*.33)])
def rama_dekor(S,x0,z0,x1,z1,m='biale_tw',sc=.12): 
    """biała rama profilowana ze ściętymi narożami (Pokój holenderski)"""
    P=[(x0+sc,z0),(x1-sc,z0),(x1,z0+sc),(x1,z1-sc),(x1-sc,z1),(x0+sc,z1),(x0,z1-sc),(x0,z0+sc),(x0+sc,z0)]; S.rura(m,[(x,-.012,z) for x,z in P],.026,6); Q=affinity.scale(Polygon(P[:-1]),.88,.92); S.rura(m,[(x,-.008,z) for x,z in Q.exterior.coords],.012,5)
def piec(S,okr=True):
    m='kafle_piec'
    if okr: S.tocz(m,[(.36,0),(.36,.55),(.4,.57),(.4,.62),(.32,.66),(.32,1.15),(.35,1.17),(.35,1.2),(.31,1.22),(.31,1.75),(.36,1.8),(.36,1.86),(.28,1.9),(.2,2.0),(.05,2.05),(.08,2.15),(0,2.2)],(0,0,0),24)
    else:
        S.box(m,(-.4,-.4,0),(.4,.4,.6)); S.box(m,(-.44,-.44,.6),(.44,.44,.68)); S.tocz(m,[(.33,.68),(.33,1.75),(.38,1.8),(.38,1.87),(.3,1.92),(.27,2.05),(.14,2.17),(0,2.2)],(0,0,0),20)
        for i in range(6): S.tocz(m,[(.332,.85+i*.16),(.34,.855+i*.16),(.332,.86+i*.16)],(0,0,0),20)
    S.box('zelazo',(-.13,-.42 if not okr else -.38,.2),(.13,-.3,.42)); S.kolbox((-.4,-.4,0),(.4,.4,2.1))
def kominek(S,m='marmur_szary',w=1.7,h=1.25,wn='flizy_sciana'):
    S.box(m,(-w/2,-.32,0),(-w/2+.32,0,h-.2)); S.box(m,(w/2-.32,-.32,0),(w/2,0,h-.2)); S.box(m,(-w/2,-.32,h-.42),(w/2,0,h-.15)); S.box(m,(-w/2-.08,-.4,h-.15),(w/2+.08,0,h-.07)); S.box(m,(-w/2-.13,-.45,h-.07),(w/2+.13,0,h)); S.box('czarne_tw',(-w/2+.32,-.06,0),(w/2-.32,-.05,h-.42)); 
    for i in(-1,1): S.box(m,(i*(w/2-.16)-.1,-.35,.1),(i*(w/2-.16)+.1,-.32,h-.5))
    S.box(m,(-w/2+.1,-.35,h-.38),(w/2-.1,-.32,h-.2)); S.arkusz(wn,sbox(-w/2+.32,0,w/2-.32,.18),(0,-.07,h-.6),FX,FZ,detal=True); S.kolbox((-w/2-.1,-.42,0),(w/2+.1,0,h))
def automat(S):
    """automat z przekąskami (film 16 s)"""
    S.box('czarne_tw',(-.5,-.85,0),(.5,0,1.83)); S.box('szare_tw',(-.49,-.87,.12),(.49,-.85,1.8)); S.box('ekran_b',(-.45,-.872,.5),(.2,-.865,1.72)); R=np.random.default_rng(5); c=['czerwone_tw','zolty','zielone_tw','niebieskie_tw','biale_tw','morelowy','limonka']
    for i in range(6):
        z=.55+i*.19; S.box('chrom',(-.44,-.878,z-.015),(.19,-.872,z))
        for j in range(7): S.box(c[R.integers(0,7)],(-.43+j*.089,-.89,z),(-.43+j*.089+.07,-.874,z+R.uniform(.09,.15)),pomin='n')
    S.box('czarne_tw',(.24,-.875,.5),(.46,-.868,1.7)); S.box('ekran',(.27,-.878,1.35),(.43,-.874,1.5)); S.box('czerwone_tw',(-.45,-.876,.18),(.46,-.868,.42)); S.box('czerwone_tw',(.5,-.83,.05),(.504,-.02,1.8)); S.box('czarne_tw',(-.35,-.882,.44),(.1,-.874,.49)); S.kolbox((-.5,-.88,0),(.5,0,1.83)); swiatlo(S,0,-1.0,1.3,3,(.8,.9,1),.2)
def bordiura(S,k,d=.35,szer=.09,m=('czarne_tw','jasny_pas','czarne_tw')):
    P=Polygon(SALE[k]['p']); z=SALE[k]['z0']+.0025; q=P.buffer(0)
    pas=P.difference(P.buffer(-d,join_style=2)); S.arkusz('lastriko_j',pas,(0,0,z),(1,0,0),(0,1,0),detal=True)
    for i,c in enumerate(m): a=P.buffer(-d-i*.07,join_style=2); S.arkusz(c,a.difference(a.buffer(-.055,join_style=2)),(0,0,z+.0005*(i+1)),(1,0,0),(0,1,0),detal=True)
def fliz_pas(S,x,z0,z1,w=.27): h=z1-z0; S.poly('flizy_pas',[(x-w/2,-.006,z0),(x+w/2,-.006,z0),(x+w/2,-.006,z1),(x-w/2,-.006,z1)],uv=[(0,0),(1,0),(1,h/(w*4)),(0,h/(w*4))])
def fliz_poz(S,x0,x1,z,h=.135): L=x1-x0; S.poly('flizy_pas',[(x0,-.006,z),(x1,-.006,z),(x1,-.006,z+h),(x0,-.006,z+h)],uv=[(0,0),(0,L/(h*8)),(.5,L/(h*8)),(.5,0)])
# ================= pomieszczenia
def wnetrza(S):
    def K(k): S.kaw=KAW[k]; AKT[0]=k; return SALE[k]['z0']
    # --- listwy i gzymsy ogólne
    for k,s in SALE.items():
        if k in('PORTAL','SCHODY-G','WC-0A','WC-0B','HALL-0','OGROD-0','GAB-DYR','GAB-W0','SCHODY-E','SCHODY-W','PODD-14','PODD-18'): 
            if k not in('SCHODY-E','SCHODY-W','PODD-14','PODD-18'): continue
        K(k); listwa(S,k,'czarne_tw' if k in('SAL-E0','SCHODY-W','SCHODY-E','DELFT') else 'braz_pas' if WYK(k)['sc'][0][1]=='jasny_pas' else 'drewno_ciemne',.1,.014)
        if s['f']==1 and k in('HALL-1','18','15','17','16','24','22','21','22a','PN','INF','23','25','20','SCHODY-W1','SCHODY-E1','HIST'): gzyms(S,k,'stiuk',.1,.09)
    # --- hol główny
    k='HALL-0'; z=K(k); boazeria(S,k,[(.12,.95),(1.0,2.35),(2.42,2.95)],'boazeria_hol',.78); bordiura(S,k)
    for u in np.linspace(21.75,26.65,5): SB(S,'boazeria_hol',(u-.09,6.13,3.39-.2),(u+.09,11.07,3.40),pomin='g')
    for v in(6.2,11.0): SB(S,'boazeria_hol',(20.95,v-.08,3.17),(27.45,v+.08,3.4),pomin='g')
    for u in(22.95,25.4):
        for v in(7.6,9.7): swietlowka(S,k,u,v,PI/2,1.2,30)
    with nas(S,k,'S',26.6): automat(S)
    with nas(S,k,'S',25.75): obraz(S,.36,.26,1.72,'papier','zlote',.01); obraz(S,.28,.2,1.4,'czerwone_tw','biale_tw')
    with nas(S,k,'W',7.0) as _: lawa(S,1.3)
    with nas(S,k,'E',9.9): lawa(S,1.5)
    with stoi(S,k,21.5,6.65): kwiat(S,0,0,0,'fikus',1.7,'donica',.2,.34,4); S.kolbox((-.2,-.2,0),(.2,.2,1))
    # --- przechód ogrodowy
    k='OGROD-0'; z=K(k); boazeria(S,k,[(.1,1.13)],'boazeria_hol',.62); bordiura(S,k,.28); gzyms(S,k)
    for x,sd,t in((24.25,1,'fikus'),(25.35,2,'sansew')):
        with stoi(S,k,x,1.75): S.tocz('czarne_tw',[(.15,0),(.2,.55),(.21,.55),(.18,.53),(0,.52)],(0,0,0),4,PI/4,2*PI+PI/4); roslina(S,t,.75 if t=='fikus' else .55,.5,sd); S.kolbox((-.17,-.17,0),(.17,.17,.6))
    swietlowka(S,k,24.8,3.4,PI/2,1.2,24); 
    with nas(S,k,'S',24.8): znak(S,0,2.62)
    # --- Pokój holenderski „Błękitna Laguna”
    k='DELFT'; z=K(k); gzyms(S,k,'stiuk',.12,.12); b=rm(k)
    for M,L,fr in sciany_(k):
        o=S.push(M); fr2=fr
        kr=[0]+[c for c in np.unique(np.round([x for g in(fr.geoms if hasattr(fr,'geoms') else [fr]) for x,zz in g.exterior.coords],2)) if .3<c<L-.3]+[L]; fliz_poz(S,0,L,z+2.72); fliz_poz(S,0,L,z+.0+.1)
        wol=[(a,b_) for a,b_ in zip(kr,kr[1:]) if b_-a>.5 and fr.intersection(sbox(a+.05,z+.2,b_-.05,z+2.7)).area>(b_-a-.1)*2.49]
        for a,b_ in wol:
            n=max(1,int(round((b_-a)/1.35))); g=(b_-a)/n
            for i in range(n+1): x=min(max(a+i*g,a+.135),b_-.135); fliz_pas(S,x,z+.235,z+2.72)
            for i in range(n): x0,x1=a+i*g+.34,a+(i+1)*g-.34; (rama_dekor(S,x0,z+1.0,x1,z+2.5) if x1-x0>.3 else None); (rama_dekor(S,x0,z+.35,x1,z+.85,sc=.05) if x1-x0>.3 else None)
        S.M=o
    c=b
    with naw_(S,c[0]+.55,c[1]+.55,z,PI*.75): # kominek narożny z lustrem (il. 56-57)
        S.box('biale_tw',(-.75,-.0,0),(.75,.5,3.02),pomin='d'); S.box('biale_tw',(-.62,-.24,0),(-.4,0,1.0)); S.box('biale_tw',(.4,-.24,0),(.62,0,1.0)); S.box('biale_tw',(-.62,-.24,.8),(.62,0,1.0)); S.box('biale_tw',(-.72,-.32,1.0),(.72,0,1.07)); S.box('czarne_tw',(-.4,-.02,0),(.4,0,.8)); S.box('biale_tw',(-.42,-.06,1.25),(.42,0,2.35)); S.arkusz('lustro',sbox(-.34,1.33,.34,2.27),(0,-.062,0),FX,FZ,detal=True); fliz_poz(S,-.7,.7,2.5); S.kolbox((-.62,-.24,0),(.62,.15,2.5))
    for u,v in((29.3,7.6),(31.5,7.6),(29.3,9.6),(31.5,9.6)): sztukateria(S,k,u,v,.72,.6); zyrandol(S,k,u,v,6,.3,.72,'mosiadz_st',17)
    for u,v,a in((29.4,9.75,0),(31.5,9.75,0),(31.5,7.5,0),(29.9,7.75,0)):
        with stoi(S,k,u,v,a):
            stol(S,1.25,.8,.75,'biale_tw','biale_tw',.05,.035)
            for i,(x,y,r) in enumerate(((-.3,-.55,PI),(.3,-.55,PI),(-.3,.55,0),(.3,.55,0))): o=S.push(Tr(x,y)@Rz(r)); (krzeslo_tap if (i+int(u))%3 else krzeslo_bi)(S); S.M=o
    na_parapecie(S,'F0-057',('trawa','bluszcz','trawa')); 
    with stoi(S,k,32.45,6.75): kwiat(S,0,0,0,'monstera',1.2,'donica',.17,.3,7)
    # --- sekretariat / dawna kancelaria
    k='GAB-DYR'; z=K(k); boazeria(S,k,[(.12,.85),(.9,2.3),(2.36,2.8)],'boazeria',.75); gzyms(S,k,'stiuk',.2,.22); sztukateria(S,k,19.95,3.3,1.9,1.35,1); zyrandol(S,k,19.95,3.3,8,.42,.8,'mosiadz',40); zyrandol(S,k,20.0,.2,5,.25,.6,'mosiadz',14)
    with stoi(S,k,20.0,.05):
        S.arkusz('tkanina_j',sbox(-1.35,-.95,1.35,1.3),(0,0,.004),(1,0,0),(0,1,0),detal=True); S.tocz('drewno_ciemne',[(.25,0),(.2,.05),(.05,.1),(.05,.68),(.12,.71)],(0,0,0),12); S.tocz('drewno_pol',[(.0,.7),(.6,.71),(.62,.73),(.61,.75),(0,.752)],(0,0,0),36); S.tocz('tkan_kremowa',[(.3,.753),(0,.756)],(0,0,0),20); S.elips('szklo_z',(0,0,.88),(.15,.15,.13),14,8); S.tocz('szklo_z',[(.07,.99),(.09,1.05)],(0,0,0),12); roslina(S,'monstera',.6,.85,3); S.kolbox((-.6,-.6,0),(.6,.6,.75))
        for t in(PI/4,3*PI/4,5*PI/4,7*PI/4): o=S.push(Tr(.78*math.sin(t),-.78*math.cos(t))@Rz(t+PI)); krzeslo_dr(S); S.M=o
    with stoi(S,k,18.3,4.3,PI/2): stol(S,1.6,.75,.75,'drewno_dab','drewno_dab',.04,.04); o=S.push(Tr(-.3,0,.75)); monitor(S); S.M=o; o=S.push(Tr(0,-.65)@Rz(PI)); krzeslo_ob(S); S.M=o
    with nas(S,k,'E',4.9): S.arkusz('flizy_sciana',sbox(-.6,1.15,.6,2.25),(0,-.04,0),FX,FZ,detal=True)
    with nas(S,k,'N',21.9): regal(S,1.2,2.1,.35,'drewno_dab',6)
    # --- gabinet dyrektora
    k='GAB-W0'; z=K(k); boazeria(S,k,[(.12,.75),(.8,2.33)],'boazeria_hol',.62)
    for u in np.linspace(11.1,15.9,7): SB(S,'biale_tw',(u-.07,1.2,3.25),(u+.07,5.85,3.4),pomin='g')
    for v in(1.27,5.78): SB(S,'biale_tw',(10.4,v-.07,3.22),(16.55,v+.07,3.4),pomin='g')
    for u in(12.2,14.8): zyrandol(S,k,u,3.5,5,.24,.62,'mosiadz',24)
    with stoi(S,k,12.4,4.85): sofa(S)
    with stoi(S,k,12.4,3.8): stolik(S)
    with stoi(S,k,11.0,2.15,PI/2): sofa(S,.8)
    with stoi(S,k,15.0,2.6,PI/2): stol(S,1.7,.8,.76,'drewno_ciemne','drewno_ciemne',.04,.05); o=S.push(Tr(.5,.1,.76)); S.M=S.M; monitor(S); S.M=o; o=S.push(Tr(0,-.7)@Rz(PI)); krzeslo_ob(S); S.M=o; o=S.push(Tr(-.3,.75)); krzeslo_dr(S,'drewno_ciemne','tkanina'); S.M=o
    with nas(S,k,'N',13.7): obraz(S,.8,.55,1.45,'morelowy','zlote',.06)
    # --- toalety (układ po przebudowie nieznany)
    for k in('WC-0A','WC-0B'):
        z=K(k); b=rm(k); 
        for i in range(3):
            y=b[1]+.95*i
            if i<2: S.box('biale_tw',(b[0],y+.93,z+.12),(b[0]+1.35,y+.96,z+2.05)); S.kolbox((b[0],y+.92,z),(b[0]+1.35,y+.97,z+2))
            else: continue
            S.box('biale_tw',(b[0]+1.33,y+.65,z+.12),(b[0]+1.36,y+.95,z+2.05))
            with naw_(S,b[0],y+.45,z,'E'): S.tocz('ceramika',[(.1,0),(.11,.2),(.17,.36),(.19,.4),(.15,.41),(.1,.3),(0,.25)],(0,-.42,0),14); S.box('ceramika',(-.18,-.17,.4),(.18,0,.78)); S.kolbox((-.2,-.62,0),(.2,0,.7))
        with naw_(S,b[2],b[1]+1.2,z,'W'):
            for x in(-.4,.4): S.box('ceramika',(x-.24,-.42,.78),(x+.24,0,.86)); S.tocz('ceramika',[(.0,.787),(.17,.862)],(x,-.22,0),14); S.rura('chrom',[(x,-.05,.86),(x,-.05,1.0),(x,-.17,1.0),(x,-.17,.96)],.012,6); S.arkusz('lustro',sbox(x-.25,1.2,x+.25,1.9),(0,-.012,0),FX,FZ,detal=True)
            S.kolbox((-.65,-.42,0),(.65,0,.86))
        q=REF[k]; kula(S,k,(q[0]+q[2])/2,(q[1]+q[3])/2,0,20)
    # --- główna klatka: tynk marmurowy, fryz i turkusowe sklepienie (il. 73-76)
    k='SCHODY-G'; z=K(k); S.kaw='p1M1'; cx,cy,r=AP; n=20; P=[(cx+(r-.02)*math.cos(t),cy+(r-.02)*math.sin(t)) for t in np.linspace(0,PI,n+1)]
    G=[[(cx+(x-cx)*c,cy+(y-cy)*c,6.42+.52*math.sin(q)) for x,y in P] for q,c in((0,1),(.4,.93),(.9,.75),(1.57,.42))]; S.siec('turkus',G,odwr=True); S.siec('turkus',[[(cx+(x-cx)*.42,cy+(y-cy)*.42,6.94) for x,y in P],[(cx+(x-cx)*.42,12.05,6.94) for x,y in P]],odwr=False)
    for sg in(-1,1): S.siec('turkus',[[(cx+sg*(r-.02)*c,12.05,6.42+.52*math.sin(q)),(cx+sg*(r-.02)*c,cy,6.42+.52*math.sin(q))] for q,c in((0,1),(.4,.93),(.9,.75),(1.57,.42))],odwr=sg>0)
    for c,h,m,rr in((.985,6.42,'zlote',.035),(.45,6.93,'zlote',.03),(.37,6.93,'zlote',.02)): S.rura(m,[(cx+(r-.02)*c,12.07,h)]+[(cx+(x-cx)*c,cy+(y-cy)*c,h) for x,y in P]+[(cx-(r-.02)*c,12.07,h)],rr,6)
    for i in range(1,10): t=i*PI/10; S.rura('turkus_j',[(cx+(r-.05)*c*math.cos(t),cy+(r-.05)*c*math.sin(t),6.41+.52*math.sin(q)) for q,c in((0,1),(.4,.93),(.9,.75),(1.5,.47))],.025,5)
    S.kaw='p0M1'; na_=next(o for o in OTW if o['id']=='F1-045')
    for x,t,h in((-.6,'sansew',.5),(0,'bluszcz',.2),(.6,'sansew',.65)): kwiat(S,cx+x,15.1,na_['z'][0]+.01,t,h,'biale_tw' if x<.5 else 'ceramika_br',.09,.14,int(x*10)+9)
    with naw_(S,cx-r+.01,12.5,5.9,'E'): S.rura('zelazo',[(0,0,.2),(0,-.1,.25),(0,-.12,.1)],.012,5); S.elips('lampa',(0,-.12,.02),(.05,.05,.09),8,6); swiatlo(S,0,-.25,0,9,(1,.85,.62),.06)
    with naw_(S,cx+r-.01,12.5,2.4,'W'): S.rura('zelazo',[(0,0,.2),(0,-.1,.25),(0,-.12,.1)],.012,5); S.elips('lampa',(0,-.12,.02),(.05,.05,.09),8,6); swiatlo(S,0,-.25,0,6,(1,.85,.62),.06)
    # witrażowe obrzeże okna klatki
    o=na_; g=rama_glab(o)-.155
    for c in(-.62,0,.62):
        for zz,h in((2.8,.86),(3.7,.86),(4.62,.5),(5.2,.62)):
            w=.24; m='witraz' if zz<5 else 'turkus_w'
            for a,b_ in(((-w,0),(-w+.045,h)),((w-.045,0),(w,h))): S.box(m,(o['a']+c+a[0],g,zz+a[1]),(o['a']+c+b_[0],g+.012,zz+b_[1]))
    # --- sala ze sztandarem
    k='SAL-E0'; z=K(k); b=rm(k); bordiura(S,k); gzyms(S,k,'stiuk',.16,.16); sztukateria(S,k,36.9,9.0,1.7,1.1); SB(S,'stiuk',(33.4,7.0,3.17),(40.55,7.3,3.4),pomin='g'); 
    for u,v in((35.2,9.0),(38.7,9.0),(37,6.1)): kula(S,k,u,v,.0,30)
    with nas(S,k,'S',36.4):
        S.box('czerwony_br',(-.95,-.06,.85),(.95,0,2.6)); S.box('czerwony_br',(-1.02,-.12,2.55),(1.02,0,2.68)); S.box('czerwony_br',(-1.0,-.12,.8),(1.0,0,.9)); S.arkusz('sztandar_g',sbox(-.58,1.15,.58,2.32),(0,-.066,0),FX,FZ,detal=True,uv=lambda q:np.stack([(q[:,0]+.58)/1.16,(q[:,1]-1.15)/1.17],1)); S.rura('mosiadz',[(-.7,-.08,2.36),(.72,-.08,2.36)],.014,6)
        for i in(-1,1): S.box('biale_tw',(i*.76-.07,-.07,1.1),(i*.76,-.062,2.32)); S.box('czerwone_tw',(i*.76,-.07,1.1),(i*.76+.07,-.062,2.32))
    with nas(S,k,'S',34.6): S.box('granit',(-.5,-.02,1.3),(.5,0,1.85))
    for v in(9.2,10.0): 
        with nas(S,k,'W',v): obraz(S,.42,.8,1.2,'papier','zlote',.015)
    for x,y,a in((34.5,6.4,PI/2+.3),(38.2,6.3,-PI/2-.2),(36.3,8.1,0)):
        with stoi(S,k,x,y,a): fotel(S)
    with stoi(S,k,36.35,6.7): stolik(S,1.2,.6,.5)
    with stoi(S,k,33.8,5.65): kwiat(S,0,0,0,'trawa',.7,'donica',.15,.35,3)
    na_parapecie(S,'F0-055',('trawa','bluszcz'),4)
    # --- biblioteka
    k='BIBL'; z=K(k); b=rm(k); gzyms(S,k,'stiuk',.13,.13); 
    for u in(43.6,46.0,48.5): sztukateria(S,k,u,2.95,.85,.7) if u==46.0 else zyrandol(S,k,u,2.95,5,.17,.42,'mosiadz',26)
    for u in(42.1,43.12,45.45,46.5):   # między nimi drzwi do sali kominkowej (F0-018)
        with nas(S,k,'N',u): regal(S,1.0,2.05)
    for v in(1.7,2.75): 
        with naw(S,45.0,v,z,'W'): regal(S,1.0,2.0,.3)
        with naw(S,45.02,v,z,'E'): regal(S,1.0,2.0,.3)
    with nas(S,k,'E',4.0): regal(S,1.1,2.0,.32,'drewno_jasne',5)
    with nas(S,k,'E',1.8): regal(S,1.1,2.0,.32,'zielone_tw',5,False)
    with stoi(S,k,48.4,2.3,-PI/2): stol(S,1.7,.8,.75,'zoltobrazowe','zoltobrazowe',.03,.03); o=S.push(Tr(.55,.05,.75)); S.M=S.M@Rz(PI); monitor(S); S.M=o; S.box('zoltobrazowe',(-.8,-.35,.05),(-.35,.35,.72)); o=S.push(Tr(0,.75)); krzeslo_ob(S); S.M=o; o=S.push(Tr(0,-.75)@Rz(PI)); krzeslo(S,'zielone_tw','chrom'); S.M=o
    with stoi(S,k,43.2,2.2):
        stol(S,1.1,.8,.74,'zoltobrazowe','chrom')
        for x,y,a in((0,.6,0),(0,-.6,PI),(.8,0,-PI/2)): o=S.push(Tr(x,y)@Rz(a)); krzeslo(S,'zielone_tw','chrom'); S.M=o
    for i,u in enumerate((42.5,43.6,44.7)): kwiat(S,*mp(u,4.75),z+2.06,'bluszcz',.7,'ceramika_br',.09,.14,i)
    with nas(S,k,'W',2.0): obraz(S,.4,.3,1.6); obraz(S,.35,.45,1.05)
    # --- sala z kominkiem (il. 88-90)
    k='KOMINK'; z=K(k); gzyms(S,k,'stiuk',.14,.14); SB(S,'biel',(46.2,5.65,3.12),(46.5,16.1,3.4),pomin='gsn'); SB(S,'czerwony_br',(46.19,5.65,3.12),(46.2,16.1,3.35),pomin='e'); SB(S,'tynk_kolumna',(46.1,10.7,z),(46.6,11.2,3.4),pomin='dg'); SB(S,'marmur_szary',(46.04,10.64,z),(46.66,11.26,z+.55)); SB(S,'czerwony_br',(46.07,10.67,z+.55),(46.63,11.23,z+.62)); S.kolbox((*mp(46.1,10.7),z),(*mp(46.6,11.2),3.4))
    with nas(S,k,'S',46.35): kominek(S,'marmur_szary',1.7,1.3)
    with nas(S,k,'S',46.35):
        for x in(-1.02,-.62,.42,.82): S.box('czerwony_br',(x,-.02,(0 if abs(x)>.9 or x>.8 else 1.32)),(x+.2,0,2.55),pomin='n')
    for u in(44.4,48.6): sztukateria(S,k,u,8.0,1.1,1.5); sztukateria(S,k,u,13.4,1.1,1.5)
    for u in(44.4,48.6):
        for v in(8.0,11.0,13.6): zyrandol(S,k,u,v,5,.28,.6,'mosiadz',26)
    # --- schody boczne, korytarze, wieża
    k='KL-S0'; K(k); kula(S,'KL-S1',34.2,3.0,0,34); kula(S,'KL-S0',34.3,1.45,0,24); k='KOR-0W'; K(k); swietlowka(S,k,18.7,8.0,PI/2); swietlowka(S,k,18.7,10.2,PI/2)
    k='WIEZA-0'; K(k); b=rm(k); sklepienie(S,k,*b); kula(S,k,6.9,2.85,.05,16,.1)
    k='PORTAL'; K(k); kula(S,k,24.7,12.3,.0,6,.1); 
    # --- przyziemie prawego skrzydła
    for k,B in(('7',[rm('7')]),('SKLEP-W',[(.69,8.49,5.12,12.7),(.69,12.7,5.12,16.81)]),('SKLEP-W2',[rm('SKLEP-W2')])):
        K(k)
        for b in B: sklepienie(S,k,*b); AKT[0]=None; q=((b[0]+b[2])/2,(b[1]+b[3])/2,SALE[k]['z1']); kula_(S,k,*q,.02,26,.13)
    k='SKLEP-W'; K(k); S.wyciag('biel',Polygon([(4.46,8.49),(5.12,8.49),(5.12,13.22),(4.46,12.18)]).buffer(.02),(0,0,3.42),(1,0,0),(0,1,0),.02)
    for k,L in(('KOR-W0',[(7.8,14.5)]),('MAG-W0',[(8.1,16.25)]),('P-W1',[(7.2,19),(7.2,21)]),('P-W2',[(2.6,24.3)]),('P-W3',[(2.6,26.9)]),('8',[(3.3,31.5),(6.8,31.5)]),('WIATR-W',[(10.4,25.7)]),('13',[(48.4,18.2)]),('13A',[(48.4,20.6)]),('12',[(43.4,19.4)]),('P-E1',[(48.8,23.8)]),('P-E2',[(48.6,26.2)]),('14',[(43,30),(43,32.4)]),('SEKR',[(37,2.8),(39.2,2.8)]),('5',[(28.5,3.3),(31.2,3.3)]),
              ('LACZ-1A',[(8.45,5.85)]),('LACZ-1B',[(8.5,6.9)]),('KOR-1A',[(11.4,7.1)]),('KOR-1B',[(11.4,8.9)]),('KOR-1C',[(11.5,10.75)]),('KOMIN-1',[(41.6,8.5)]),('INF-Z',[(41.8,14.2)]),('PN-Z',[(43,33.2)]),('P-E4',[(48.8,24.8)]),('WIEZA-1',[(7.0,2.6)])):
        K(k)
        for u,v in L: (kula(S,k,u,v,0,24) if SALE[k]['f']==0 or len(L)==1 else swietlowka(S,k,u,v))
    k='14'; K(k); sklepienie(S,k,*rm(k),zebra=True); k='5'; K(k); gzyms(S,k); sztukateria(S,k,29.9,3.3,1.6,1.1); k='SEKR'; K(k); gzyms(S,k); sztukateria(S,k,38,2.8,1.4,1.0)
    # --- klatka prawego skrzydła
    k='SCHODY-W'; z=K(k); swietlowka(S,k,7.9,25.3,PI/2,1.2,30); 
    with naw_(S,6.13,26.4,z,'E'): lawa(S,1.3)
    with nas(S,k,'S',6.9): S.box('chrom',(-.45,-.32,0),(.45,0,.75)); S.kolbox((-.45,-.32,0),(.45,0,.75)); znak(S,.2,2.2); S.box('biale_tw',(.6,-.06,1.35),(.85,0,1.5))
    k='WIATR-W'; K(k)
    k='SCHODY-W1'; z=K(k); swietlowka(S,k,8.3,25.0,PI/2,1.2,30); swietlowka(S,k,6.6,24.2,0,1.2,22)
    with nas(S,k,'S',7.2): lawa(S,1.3,'drewno_jasne','niebieskie_tw'); znak(S,-.7,2.1)
    with nas(S,k,'S',9.4): kosze(S)
    with stoi(S,k,9.6,27.7): S.tocz('blacha',[(.17,0),(.24,.62),(.25,.62),(.2,.58),(0,.56)],(0,0,0),20); roslina(S,'fikus',1.0,.5,8); S.kolbox((-.2,-.2,0),(.2,.2,.7))
    k='ZAP-W1'; K(k); swietlowka(S,k,3.2,26.8,0,1.2,26); k='22-P'; K(k); swietlowka(S,k,8.8,19.0,PI/2,1.2,22); swietlowka(S,k,8.8,21.6,PI/2,1.2,22); k='21-P'; K(k); AKT[0]=None
    for v in(10.0,13.2,16.0): kula_(S,k,9.02,v,SALE[k]['z1'],0,22,.15)
    # --- lewe skrzydło
    k='SCHODY-E'; z=K(k); kula(S,k,43.2,25.6,0,34)
    with nas(S,k,'N',43.2): lawa(S,1.4); znak(S,0,2.3)
    k='SKLEP-E'; z=K(k); b=rm(k); sklepienie(S,k,b[0],b[1],b[2],(b[1]+b[3])/2); sklepienie(S,k,b[0],(b[1]+b[3])/2,b[2],b[3])
    for v in(29.6,32.6): kula(S,k,48,v,.02,30,.15)
    with stoi(S,k,48.9,32.5,-PI/2): stol(S,1.5,.75); o=S.push(Tr(0,.7)); krzeslo_ob(S); S.M=o; o=S.push(Tr(.3,.05,.75)@Rz(PI)); monitor(S); S.M=o
    with stoi(S,k,46.6,30.3,PI/2): fotel(S)
    with stoi(S,k,47.6,30.4): stolik(S,.7,.6,.45,'zoltobrazowe')
    with stoi(S,k,48.7,30.2,-PI/2): fotel(S)
    with nas(S,k,'S',49.7): regal(S,1.0,1.8,.35,'zoltobrazowe',5)
    k='SCHODY-E1'; z=K(k); swietlowka(S,k,43.6,25.6,0,1.2,32)
    with nas(S,k,'N',44.6): lawa(S,1.4); znak(S,0,2.1)
    k='P-E3'; K(k); swietlowka(S,k,42.7,19.5,PI/2); swietlowka(S,k,45,19.5,PI/2)
    # --- hol I piętra i dalsza część (parkiet w plecionkę)
    k='HALL-1'; z=K(k)
    for u in(15.4,18.8):
        for v in(7.8,9.8): swietlowka(S,k,u,v,0,1.2,24)
    SB(S,'biel',(16.95,6.2,6.35),(17.25,11.4,6.58),pomin='gsn')
    for u in(16.65,19.4): 
        with nas(S,k,'S',u): lawa(S,1.5)
    with nas(S,k,'W',10.6): plakat(S,1.0,.8,1.35,3)
    with nas(S,k,'N',17.1): plakat(S,1.4,.9,1.35,4); lawa(S,1.5)
    with nas(S,k,'S',18.2): kosze(S)
    k='18'; z=K(k)
    for u in(22.6,25.4,28.2,31.0):
        for v in(7.8,9.8): swietlowka(S,k,u,v,0,1.2,22)
    SB(S,'biel',(26.6,6.15,6.35),(26.9,11.4,6.58),pomin='gsn')
    for u in(27.4,): 
        with nas(S,k,'N',u): plakat(S,1.5,.9,1.35,6); lawa(S,1.5)
    na_parapecie(S,'F1-041',('trawa','sansew','trawa'),8)
    # --- dawny salon: belki, portrety, pseudokominek (il. 80-81, zdjęcia sali historycznej)
    k='HIST'; z=K(k); b=rm(k); 
    for v in(2.6,4.2): SB(S,'drewno_ciemne',(13.4,v-.09,6.38),(26.05,v+.09,6.58),pomin='gwe')
    for u in(16.4,19.8,23.2): SB(S,'drewno_ciemne',(u-.1,1.15,6.36),(u+.1,5.65,6.58),pomin='gsn')
    for u,v in((14.9,3.4),(18.1,3.4),(21.5,3.4),(24.6,3.4)): sztukateria(S,k,u,v,1.2,.55); zyrandol(S,k,u,v,5,.24,.42,'mosiadz',30)
    for i,u in enumerate((14.4,15.6,18.4,19.4,21.7,22.8)): 
        with nas(S,k,'N',u): obraz(S,.5,.7,1.45,'papier','czarne_tw',.02)
    with nas(S,k,'E',4.2): tablica(S,1.7,1.1,1.0,'tablica')
    with nas(S,k,'W',4.25):
        G=[[(x*w,-.38*math.cos(x*PI/2*.98)*q,zz) for x in np.linspace(-1,1,13)] for zz,w,q in((0,.6,.75),(.12,.62,.8),(.18,.5,.65),(.55,.62,.95),(.85,.75,1.1),(.9,.82,1.2),(.98,.82,1.2))]; S.siec('marmur_br',G); S.siec('marmur_br',[[(x*.82,-.456*math.cos(x*PI/2*.98),.98) for x in np.linspace(-1,1,13)],[(x*.82,0,.98) for x in np.linspace(-1,1,13)]]); S.kolbox((-.7,-.4,0),(.7,0,.95)); [kwiat(S,x,-.18,.98,'trawa',.4,'ceramika_br',.08,.13,i) for i,x in enumerate((-.4,0,.4))]
    klasa(S,k,16.5,2.2,23.0,4.3,4,2,PI/2+PI); 
    with stoi(S,k,24.7,2.6,-PI/2+PI): stol(S,1.3,.65); 
    # --- sale I piętra
    for k,L in(('15',[(28,3.3),(31.1,3.3)]),('17',[(36.9,2.9),(39.2,2.9)]),('16',[(11.5,3.5)]),('24',[(35,7),(35,9.8),(38.8,7),(38.8,9.8)]),('20',[(2.8,10.3),(6.8,10.3)]),('21',[(2.3,14.8),(5,14.8)]),('22',[(2.5,18.6),(5.8,18.6),(2.5,21.4),(5.8,21.4)]),('22a',[(3,30),(7.4,30),(3,32.8),(7.4,32.8)]),('INF',[(44.6,8),(48.6,8),(44.6,11),(48.6,11),(44.6,14),(48.6,14)]),('23',[(43.6,2.9),(48.3,2.9)]),('25',[(48.8,18),(48.8,20.4)]),('PN',[(43.5,30),(48,30),(48,32.6)])):
        K(k)
        for u,v in L: swietlowka(S,k,u,v,0 if k not in('25',) else PI/2,1.25,26)
    k='15'; K(k); gzyms(S,k); klasa(S,k,28.6,2.0,31.8,4.0,3,2,-PI/2); 
    with nas(S,k,'W',4.2): tablica(S,1.9)
    with stoi(S,k,27.4,3.3,PI/2): stol(S,1.3,.65)
    with nas(S,k,'N',31.9): szafa(S,.9)
    k='17'; K(k); klasa(S,k,37.3,1.9,39.6,3.8,2,2,-PI/2)
    with nas(S,k,'W',3.7): tablica(S,1.6)
    with stoi(S,k,36.3,2.9,PI/2): stol(S,1.5,.7,.85,'biale_tw','szare_tw')
    k='21'; K(k); klasa(S,k,2.6,13.7,5.6,15.8,3,2,-PI/2); 
    with nas(S,k,'W',13.6): tablica(S,1.1)
    k='22'; K(k); klasa(S,k,2.2,18.4,5.6,21.6,3,3,-PI/2) 
    with nas(S,k,'W',18.9): tablica(S,1.9)
    k='22a'; K(k); 
    for u in(1.4,2.75,6.0,7.2):   # między ścianą, trzonem kominowym i drzwiami
        with naw_(S,u,29.05,ZP[1],'N'): stan_komp(S,'ob')
    for i in range(4):
        with naw(S,1.7+i*2.2,31.6,ZP[1],0): stan_komp(S,'ob')
    with nas(S,k,'E',32.9): tablica(S,1.6,1.1,.95,'biale_tw')
    k='24'; K(k); gzyms(S,k); sztukateria(S,k,37,8.4,1.6,1.1); klasa(S,k,35.6,6.6,38.9,10.2,3,3,-PI/2)
    with nas(S,k,'W',9.6): tablica(S,2.2)
    with nas(S,k,'S',38.6): szafa(S); 
    k='25'; K(k); klasa(S,k,48.2,18.2,49.75,20.6,2,2,0)
    k='PN'; K(k)
    with stoi(S,k,44.4,29.0): piec(S,True)
    with stoi(S,k,46.1,28.75): piec(S,False)
    with stoi(S,k,48.3,31.2):
        stol(S,2.4,1.0)
        for x in(-.8,0,.8): 
            for sg in(-1,1): o=S.push(Tr(x,sg*.75)@Rz(0 if sg>0 else PI)); krzeslo(S); S.M=o
    # --- poddasze
    k='PODD-14'; z=K(k); 
    for v in(17,19.2,21.4): swietlowka(S,k,5.2,v,PI/2,1.25,34)
    for i in range(4):
        with naw(S,2.6,16.6+i*1.6,z,'W'): stan_komp(S)
        with naw(S,7.8,16.6+i*1.6,z,'E'): stan_komp(S)
    with nas(S,k,'S',5.2): tablica(S,2.0,1.1,.95,'biale_tw')
    k='PODD-15'; z=K(k); swietlowka(S,k,5.9,24.4,PI/2,1.2,24); swietlowka(S,k,6.6,27,PI/2,1.2,24)
    with naw(S,8.55,25.8,z,'W'):
        for i in range(3):
            x=(i-1)*.55; S.box('drewno_jasne',(x-.21,-.42,.44),(x+.21,-.02,.46)); S.box('drewno_jasne',(x-.2,-.04,.62),(x+.2,-.02,.86))
        S.box('szare_tw',(-.85,-.26,.38),(.85,-.2,.43)); [S.box('szare_tw',(x-.02,-.38,0),(x+.02,-.05,.4)) for x in(-.7,.7)]; S.kolbox((-.85,-.42,0),(.85,0,.8))
    with naw(S,8.2,27.5,z,'W'): # gablota ze szkieletem (film 71 s), sam szkielet uproszczony
        for x in(-.75,.75): S.box('drewno_jasne',(x-.04,-.45,0),(x+.04,0,1.3))
        S.box('drewno_jasne',(-.75,-.45,0),(.75,0,.12)); S.box('drewno_jasne',(-.75,-.45,1.24),(.75,0,1.3)); S.arkusz('szklo',sbox(-.71,.12,.71,1.24),(0,-.43,0),FX,FZ,detal=True); S.rura('papier',[(-.45,-.2,.85),(-.2,-.2,.9),(.1,-.2,.86),(.35,-.2,.92),(.5,-.2,.8)],.022,6)
        for i in range(9): x=-.25+i*.055; S.rura('papier',[(x,-.2,.88),(x,-.29,.75),(x,-.2,.6)],.007,4); S.rura('papier',[(x,-.2,.88),(x,-.11,.75),(x,-.2,.6)],.007,4)
        for x in(-.3,.3): [S.rura('papier',[(x,-.2+q,.8),(x+.03,-.2+q,.45),(x,-.2+q,.13)],.012,5) for q in(-.07,.07)]
        S.elips('papier',(.56,-.2,.76),(.1,.045,.05),8,6); S.kolbox((-.8,-.47,0),(.8,0,1.3))
    k='PODD-18'; z=K(k); swietlowka(S,k,5.2,30.6,0,1.25,32); swietlowka(S,k,5.2,32.8,0,1.25,32); klasa(S,k,3.6,31.0,6.8,33.0,2,2,PI)
    k='PODD-20'; K(k); kula(S,k,3.6,23.9,0,16,.12)
    for k,u,v in(('PODD-16',4.4,28.1),('PODD-17',4.4,25.9)): K(k); kula(S,k,u,v,0,16,.12)
    grzejniki(S,{'HALL-1','18','SAL-E0','BIBL','DELFT','SCHODY-W1','ZAP-W1','21-P','22a','21','22','SCHODY-E1','P-E3','15','17','24','HIST','PN','SKLEP-E','KOMINK','INF','25','20','23','16'})
