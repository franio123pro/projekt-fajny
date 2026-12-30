import sys; sys.path.insert(0,__file__.rsplit('test_dane',1)[0] or '.')
from sciany import *
# pokrycie sal, liczba otworów, każde pomieszczenie ma wyjście
import itertools
for f in range(3):
    R={k:Polygon(s['p']) for k,s in SALE.items() if s['f']==f}
    for (a,p),(b,q) in itertools.combinations(R.items(),2):
        if p.intersection(q).area>.001: print('NACHODZĄ',f,a,b,round(p.intersection(q).area,3))
G={}
for o in OTW:
    a,b=o['str'][0][1],o['str'][1][1]
    if o['kind']!='window': G.setdefault(a,set()).add(b); G.setdefault(b,set()).add(a)
    gr=o['str'][1][0]-o['str'][0][0]
    if gr<.05 or gr>2.4: print('GRUBOŚĆ',o['id'],round(gr,2),a,b)
    if o['kind']=='window' and not(czy_zewn(a) or czy_zewn(b)): print('OKNO WEWN',o['id'],a,b)
for a,b in(('SCHODY-W','SCHODY-W1'),('ZAP-W1','PODD-20'),('SCHODY-E','SCHODY-E1'),('KL-S0','KL-S1')): G[a].add(b); G[b].add(a)
W={'ext'}; st=['ext']
while st:
    for n in G.get(st.pop(),()):
        if n not in W: W.add(n); st.append(n)
print('niedostępne:',[k for k in SALE if k not in W]); from collections import Counter
print(Counter((o['f'],o['kind']) for o in OTW))
# zgodność lica ścian ze skanami z 1983 r. sprawdza kalibracja_rzutu.py: pliki plany/*_corrected.json są wygięte przy wieżyczce i ryzalicie, więc nie nadają się na wzorzec
