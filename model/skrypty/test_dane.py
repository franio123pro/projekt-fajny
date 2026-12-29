import sys; sys.path.insert(0,__file__.rsplit('test_dane',1)[0] or '.')
from sciany import *
from PIL import Image, ImageDraw
# pokrycie sal, liczba otworów, każde pomieszczenie ma wyjście, nałożenie na poprawione rzuty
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
for f,n in((0,'ground'),(1,'first')):
    J=json.load(open(f'{ROOT}/plany/palace_{n}_corrected.json',encoding='utf8')); k=30; im=Image.new('RGB',(53*k,38*k),'white'); d=ImageDraw.Draw(im); T=lambda P:[((x+.7)*k,(35.9-y)*k) for x,y in P]
    for w in J['wall_polygons']: d.polygon(T(w['exterior']),fill=(235,190,190))
    for s in SALE.values():
        if s['f']==f or s['kod']=='SCHODY-G': d.line(T(s['p']+s['p'][:1]),fill=(0,0,200),width=2); c=Polygon(s['p']).centroid; d.text(T([(c.x-.6,c.y)])[0],s['kod'],fill=(0,0,0))
    d.line(T(OBRYS+OBRYS[:1]),fill=(0,120,0),width=2)
    for o in OTW:
        if o['f']==f: d.line(T([pt(o,o['a']-o['w']/2,rama_glab(o),0)[:2],pt(o,o['a']+o['w']/2,rama_glab(o),0)[:2]]),fill=(0,140,255) if o['kind']=='window' else (230,120,0),width=5)
    # odchyłka lica: odległość krawędzi sal od ścian ze skanu
    U=unary_union([Polygon(w['exterior'],w['holes']).buffer(0) for w in J['wall_polygons']]+[Polygon(o['gap_polygon_uv']).buffer(0) for o in J['openings']]+[Polygon(w['exterior']).buffer(0) for w in J['partition_polygons']]).boundary; dd=[]
    for s in SALE.values():
        if s['f']==f:
            for a,b in krawedzie(s['p']): dd+=[U.distance(Point(*(a+(b-a)*t))) for t in(.25,.5,.75)]
    print(n,'odchyłka lica od skanu: mediana %.3f, 90%% %.3f, maks. %.2f'%(np.median(dd),np.percentile(dd,90),max(dd))); im.save(f'{ROOT}/model/kontrola/rzut_{n}.png')
