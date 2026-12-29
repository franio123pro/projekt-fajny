"""Szybka próba jednego modułu: python probna.py mury|dachy -> npz do podglądu"""
import sys,time; sys.path.insert(0,'model/skrypty')
import materialy; from okolica import *
def zapisz(S,p):
    V={}
    for D_ in(S.L,S.V):
        for (k,m),v in D_.items(): V.setdefault(k+'|'+m,[]).append(np.concatenate([np.c_[i[0],i[1]] for i in v]))
    np.savez(p,**{k.replace('/','_'):np.concatenate(v).astype('f4') for k,v in V.items()})
if __name__=='__main__':
    t=time.time(); S=Siatka(); c=sys.argv[1]
    if c=='mury': mury(S,WYK); stolarka(S,WYK); schody(S)
    elif c=='dachy': dachy(S)
    elif c=='wnetrza': wnetrza(S)
    elif c=='okolica': okolica(S)
    zapisz(S,sys.argv[2]); print(c,round(time.time()-t,1),'s; L',sum(len(i[0]) for v in S.L.values() for i in v)//3,'V',sum(len(i[0]) for v in S.V.values() for i in v)//3); print('brak materiału',{m for D_ in(S.L,S.V) for _,m in D_ if m not in materialy.M},'NaN',{k for D_ in(S.L,S.V) for k,v in D_.items() for i in v if not np.isfinite(i[0]).all()})
