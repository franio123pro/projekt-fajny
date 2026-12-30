"""Buduje całość z danych: geometrię, atlasy map światła, kolizje i dane spaceru.
  python buduj.py geo   -> model/build/*.npz (5 procesów)
  python buduj.py glb   -> spacer/public/dane/ (po wypaleniu światła uwzględnia je automatycznie)"""
import sys,os,time,json,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); B=R+'/model/build'; P=R+'/spacer/public/dane'
MOD=('mury','dachy','wnetrza','okolica','willa')
def czesc(c):
    import materialy; from okolica import Siatka,mury,stolarka,schody,slupy,dachy,wnetrza,okolica,nawierzchnie,WYK
    S=Siatka(); from sciany import DZ,Tr; dod={}
    if c in('mury','wnetrza'): S.push(Tr(0,0,DZ))   # rzędne projektowe -> terenowe
    if c=='mury': mury(S,WYK); stolarka(S,WYK); schody(S); slupy(S,WYK)
    if c=='dachy': dachy(S)
    if c=='wnetrza': wnetrza(S)
    if c=='okolica': okolica(S); os.makedirs(P,exist_ok=True); nawierzchnie(P)
    if c=='willa': import willa; willa.willa_(S); dod=willa.dane_w()   # podmienia tablice sal, więc musi mieć własny proces
    pickle.dump(dict(L=S.L,V=S.V,kol=S.kol,drzwi=S.drzwi,swiatla=S.swiatla,**dod),open(f'{B}/{c}.pkl','wb')); return c
GR=dict(p0=('p0',2048,None),p1=('p1',2048,None),p2=('p2',1024,None),ext=('ext',2048,None),ext2=('ext',2048,None),dach=('ext',2048,None),bud=('bud',1024,None),w0=('willa',2048,None),w1=('willa',2048,None),w2=('willa',2048,None),wext=('wext',1024,None),pawilon=('wext',1024,None))
def grupa(k): return GR[k if k in GR else k[:2]]
def zlacz(P,U,N=None,kat=38):
    """łączy wierzchołki, wygładza normalne do zadanego kąta"""
    n=len(P)//3; T=P.reshape(n,3,3); F=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); A=np.linalg.norm(F,axis=1); ok=A>1e-10; T,F,A=T[ok],F[ok],A[ok]; U=U.reshape(n,3,2)[ok].reshape(-1,2); P=T.reshape(-1,3); n=len(T); F/=A[:,None]
    if N is None:
        K=np.round(P*2000).astype(np.int64); _,g=np.unique(K,axis=0,return_inverse=True); g=g.ravel(); f=np.repeat(np.arange(n),3); q=np.argsort(g,kind='stable'); s=np.r_[0,np.nonzero(np.diff(g[q]))[0]+1,len(q)]; C=math.cos(math.radians(kat)); N=np.repeat(F,3,0).copy(); W=np.repeat(F*A[:,None],3,0); l=np.diff(s)
        for m in np.unique(l):
            if m==1: continue
            i0=s[:-1][l==m]; ix=q[i0[:,None]+np.arange(m)]            # (k,m)
            if m<=64:
                for a in range(0,len(ix),20000): I=ix[a:a+20000]; fn=F[f[I]]; d=np.einsum('kic,kjc->kij',fn,fn)>C; N[I]=np.einsum('kij,kjc->kic',d.astype('f4'),W[I])
        N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    else: N=N.reshape(-1,3,3)[ok].reshape(-1,3)
    K=np.concatenate([np.round(P*2000),np.round(N*60),np.round(U*2000)],1).astype(np.int64); _,i,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); return P[i].astype('f4'),N[i].astype('f4'),U[i].astype('f4'),inv.ravel().astype('u4')
import math
def pakuj(ark,rozm):
    """półkowe pakowanie arkuszy; zwraca gęstość [px/m] i położenia"""
    D=[(q.max(0)-q.min(0)) for q in ark]; o=sorted(range(len(D)),key=lambda i:-min(D[i][1],D[i][0]))
    def prob(g):
        x=y=h=0; r={}
        for i in o:
            w,k=D[i]; rot=k>w; w,k=(k,w) if rot else (w,k); w,k=int(math.ceil(w*g))+5,int(math.ceil(k*g))+5
            if w>rozm: return None
            if x+w>rozm: x=0; y+=h; h=0
            if y+k>rozm: return None
            r[i]=(x,y,rot); x+=w; h=max(h,k)
        return r
    a,b=.5,120
    for _ in range(18): g=(a+b)/2; a,b=(g,b) if prob(g) else (a,g)
    return a,prob(a)
def geo():
    from multiprocessing import Pool
    os.makedirs(B,exist_ok=True); t=time.time()
    with Pool(5,maxtasksperchild=1) as p: print(p.map(czesc,MOD,chunksize=1),round(time.time()-t),'s')
    skladaj()
def dodatki():
    import materialy; from okolica import OTW,czy_zewn,rama_glab,drzewa,DZ; import cv2
    ok=[]
    for o in OTW:
        e=[czy_zewn(q[1]) for q in o['str']]
        if any(e) and (o['kind']=='window' or o['id'] in('F0-001','F0-006','F0-008')): s=0 if e[0] else 1; g=rama_glab(o)+(-.08 if s==0 else .08); ok.append(dict(ax=o['ax'],a=o['a'],d=g,z=[float(q)+DZ for q in o['z']],w=o['w'],do=1 if s==0 else -1))
    K={}
    for n,m in materialy.M.items():
        c=np.array(m[1],float)
        if m[0]:
            f=f'{R}/model/tekstury/{m[0]}_c.'; f+= 'png' if os.path.exists(f+'png') else 'jpg'; i=cv2.imread(f)[...,::-1].reshape(-1,3)/255.; c=c*np.where(i<=.04045,i/12.92,((i+.055)/1.055)**2.4).mean(0)
        K[n]=[float(min(q,.9)) for q in c]
    return dict(okna=ok,kolory=K,flagi={n:(m[4] if len(m)>4 else '') for n,m in materialy.M.items()},drzewa=drzewa())
def skladaj():
    t=time.time(); D=[pickle.load(open(f'{B}/{c}.pkl','rb')) for c in MOD]; L,V={},{}
    for d in D:
        for k,v in d['L'].items(): L.setdefault(k,[]).extend(v)
        for k,v in d['V'].items(): V.setdefault(k,[]).extend(v)
    out={}; meta=dict(L=[],V=[],atlas={})
    for g in sorted({grupa(k)[0] for k,_ in L}):
        ks=[k for k in L if grupa(k[0])[0]==g]; ark=[(k,i) for k in ks for i in range(len(L[k]))]; Q=[L[k][i][2] for k,i in ark]; rz=next(v[1] for v in GR.values() if v[0]==g); gest,poz=pakuj(Q,rz); gest_=gest; print('atlas',g,rz,'arkuszy',len(Q),'px/m',round(gest,1)); meta['atlas'][g]=rz; W={}
        for n,(k,i) in enumerate(ark):
            p,u,q=L[k][i]; q=(q-q.min(0))*gest; x,y,rot=poz[n]; q=q[:,::-1] if rot else q; lm=(q+[x+2.5,y+2.5])/rz; W.setdefault(k,[]).append((p,u,lm))
        for (k,m),v in W.items():
            p=np.concatenate([a[0] for a in v]); u=np.concatenate([a[1] for a in v]); l=np.concatenate([a[2] for a in v]); T=p.reshape(-1,3,3); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; n=np.repeat(n,3,0); K=np.concatenate([np.round(p*2000),np.round(n*50),np.round(u*2000),np.round(l*rz*8)],1).astype(np.int64); _,i,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); nm=f'L|{k}|{m}|{g}'; meta['L'].append(nm)
            out[nm+'/P'],out[nm+'/N'],out[nm+'/U'],out[nm+'/M'],out[nm+'/I']=p[i].astype('f4'),n[i].astype('f4'),u[i].astype('f4'),l[i].astype('f4'),inv.ravel().astype('u4')
    for (k,m),v in V.items():
        p=np.concatenate([a[0] for a in v]); u=np.concatenate([a[1] for a in v]); N=None
        if m in('liscie','igly'): T=p.reshape(-1,6,3); c=T.mean(1); N=None
        p,n,u,i=zlacz(p,u,N); 
        if k.startswith('D|'): k=k.replace('|','~')
        nm=f'V|{k}|{m}'; meta['V'].append(nm); out[nm+'/P'],out[nm+'/N'],out[nm+'/U'],out[nm+'/I']=p,n,u,i
    np.savez(B+'/geo.npz',**out); kol=np.concatenate([a for d in D for a in d['kol']]).astype('f4'); np.save(B+'/kol.npy',kol); meta['drzwi']=sum((d['drzwi'] for d in D),[]); meta['swiatla']=sum((d['swiatla'] for d in D),[]); meta.update(dodatki()); [meta.setdefault(k,[]).extend(d.get(q,[])) for d in D for k,q in(('okna','okna'),('sale_w','sale'),('otwory_w','otwory'))]; json.dump(meta,open(B+'/meta.json','w')); w=sum(len(v) for k,v in out.items() if k.endswith('/P')); tr=sum(len(v) for k,v in out.items() if k.endswith('/I'))//3
    print('wierzchołków',w,'trójkątów',tr,'siatek',len(meta['L'])+len(meta['V']),'kolizja',len(kol)//3,'lamp',len(meta['swiatla']),round(time.time()-t),'s')
if __name__=='__main__':
    c=sys.argv[1]
    if c=='geo': geo()
    elif c=='skladaj': skladaj()
    elif c=='czesc': czesc(sys.argv[2]); skladaj()
    elif c=='glb': import eksport; eksport.run()
