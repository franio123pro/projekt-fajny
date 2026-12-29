"""Naprawa wypalonych atlasów przed odszumianiem: usuwa czarne piksele na stykach brył i wypełnia przerwy między arkuszami. python napraw_atlas.py p0,p1,...
Z drugim argumentem „po”: po odszumianiu rozmywa miejsca, w których zostało ziarno, osobno w każdym arkuszu."""
import sys,os,json,numpy as np,cv2
from scipy import ndimage as nd
B=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','build')); M=json.load(open(B+'/meta.json')); G=np.load(B+'/geo.npz')
def roz(A,w,s): # średnia ważona maską
    return cv2.GaussianBlur(A*(w[...,None] if A.ndim==3 else w),(0,0),s)/np.maximum(cv2.GaussianBlur(w,(0,0),s),1e-6)[...,None if A.ndim==3 else slice(None)]
PO=len(sys.argv)>2
for a in sys.argv[1].split(','):
    A=np.maximum(np.nan_to_num(np.load(f'{B}/{"swo" if PO else "sw"}_{a}.npy')),0).astype('f4'); rz=len(A); C=np.zeros((rz,rz),'u1')
    for n in M['L']:
        if not n.endswith('|'+a): continue
        T=(G[n+'/M'][G[n+'/I']].reshape(-1,3,2)*rz-.5); 
        for t in np.round(T*16).astype(np.int32): cv2.fillConvexPoly(C,t,1,8,4)
    ile,L=cv2.connectedComponents(C,connectivity=4); wew=(C>0)&(A.sum(2)>0); l=np.sqrt(A.mean(2)); ok=wew.copy(); ob=nd.find_objects(L)
    F=A.copy()
    for i,o in enumerate(ob,1):
        if o is None: continue
        o=tuple(slice(max(s.start-1,0),s.stop+1) for s in o); q=(L[o]==i)&wew[o]; 
        if q.sum()<4: continue
        if PO:
            x=l[o]; w=q.astype('f4'); s=roz(x,w,2.); h=roz(np.abs(x-roz(x,w,1.)),w,2.)/(s+1e-3); W=np.clip((h-.012)/.015,0,1)*(x<2.2*np.median(x[q])); W=np.clip(roz(W.astype('f4'),w,1.5)*1.6,0,1)[...,None]; P=F[o]; P[q]=(A[o]*(1-W)+roz(A[o],w,3.)*W)[q]; F[o]=P; continue
        e=nd.distance_transform_edt(np.pad(L[o]==i,1))[1:-1,1:-1]; v=q&(e>1.1); x=roz(l[o],q.astype('f4'),.7)
        if v.sum()>8: r=roz(l[o],(q&(e>2.3)).astype('f4') if (q&(e>2.3)).sum()>8 else v.astype('f4'),3.); v&=~((e<3.5)&(x<.7*r))   # czarne piksele tylko przy krawędziach arkusza
        if v.sum()<max(3,.35*q.sum()): v=q
        z=(L[o]==i)&~v; w=v.astype('f4'); f=roz(A[o],w,2.); far=cv2.GaussianBlur(w,(0,0),2.)<.02
        if far.any(): f[far]=roz(A[o],w,8.)[far]
        P=F[o]; P[z]=f[z]; F[o]=P; ok[o]=np.where(L[o]==i,True,ok[o])
    k=nd.distance_transform_edt(~(L>0),return_distances=False,return_indices=True); w=(L>0).astype('f4'); R=roz(F,w,2.); X=np.where((L>0)[...,None],F,R[k[0],k[1]]); np.save(f'{B}/{"sws" if PO else "swn"}_{a}.npy',X); print(a,'arkuszy',ile-1,'poprawionych pikseli',f'{(abs(F-A).sum(2)>0)[L>0].mean():.1%}')
