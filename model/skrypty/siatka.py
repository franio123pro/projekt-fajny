"""Budowanie siatek: płaskie „arkusze” (do map światła) i detale (światło w wierzchołkach). Jednostka: metr, z w górę."""
import math, numpy as np
from shapely.geometry import Polygon, MultiPolygon, box as sbox
from shapely.ops import unary_union
import shapely
# rozmiar powtórzenia tekstury [m]; brak = 1
SKALA=dict(tynk_bialy=2.5,tynk_wewn=2.5,tynk_zolty=2.5,tynk_szary=2.5,piaskowiec=1.6,piaskowiec_ciosy=2.0,cokol=2.2,granit=1.2,lupek=2.2,cegla=2.0,kamien_wieza=3.2,
 drewno_ciemne=1.0,drewno_dab=1.0,drewno_jasne=1.2,deski=1.4,boaz_strop=1.3,parkiet=1.9,szachownica=.6,lastriko=1.0,plytki_marmur=1.9,marmur=1.4,marmur_szary=1.2,linoleum=2.5,plytki_wc=1.0,
 dachowka=1.8,eternit=2.4,kora=1.2,tkanina=.6,ksiazki=1.6,flizy_sciana=.91,gres_wil=1.2,ziemia=2.0)
BAZA={}   # nazwa materiału -> tekstura (warianty kolorystyczne), wypełnia materialy.py
def cr(a,b):
    a,b=np.asarray(a,float),np.asarray(b,float)
    return np.stack([a[...,1]*b[...,2]-a[...,2]*b[...,1],a[...,2]*b[...,0]-a[...,0]*b[...,2],a[...,0]*b[...,1]-a[...,1]*b[...,0]],-1)
class Siatka:
    def __init__(s):
        s.L={}      # (kawałek,mat) -> lista arkuszy (wierzch Nx3 trójkąty, uv Nx2, origin, osx, osy)
        s.V={}      # (kawałek,mat) -> [wierzch],[uv]
        s.kaw='ext'; s.M=np.eye(4); s.drzwi=[]; s.kol=[]; s.swiatla=[]; s.koliduje=False; s.meta={}
    # --- przekształcenia ---
    def push(s,M): o=s.M; s.M=o@M; return o
    def t(s,P): P=np.asarray(P,float).reshape(-1,3); return P@s.M[:3,:3].T+s.M[:3,3]
    def _add(s,D,mat,item): D.setdefault((s.kaw,mat),[]).append(item)
    @staticmethod
    def tex(mat): return SKALA.get(BAZA.get(mat,mat),1.)
    def uvp(s,P,n,mat,wzdl=None,obr=0):
        """uv z rzutu na płaszczyznę; wzdl = kierunek osi v (słoje)"""
        n=n/ (np.linalg.norm(n)+1e-12)
        if wzdl is None: v=np.array([0,0,1.]) if abs(n[2])<.8 else np.array([0,1.,0])
        else: v=np.asarray(wzdl,float)
        v=v-n*(v@n); l=np.linalg.norm(v)
        if l<1e-6: v=np.array([1.,0,0]); v=v-n*(v@n); l=np.linalg.norm(v)
        v/=l; u=cr(v,n); 
        if obr: c,q=math.cos(obr),math.sin(obr); u,v=u*c+v*q,v*c-u*q
        k=s.tex(mat); return np.stack([P@u,P@v],1)/k
    # --- arkusz: wielokąt 2D (shapely) w płaszczyźnie origin + a*X + b*Y ; normalna = X x Y
    def arkusz(s,mat,poly,O,X,Y,wzdl=None,obr=0,uv=None,detal=False):
        O,X,Y=[np.asarray(q,float) for q in(O,X,Y)]
        if poly.is_empty: return
        for g in (poly.geoms if hasattr(poly,'geoms') else [poly]):
            if g.geom_type!='Polygon' or g.area<1e-5: continue
            try: T=shapely.constrained_delaunay_triangles(g)
            except shapely.errors.GEOSException: T=shapely.constrained_delaunay_triangles(shapely.set_precision(g,1e-5))   # wierzchołki odległe o ułamek mikrometra
            tr=[np.asarray(t.exterior.coords)[:3] for t in T.geoms if t.geom_type=='Polygon']
            if not tr: continue
            q=np.concatenate(tr); q=q.reshape(-1,3,2); ar=(q[:,1,0]-q[:,0,0])*(q[:,2,1]-q[:,0,1])-(q[:,1,1]-q[:,0,1])*(q[:,2,0]-q[:,0,0]); q[ar<0]=q[ar<0][:,::-1]; q=q.reshape(-1,2)
            P=s.t(O+q[:,:1]*X+q[:,1:]*Y); n=cr(P[1]-P[0],P[2]-P[0]); U=uv(q) if uv else s.uvp(P,n,mat,None if wzdl is None else s.M[:3,:3]@np.asarray(wzdl,float),obr)
            if detal: s._add(s.V,mat,(P,U))
            else: s._add(s.L,mat,(P,U,q))
            if s.koliduje: s.kol.append(P)
    def poly(s,mat,pts,wzdl=None,uv=None,detal=True,obr=0):
        """dowolny płaski wielokąt wypukły 3D (wachlarz)"""
        P=np.asarray(pts,float)
        if not detal:
            X=P[1]-P[0]; X/=np.linalg.norm(X); n=np.zeros(3)
            for i in range(1,len(P)-1): n+=cr(P[i]-P[0],P[i+1]-P[0])
            n/=np.linalg.norm(n); Y=cr(n,X); q=np.stack([(P-P[0])@X,(P-P[0])@Y],1); return s.arkusz(mat,Polygon(q),P[0],X,Y,wzdl,obr)
        P=s.t(P); i=[]; 
        for k in range(1,len(P)-1): i+=[0,k,k+1]
        n=np.zeros(3)
        for k in range(1,len(P)-1): n+=cr(P[k]-P[0],P[k+1]-P[0])
        U=np.asarray(uv,float) if uv is not None else s.uvp(P,n,mat,None if wzdl is None else s.M[:3,:3]@np.asarray(wzdl,float),obr)
        s._add(s.V,mat,(P[i],U[i]))
        if s.koliduje: s.kol.append(P[i])
    def siec(s,mat,G,zamk_i=False,zamk_j=False,odwr=False,uv=None):
        """siatka punktów G[i][j] -> czworokąty (detal)"""
        G=np.asarray(G,float); a,b=G.shape[:2]; k=s.tex(mat)
        T=s.t(G.reshape(-1,3)).reshape(a,b,3)
        if zamk_i: T=np.concatenate([T,T[:1]],0)
        if zamk_j: T=np.concatenate([T,T[:,:1]],1)
        if uv is None:
            di=np.linalg.norm(np.diff(T,axis=0),axis=2).mean(1); dj=np.linalg.norm(np.diff(T,axis=1),axis=2).mean(0)
            U=np.stack(np.meshgrid(np.r_[0,np.cumsum(dj)]/k,np.r_[0,np.cumsum(di)]/k),-1)
        else: U=np.asarray(uv,float)
        A,B,C,D=[T[:-1,:-1],T[1:,:-1],T[1:,1:],T[:-1,1:]]; a,b_,c,d=[U[:-1,:-1],U[1:,:-1],U[1:,1:],U[:-1,1:]]
        o=(A,B,C,A,C,D) if not odwr else (A,C,B,A,D,C); w=(a,b_,c,a,c,d) if not odwr else (a,c,b_,a,d,c)
        P=np.stack(o,2).reshape(-1,3); U=np.stack(w,2).reshape(-1,2)
        tr=P.reshape(-1,3,3); ok=np.linalg.norm(cr(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]),axis=1)>1e-9
        P=tr[ok].reshape(-1,3); U=U.reshape(-1,3,2)[ok].reshape(-1,2)
        if len(P): s._add(s.V,mat,(P,U))
        if s.koliduje: s.kol.append(P)
    def box(s,mat,a,b,pomin='',wzdl='auto',detal=True):
        a,b=np.minimum(a,b).astype(float),np.maximum(a,b).astype(float); d=b-a
        if wzdl=='auto': wzdl=np.eye(3)[int(np.argmax(d))]
        x0,y0,z0=a; x1,y1,z1=b
        F={'d':[(x0,y0,z0),(x0,y1,z0),(x1,y1,z0),(x1,y0,z0)],'g':[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],'s':[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],
           'n':[(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)],'w':[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)],'e':[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)]}
        for k,f in F.items():
            if k not in pomin: s.poly(mat,f,wzdl=wzdl,detal=detal)
    def kolbox(s,a,b):
        """tylko bryła kolizji"""
        o,s.koliduje=s.koliduje,True; L,V=s.L,s.V; s.L,s.V={},{}; s.box('x',a,b); s.L,s.V=L,V; s.koliduje=o
    def tocz(s,mat,prof,c,n=16,a0=0,a1=2*math.pi,os='z'):
        """bryła obrotowa: prof=[(r,z)...] od dołu do góry"""
        full=abs(a1-a0-2*math.pi)<1e-6; A=np.linspace(a0,a1,n+1)[:n if full else n+1]
        G=[[(r*math.cos(t),r*math.sin(t),z) for t in A] for r,z in prof]; G=np.array(G)
        if os=='x': G=G[...,[2,0,1]]
        if os=='y': G=G[...,[1,2,0]]
        s.siec(mat,G+np.asarray(c,float),zamk_j=full,odwr=True)
    def rura(s,mat,P,r,n=6,koniec=True):
        P=np.asarray(P,float); r=np.broadcast_to(np.asarray(r,float),len(P)); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-12
        ref=np.array([0,0,1.]) if abs(T[0][2])<.9 else np.array([1.,0,0]); G=[]
        x=cr(ref,T[0]); x/=np.linalg.norm(x)
        for p,t,q in zip(P,T,r):
            x=x-t*(x@t); x/=np.linalg.norm(x)+1e-12; y=cr(t,x); G.append([p+q*(x*math.cos(a)+y*math.sin(a)) for a in np.arange(n)*2*math.pi/n])
        s.siec(mat,G,zamk_j=True,odwr=True)
        if koniec:
            s.poly(mat,G[0][::-1]); s.poly(mat,G[-1])
    def elips(s,mat,c,r,n=10,m=6):
        r=np.broadcast_to(np.asarray(r,float),3); G=[[(r[0]*math.sin(p)*math.cos(t),r[1]*math.sin(p)*math.sin(t),-r[2]*math.cos(p)) for t in np.arange(n)*2*math.pi/n] for p in np.linspace(0,math.pi,m+1)]
        s.siec(mat,np.array(G)+np.asarray(c,float),zamk_j=True,odwr=True)
    def profil(s,mat,prof,sciezka,nor,zamk=False,czapki=True):
        """przeciąga profil [(odsuniecie_od_sciany, z)] wzdłuż łamanej 2D; nor=+1: na lewo od kierunku ruchu. Uciosy w narożach."""
        Q=np.asarray(sciezka,float); n=len(Q); D=[]
        E=[(Q[(i+1)%n]-Q[i]) for i in range(n if zamk else n-1)]; E=[e/(np.linalg.norm(e)+1e-12) for e in E]; N=[np.array([-e[1],e[0]])*nor for e in E]
        for i in range(n):
            if zamk: a,b=N[i-1],N[i]
            else: a,b=N[max(i-1,0)],N[min(i,n-2)]
            m=a+b; D.append(m/max(1+a@b,.3))
        G=[[(Q[i][0]+D[i][0]*o,Q[i][1]+D[i][1]*o,z) for o,z in prof] for i in range(n)]
        s.siec(mat,G,zamk_i=zamk,odwr=nor>0)
        if czapki and not zamk and len(prof)>2:
            a,b=G[0],G[-1]
            if nor<0: a,b=a[::-1],b[::-1]
            s.poly(mat,a[::-1]); s.poly(mat,b)
    def wyciag(s,mat,poly,O,X,Y,gr,detal=True,mat_bok=None,tyl=False):
        """płyta o grubości gr (w stronę -XxY), lico w płaszczyźnie O,X,Y"""
        O,X,Y=[np.asarray(q,float) for q in(O,X,Y)]; Z=cr(X,Y)
        s.arkusz(mat,poly,O,X,Y,detal=detal)
        if tyl: s.arkusz(mat,shapely.affinity.scale(poly,-1,1,origin=(0,0)),O-Z*gr,-X,Y,detal=detal)
        for g in (poly.geoms if hasattr(poly,'geoms') else [poly]):
            if g.geom_type!='Polygon' or g.area<1e-5: continue
            for r,sg in [(g.exterior,1)]+[(h,-1) for h in g.interiors]:
                c=np.asarray(r.coords)[:-1]
                if (shapely.LinearRing(c).is_ccw)!=(sg>0): c=c[::-1]
                W=O+c[:,:1]*X+c[:,1:]*Y
                B=np.roll(W,-1,0); d=np.linalg.norm(B-W,axis=1); ok=d>1e-6; A,B,d=W[ok],B[ok],d[ok]; l=np.r_[0,np.cumsum(d)]; m=mat_bok or mat; k=s.tex(m); o=np.zeros(len(A)); w=o+gr/k
                P=np.stack([B,A,A-Z*gr,B,A-Z*gr,B-Z*gr],1).reshape(-1,3); a0,a1=l[:-1]/k,l[1:]/k
                U=np.stack([o,a1,o,a0,w,a0,o,a1,w,a0,w,a1],1).reshape(-1,2); P=s.t(P); s._add(s.V,m,(P,U))
                if s.koliduje: s.kol.append(P)
def Rz(a): c,s=math.cos(a),math.sin(a); M=np.eye(4); M[:2,:2]=[[c,-s],[s,c]]; return M
def Tr(x,y,z=0): M=np.eye(4); M[:3,3]=(x,y,z); return M
def luk(w,z0,z1,strz,n=8):
    """obrys otworu: szerokość w wokół 0, od z0 do z1, strzałka łuku strz (0 = prosty)"""
    h=w/2
    if strz<=0: return [(-h,z0),(h,z0),(h,z1),(-h,z1)]
    r=(h*h+strz*strz)/(2*strz); zc=z1-r; a=math.asin(min(1,h/r)) if strz<=h else math.pi-math.asin(h/r)
    return [(-h,z0),(h,z0)]+[(r*math.sin(t),zc+r*math.cos(t)) for t in np.linspace(a,-a,n+1)]
def elipsa(cx,cy,a,b,n=24): return Polygon([(cx+a*math.cos(t),cy+b*math.sin(t)) for t in np.arange(n)*2*math.pi/n])
