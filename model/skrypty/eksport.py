"""Zapis dla przeglądarki: GLB (pałac, drzewa), mapy światła, tekstury, kolizje i opis pomieszczeń."""
import json,os,struct,math,shutil,numpy as np,cv2
from buduj import R,B,P
class Glb:
    def __init__(s): s.b=bytearray(); s.acc=[]; s.bv=[]; s.mesh=[]; s.node=[]
    def a(s,A,ct,typ,norm=False,cel=34962):
        A=np.ascontiguousarray(A); 
        while len(s.b)%4: s.b.append(0)
        st=A.strides[0] if A.ndim>1 else 0; s.bv.append(dict(buffer=0,byteOffset=len(s.b),byteLength=A.nbytes,target=cel,**(dict(byteStride=st) if cel==34962 else {}))); s.b+=A.tobytes(); n={'VEC3':3,'VEC2':2,'VEC4':4,'SCALAR':1}[typ]; d=dict(bufferView=len(s.bv)-1,componentType=ct,count=len(A),type=typ)
        if norm: d['normalized']=True
        if typ=='VEC3' and ct==5126: d['min'],d['max']=A.min(0).tolist(),A.max(0).tolist()
        s.acc.append(d); return len(s.acc)-1
    def siatka(s,nazwa,Pz,N,U,I,lm=None,sw=None,extras=None):
        q=lambda V:np.stack([V[:,0],V[:,2],-V[:,1]],1); n8=np.zeros((len(N),4),'i1'); n8[:,:3]=np.round(q(N)*127); at=dict(POSITION=s.a(q(Pz).astype('f4'),5126,'VEC3'),NORMAL=s.a(n8,5120,'VEC3',True),TEXCOORD_0=s.a(U.astype('f4'),5126,'VEC2'))
        if lm is not None: at['TEXCOORD_1']=s.a(np.round(np.clip(lm,0,1)*65535).astype('u2'),5123,'VEC2',True)
        if sw is not None: at['COLOR_0']=s.a(sw,5121,'VEC4',True)
        s.mesh.append(dict(primitives=[dict(attributes=at,indices=s.a(I.astype('u4'),5125,'SCALAR',cel=34963))])); s.node.append(dict(mesh=len(s.mesh)-1,name=nazwa,extras=extras or {}))
    def zapisz(s,f):
        while len(s.b)%4: s.b.append(0)
        j=json.dumps(dict(asset=dict(version='2.0',generator='szkola-krzyzowice'),extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'],scene=0,scenes=[dict(nodes=list(range(len(s.node))))],nodes=s.node,meshes=s.mesh,accessors=s.acc,bufferViews=s.bv,buffers=[dict(byteLength=len(s.b))]),separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
        with open(f,'wb') as o: o.write(struct.pack('<III',0x46546C67,2,12+8+len(j)+8+len(s.b))); o.write(struct.pack('<II',len(j),0x4E4F534A)); o.write(j); o.write(struct.pack('<II',len(s.b),0x004E4942)); o.write(s.b)
def odszum(A,m):
    """tłumi pojedyncze jasne piksele, potem wygładza z zachowaniem krawędzi cienia; puste piksele nie mieszają się z pełnymi"""
    A=np.maximum(A,0).astype('f4'); med=cv2.medianBlur(A,5); A=np.where(A>med*2.5+.01,med,A)*(m[...,None]>0); G=np.sqrt(cv2.GaussianBlur(A,(0,0),2.2)/np.maximum(cv2.GaussianBlur(m.astype('f4'),(0,0),2.2),1e-3)[...,None]); out=np.zeros_like(A); W=np.zeros(m.shape,'f4'); r=4
    for dy in range(-r,r+1):
        for dx in range(-r,r+1):
            if dx*dx+dy*dy>r*r+1: continue
            s=lambda I:np.roll(I,(dy,dx),(0,1)); g=np.exp(-((s(G)-G)**2).sum(2)/(.02*(G.mean(2)+.05))-(dx*dx+dy*dy)/9.)*s(m); out+=s(A)*g[...,None]; W+=g
    return out/np.maximum(W,1e-6)[...,None]*(m[...,None]>0)
def koduj(A,mx): return np.round(np.sqrt(np.clip(A/mx,0,1))*255).astype('u1')
def wygladz(sw,I,N,it=2):
    """uśrednia szum po krawędziach siatki (zbliżone normalne)"""
    T=I.reshape(-1,3); E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); E=np.concatenate([E,E[:,::-1]]); w=np.clip((N[E[:,0]]*N[E[:,1]]).sum(1),0,1)**4*.5
    for _ in range(it):
        s=sw.copy(); W=np.ones(len(sw)); 
        for c in range(3): s[:,c]+=np.bincount(E[:,0],w*sw[E[:,1],c],len(sw))
        W+=np.bincount(E[:,0],w,len(sw)); sw=s/W[:,None]
    return sw
def naprawV(sV,G,naz):
    """wierzchołki stykające się z inną bryłą dostają przy wypalaniu czerń; bierzemy jasność sąsiadów o podobnej normalnej"""
    from scipy.spatial import cKDTree
    out={}; gr={}
    for n in naz: gr.setdefault(n.split('|')[1],[]).append(n)
    for k,ns in gr.items():
        if k=='teren': out.update({n:sV[n].astype('f8') for n in ns}); continue
        Pz=np.concatenate([G[n+'/P'] for n in ns]); N=np.concatenate([G[n+'/N'] for n in ns]); S=np.concatenate([sV[n] for n in ns]).astype('f8'); S=np.nan_to_num(S); j=S.mean(1)
        K=min(20,len(Pz)); d,i=cKDTree(np.c_[Pz,N*.35]).query(np.c_[Pz,N*.35],k=K,distance_upper_bound=.6,workers=3); i=np.minimum(i,len(Pz)-1); ok=np.isfinite(d)&((np.einsum('ij,ikj->ik',N,N[i])>.5) if k.startswith('D~') else True); J=np.where(ok,j[i],np.inf); c=ok.sum(1); q=np.take_along_axis(np.sort(J,1),np.clip((c*.65).astype(int),0,np.maximum(c-1,0))[:,None],1)[:,0]; q[c==0]=0; J=np.where(ok,J,0)
        w=np.where(ok,np.exp(-(d/.22)**2),0)*(J>=q[:,None]*.45)*(J<=np.maximum(q[:,None]*2.5,.02)); w=np.nan_to_num(w); W=w.sum(1); R_=np.where((W>0)[:,None],np.einsum('ij,ijc->ic',w,S[i])/np.maximum(W,1e-9)[:,None],S); a=0
        # wąskie rowki i fazy, w których wszystkie próbki trafiły w sąsiednią bryłę: dolna granica z okolicy bez względu na normalną
        l=R_.mean(1); d,i=cKDTree(Pz).query(Pz,k=min(40,len(Pz)),distance_upper_bound=.3,workers=3); ok=np.isfinite(d); i=np.minimum(i,len(Pz)-1); J=np.sort(np.where(ok,l[i],-1),1); g_=np.take_along_axis(J,np.full((len(J),1),int(J.shape[1]*.8)),1)[:,0]; dol=np.maximum(g_,0)*.5; z=l<dol; R_[z]=R_[z]*(dol[z]/np.maximum(l[z],1e-3))[:,None] if z.any() else R_[z]; z2=z&(l<2e-3); R_[z2]=dol[z2][:,None]
        for n in ns: b=a+len(G[n+'/P']); out[n]=R_[a:b]; a=b
    return out
def tekstury():
    o=R+'/spacer/public/tex'; os.makedirs(o,exist_ok=True); t=R+'/model/tekstury/'
    for f in os.listdir(t):
        n=o+'/'+f.rsplit('.',1)[0]+'.webp'
        if os.path.exists(n) and os.path.getmtime(n)>os.path.getmtime(t+f): continue
        i=cv2.imread(t+f,cv2.IMREAD_UNCHANGED); cv2.imwrite(n,i,[cv2.IMWRITE_WEBP_QUALITY,88 if '_c' in f else 84])
def obszary():
    """budynki, między którymi przełącza się plan, cień słońca i test dojścia: środek, ramka [u0,v0,u1,v1], miejsce startu [u,v,z,obrót]"""
    from okolica import UKL_W,UKL_P,z_ter; o={}
    for n,(M,k,(W,H),z),st in(('willa',UKL_W,(11.55,-7,0)),('pawilon',UKL_P,(1.4,6.5,math.pi))):
        d=(0,0) if n=='willa' else (-W/2,-H/2); q=np.array([(M@np.array([x+d[0],y+d[1],0,1.]))[:2] for x,y in((-5,-9),(W+5,-9),(W+5,H+6),(-5,H+6))]); c=(M@np.array([W/2+d[0],H/2+d[1],0,1.]))[:2]; s=(M@np.array([st[0],st[1],0,1.]))[:2]; o[n]=dict(c=[round(float(v),2) for v in c],r=[round(float(v),2) for v in(*q.min(0),*q.max(0))],start=[round(float(s[0]),2),round(float(s[1]),2),round(float(z_ter(*s))+.05,2),round(k+st[2],3)])
    return o
def run():
    os.makedirs(P,exist_ok=True); G=np.load(B+'/geo.npz'); M=json.load(open(B+'/meta.json')); g=Glb(); atl={}
    for a in M['atlas']:
        f=f'{B}/sw_{a}.npy'
        if os.path.exists(f):
            A=np.load(f)[::-1]; A=np.nan_to_num(A); m=(A.sum(2)>0).astype('u1'); m[:]=1 if os.path.exists(f'{B}/sws_{a}.npy') else m; o=f'{B}/sws_{a}.npy'; D=np.maximum(np.load(o)[::-1],0).astype('f4') if os.path.exists(o) and os.path.getmtime(o)>=os.path.getmtime(f) else odszum(A,m); mx=float(np.percentile(D[m>0],99.8)); d=D
            zle=(m==0).astype('u1'); C=koduj(d,mx); C=cv2.inpaint(C[...,::-1],zle,3,cv2.INPAINT_TELEA) if zle.mean()<.7 else C[...,::-1]; cv2.imwrite(f'{P}/lm_{a}.webp',C,[cv2.IMWRITE_WEBP_QUALITY,95]); atl[a]=mx
        else: atl[a]=0
    sV=np.load(B+'/sw_V.npz') if os.path.exists(B+'/sw_V.npz') else None; mxV=6.
    if sV is not None and all(n in sV.files and len(sV[n])==len(G[n+'/N']) for n in M['V']): sV=naprawV(sV,G,M['V'])
    else: sV=None; print('brak aktualnego światła wierzchołków')
    for n in M['L']: _,k,m,a=n.split('|'); g.siatka(n,G[n+'/P'],G[n+'/N'],G[n+'/U'],G[n+'/I'],lm=np.stack([G[n+'/M'][:,0],1-G[n+'/M'][:,1]],1))
    for n in M['V']:
        N=G[n+'/N']; I=G[n+'/I']; s=None; m=n.split('|')[2]
        if sV is not None and True: s=wygladz(sV[n],I,N,1)
        else: s=np.full((len(N),3),.35)
        g.siatka(n,G[n+'/P'],N,G[n+'/U'],I,sw=np.c_[koduj(s,mxV),np.full(len(N),255,'u1')])
    g.zapisz(P+'/palac.glb')
    # drzewa
    from okolica import DZ,wariant,SALE,OTW,POM,opis,czy_zewn,WYK; from buduj import zlacz
    h=Glb()
    for nm,ty,sd,bl in(('lisc_a','lisc',1,True),('lisc_b','lisc',2,True),('lisc_d','lisc',3,False),('swierk','swierk',4,True),('swierk_d','swierk',5,False)):
        S=wariant(ty,sd,bl)
        for (k,m),v in S.V.items(): p=np.concatenate([a[0] for a in v]); u=np.concatenate([a[1] for a in v]); p,N,u,i=zlacz(p,u,S.norm if m in('liscie','igly') else None); h.siatka(f'{nm}|{m}',p,N,u,i)
    h.zapisz(P+'/drzewa.glb'); np.load(B+'/kol.npy')[:,[0,2,1]].__mul__(np.array([1,1,-1],'f4')).astype('f4').tofile(P+'/kolizje.bin')
    import materialy; opis(); sale=[]
    alias={'SCHODY-G':'SCHODY-G'}
    dod={'KOR-0W':('Hall przy toaletach (tabela 2006: hall 16,66 m²)','opis-projektu-2006 s. 14, rzut 1983','prawdopodobne'),'21-P':('Korytarz prawego skrzydła, odcinek wzdłuż sal 22A i 20 (tabela 2006: korytarz 27,8 m²)','opis-projektu-2006 s. 14, rzut-pietra.pdf','prawdopodobne'),'WC-0A':('Toalety','układ po przebudowie nieznany (założenie)','nieustalone'),'WC-0B':('Toalety','układ po przebudowie nieznany (założenie)','nieustalone'),'22-P':('Korytarz prawego skrzydła','rzut-pietra.pdf 2006','potwierdzone')}
    for k,s in SALE.items():
        q=dod.get(k) or POM.get(k) or ('Pomieszczenie bez opisu','plany/','nieustalone'); sale.append(dict(id=k,f=s['f'],p=[[round(float(c),3) for c in x] for x in s['p']],z0=round(s['z0']+DZ,3),z1=round(s['z1']+DZ,3),nazwa=q[0],zrodlo=q[1],pewnosc=q[2],foto=k in FOTO))
    sale+=M['sale_w']; import csv
    with open(R+'/model/rejestr-wiernosci.csv','w',encoding='utf8',newline='') as o:
        w=csv.writer(o); w.writerow(['kod','kondygnacja','nazwa','uklad_pewnosc','zrodlo','wykonczenie_i_wyposazenie']); [w.writerow([s['id'],s['f'],s['nazwa'],s['pewnosc'],s['zrodlo'],'według zdjęć lub filmu' if s['foto'] else 'założenie']) for s in sale]
    json.dump(dict(sale=sale,drzwi=M['drzwi'],drzewa=[{a:(round(b,2) if isinstance(b,float) else b) for a,b in d.items()} for d in M['drzewa']],atlas=atl,mxV=mxV,mat={k:dict(t=m[0],k=m[1],r=m[2] if len(m)>2 else None,m=m[3] if len(m)>3 else 0,f=m[4] if len(m)>4 else '') for k,m in materialy.M.items()},otwory=[dict(id=o['id'],f=o['f'],ax=o['ax'],a=o['a'],d=(o['str'][0][0]+o['str'][1][0])/2,w=o['w'],typ=o['kind'],str=[o['str'][0][1],o['str'][1][1]]) for o in OTW]+M['otwory_w'],obszary=obszary()),open(P+'/dane.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); tekstury()
    print('palac.glb',os.path.getsize(P+'/palac.glb')>>20,'MB, drzewa',os.path.getsize(P+'/drzewa.glb')>>20,'MB, atlasy',atl)
FOTO={'HALL-0','OGROD-0','DELFT','GAB-DYR','GAB-W0','SAL-E0','BIBL','KOMINK','KL-S0','KL-S1','WIEZA-0','SKLEP-E','SCHODY-G','SCHODY-W','SCHODY-W1','ZAP-W1','SCHODY-E','SCHODY-E1','HALL-1','HIST','PN','PODD-14','PODD-15','PODD-20','WIATR-W'}
