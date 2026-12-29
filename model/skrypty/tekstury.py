"""Proceduralne tekstury PBR (kolor, normalna, chropowatość) oraz wycinki flizów ze skanu karty NID.
Uruchomienie: python tekstury.py [nazwa ...]; bez argumentów liczy wszystkie, po jednym procesie na rdzeń."""
import sys, os, zlib
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
OUT=os.path.join(ROOT,'model','tekstury'); N=1024

def rng(name): return np.random.default_rng(zlib.crc32(name.encode()))
def noise(r,beta=2.,lo=1,hi=512,n=N,ax=1.,ay=1.):
    """okresowy szum o widmie potęgowym, 0..1"""
    fx=np.fft.fftfreq(n)*n*ax; fy=(np.fft.fftfreq(n)*n*ay)[:,None]
    f=np.sqrt(fx**2+fy**2); a=np.where((f>=lo)&(f<=hi),1/np.maximum(f,1)**(beta/2),0)
    z=np.fft.ifft2(np.fft.fft2(r.normal(size=(n,n)))*a).real
    z=(z-z.mean())/z.std(); return np.clip(z*.18+.5,0,1)
def mix(a,b,t):
    a,b=np.asarray(a,float),np.asarray(b,float); return a+(b-a)*np.asarray(t)[...,None]
def blur(x,s): return nd.gaussian_filter(x,s,mode='wrap')
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def save(name,col,h=None,rough=.8,strength=2.,q=90,n=N):
    os.makedirs(OUT,exist_ok=True)
    Image.fromarray(np.uint8(np.clip(col,0,255))).save(f'{OUT}/{name}_c.jpg',quality=q)
    if h is None: h=np.zeros(col.shape[:2])
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*n/256*strength*8; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*n/256*strength*8
    nn=np.stack([-gx,gy,np.ones_like(gx)],-1); nn/=np.linalg.norm(nn,axis=-1,keepdims=True)
    # chropowatość w kanale B jest zbędna dla normalnej (z odtwarza shader): R,G=normalna, B=chropowatość
    r=np.broadcast_to(np.asarray(rough,float),h.shape)
    Image.fromarray(np.uint8(np.clip(np.stack([nn[...,0]*.5+.5,nn[...,1]*.5+.5,r],-1)*255,0,255))).save(f'{OUT}/{name}_n.png' if False else f'{OUT}/{name}_n.jpg',quality=93)
def voronoi(pts,n=N,k=2,m=2):
    from scipy.spatial import cKDTree
    P=np.concatenate([pts+[i*n,j*n] for i in(-1,0,1) for j in(-1,0,1)]); ids=np.tile(np.arange(len(pts)),9)
    y,x=np.mgrid[0:n,0:n]; d,i=cKDTree(P).query(np.stack([x.ravel(),y.ravel()],1),k=k,p=m)
    return d.reshape(n,n,k),ids[i].reshape(n,n,k)
def bricks(w,h,off=.5,gap=.06,n=N,jit=None):
    """regularny mur: zwraca odległość od fugi (0..1 w cegle) i identyfikator"""
    y,x=np.mgrid[0:n,0:n]/n; ry=y*h; row=np.floor(ry).astype(int); rx=x*w+(row%2)*off; c=np.floor(rx).astype(int)%w
    fx=rx%1; fy=ry%1; a=w/h
    d=np.minimum(np.minimum(fx,1-fx)/a*1.0*(w/h) if False else np.minimum(fx,1-fx)*(h/w),np.minimum(fy,1-fy))
    return d,(row%h)*w+c,fx,fy
T={}
def tex(f): T[f.__name__]=f; return f

def _plaster(name,base,dirt,amp=.5,strength=1.2,rough=.92):
    r=rng(name); a=noise(r,2.2,1,40); b=noise(r,.6,40,500); c=noise(r,3,1,8)
    save(name,mix(base,dirt,np.clip((a*.6+c*.6-.35)*amp,0,1))*(0.97+.06*b)[...,None],b*.35+a*.2,rough,strength)
@tex
def tynk_bialy(): _plaster('tynk_bialy',(236,235,229),(196,193,183),.45,1.4)
@tex
def tynk_wewn(): _plaster('tynk_wewn',(240,238,232),(222,217,206),.35,.35,.88)
@tex
def tynk_zolty(): _plaster('tynk_zolty',(226,202,146),(188,158,104),.6,1.4)
@tex
def tynk_szary(): _plaster('tynk_szary',(132,128,122),(98,94,88),.7,1.6)
def _stone(name,base,dark,w=0,h=0,strength=1.8):
    r=rng(name); a=noise(r,2.4,1,60); b=noise(r,.8,60,500); s=noise(r,1.6,1,200,ay=5)
    col=mix(base,dark,np.clip(a*1.1-.25+(s-.5)*.5,0,1)); H=b*.3+a*.25
    if w:
        d,i,_,_=bricks(w,h); v=r.uniform(-1,1,w*h)[i]; col=col*(1+.07*v)[...,None]; g=sm(.0,.022,d); col=mix(np.array(dark)*.72,col,g); H=H*.4+g*.5
    save(name,col*(.95+.1*b)[...,None],H,.85,strength)
@tex
def piaskowiec(): _stone('piaskowiec',(205,196,176),(150,139,118))
@tex
def piaskowiec_ciosy(): _stone('piaskowiec_ciosy',(210,202,184),(160,150,130),2,4)
@tex
def cokol(): _stone('cokol',(186,164,116),(120,102,66),2,4)
@tex
def granit():
    r=rng('granit'); a=noise(r,.4,60,512); b=noise(r,1.5,1,60)
    save('granit',mix((168,164,156),(92,90,88),np.clip((a-.45)*2.2+.35+(b-.5),0,1)),a*.3+b*.2,.8,1.4)
@tex
def lupek():
    # łuska rombowa (zdjęcie 2019), 8x8 płytek na 2 m
    r=rng('lupek'); n=N;y,x=np.mgrid[0:n,0:n]/n*8; hh=np.zeros((n,n)); idm=np.zeros((n,n),int); best=np.full((n,n),-1.)
    for row in range(-2,20):
        oy=row*.5; ox=(row%2)*.5; fx=(x-ox)%1-.5; fy=y-oy
        ins=(fy>0)&(fy<1.0-np.abs(fx)*.9); k=row*9973+np.floor(x-ox).astype(int)%8
        m=ins&(row<17); lift=1-fy*.55
        u=m; hh[u]=lift[u]; idm[u]=(((row%16))*8+np.floor(x-ox).astype(int)%8)[u]
    # późniejsze rzędy leżą niżej na dachu, więc wierzchnie są te z mniejszym numerem: odwróć oś
    hh=hh[::-1]; idm=idm[::-1]
    v=r.uniform(-1,1,200)[idm%200]; a=noise(r,1.8,1,200)
    e=np.abs(nd.sobel(idm.astype(float),0,mode='wrap'))+np.abs(nd.sobel(idm.astype(float),1,mode='wrap')); e=blur((e>0).astype(float),1.3)
    col=mix((74,79,88),(48,51,58),np.clip(a+v*.35,0,1)); col=mix(col,(22,23,26),np.clip(e*1.1,0,.85))
    save('lupek',col,blur(hh,.8)*.55+a*.12,.55+.2*a,2.2)
@tex
def cegla():
    r=rng('cegla'); d,i,_,_=bricks(8,26); v=r.uniform(0,1,8*26)[i]; w=r.uniform(0,1,8*26)[(i*7+3)%208]; a=noise(r,1.2,2,400); g=sm(.02,.09,d+(a-.5)*.05)
    col=mix((176,84,54),(122,50,36),v); col=mix(col,(196,112,74),(w>.8)*.6); col=col*(.8+.4*a)[...,None]
    save('cegla',mix((170,158,140),col,g),g*.55+a*.25,.9,2.2)
@tex
def kamien_wieza():
    r=rng('kamien_wieza'); g=np.stack(np.meshgrid(np.arange(14),np.arange(30)),-1).reshape(-1,2).astype(float); g[:,0]+=(g[:,1]%2)*.5
    p=((g+r.uniform(-.3,.3,g.shape))/[14,30]*N)%N; d,i=voronoi(p); e=d[...,1]-d[...,0]; a=noise(r,1.3,2,400); b=noise(r,2.6,1,20)
    v=r.uniform(0,1,len(p))[i[...,0]]; col=mix((182,162,126),(146,126,96),v); col=mix(col,(150,92,64),(v>.86)*.7); m=sm(1,7,e+(a-.5)*6)
    plaster=sm(.42,.6,b); col=mix((178,164,136),col*(.8+.4*a)[...,None],m); col=mix(col,(182,165,134),plaster*.6)
    save('kamien_wieza',col*(.88+.24*a)[...,None],m*(1-plaster*.8)*.5+a*.3,.95,2.6)
def _cobble(name,cells,cols,moss=.5,strength=3.):
    r=rng(name); g=np.stack(np.meshgrid(np.arange(cells),np.arange(cells)),-1).reshape(-1,2).astype(float); g[:,0]+=(g[:,1]%2)*.5
    p=((g+r.uniform(-.17,.17,g.shape))/cells*N)%N; d,i=voronoi(p,m=np.inf); e=(d[...,1]-d[...,0])/(N/cells); a=noise(r,1.,4,500); b=noise(r,2.8,1,14)
    v=r.uniform(0,1,len(p))[i[...,0]]; w=r.uniform(0,1,len(p))[(i[...,0]*13+5)%len(p)]
    dome=sm(.02,.4,e+(a-.5)*.08); col=mix(cols[0],cols[1],v); col=mix(col,cols[2],(w>.85)*.7); col=col*(.72+.5*a)[...,None]
    joint=mix((74,68,56),(82,98,48),np.clip(sm(.4,.65,b)*moss*1.6,0,1)); col=mix(joint*(.7+.5*a)[...,None],col,sm(.05,.19,e+(a-.5)*.07))
    save(name,col,dome*.75+a*.18,.86-.12*dome,strength)
@tex
def bruk(): _cobble('bruk',18,((142,136,128),(102,98,94),(158,138,116)))
@tex
def bruk_jasny(): _cobble('bruk_jasny',10,((186,180,168),(160,154,144),(190,176,150)),.25)
def _wood(name,base,dark,rough=.42,planks=0,strength=.7):
    r=rng(name); n=N; y,x=np.mgrid[0:n,0:n]/n
    w=noise(r,2.6,1,24,ay=.25); g=noise(r,1.1,3,500,ay=.04) if False else nd.zoom(noise(r,1.1,3,500),1)
    # włókna wzdłuż y
    k=blur_y=nd.uniform_filter1d(r.normal(size=(n,n)),181,axis=0,mode='wrap'); k=(k-k.min())/(k.max()-k.min())
    ring=.5+.5*np.sin((x*9+w*7)*2*np.pi*1.0); ring=blur(ring,1)
    off=0; col=mix(base,dark,np.clip(.25*ring+.95*k-.1+(w-.5)*.5,0,1)); h=k*.3
    if planks:
        px=x*planks; j=np.floor(px).astype(int); f=px%1; ln=(y*1+ (j*.37)%1)%1; v=r.uniform(-1,1,planks*2)[(j*2+(ln>.5))%(planks*2)]
        gap=np.minimum(sm(0,.018,np.minimum(f,1-f)),sm(0,.0014,np.minimum(ln%.5,.5-ln%.5))); col=col*(1+.13*v)[...,None]; col=mix(np.array(dark)*.35,col,gap); h=h+gap*.4
    save(name,col,h,rough+.12*k,strength)
@tex
def drewno_ciemne(): _wood('drewno_ciemne',(112,56,34),(48,20,13),.34)
@tex
def drewno_dab(): _wood('drewno_dab',(158,96,48),(94,50,22),.36)
@tex
def drewno_jasne(): _wood('drewno_jasne',(214,166,106),(176,120,66),.45)
@tex
def deski(): _wood('deski',(156,92,50),(104,56,28),.35,10,.9)
@tex
def boaz_strop(): _wood('boaz_strop',(150,68,32),(92,36,18),.3,12,1.2)
@tex
def parkiet():
    # plecionka z filmu 30-32 s: naprzemienne pary klepek, czerwony i jasny dąb
    r=rng('parkiet'); n=N; c=8; y,x=np.mgrid[0:n,0:n]/n*c; cx=np.floor(x).astype(int); cy=np.floor(y).astype(int); fx=x%1; fy=y%1
    hor=((cx+cy)%2==0); s=np.where(hor,fy,fx)*3; st=np.floor(s).astype(int); fs=s%1
    light=(st==1); v=r.uniform(-1,1,997)[(cx*31+cy*57+st*7)%997]; k1=nd.uniform_filter1d(r.normal(size=(n,n)),61,axis=0,mode='wrap'); k2=nd.uniform_filter1d(r.normal(size=(n,n)),61,axis=1,mode='wrap'); k=np.where(hor,k2,k1); k=(k-k.min())/(k.max()-k.min())
    col=np.where(light[...,None],mix((214,170,124),(190,140,94),k),mix((176,92,56),(138,62,36),k))*(1+.07*v)[...,None]
    L=np.where(hor,fx,fy); g=np.minimum(sm(0,.05,np.minimum(fs,1-fs)),sm(0,.016,np.minimum(L,1-L))); save('parkiet',mix((70,36,22),col,g),g*.25+k*.1,.38+.1*k,1.)
def _terrazzo(name,a,b,chips,cells=2,rough=.28):
    r=rng(name); n=N; y,x=np.mgrid[0:n,0:n]/n*cells; q=((np.floor(x)+np.floor(y))%2).astype(int); p=r.uniform(0,n,(9000,2)); d,i=voronoi(p); s=r.uniform(0,1,9000)[i[...,0]]; t=noise(r,2,1,60)
    chip=(s>.93)*sm(6,2,d[...,0]); col=np.where((q==0)[...,None],np.array(a,float),np.array(b,float))*(.9+.2*t)[...,None]
    col=mix(col,np.where((q==0)[...,None],np.array(chips[0],float),np.array(chips[1],float)),chip*.8); fx,fy=x%1,y%1; g=sm(0,.008,np.minimum(np.minimum(fx,1-fx),np.minimum(fy,1-fy)))
    save(name,mix((60,58,54),col,g),g*.12,rough+.14*t,.8)
@tex
def szachownica(): _terrazzo('szachownica',(44,43,46),(214,202,182),((170,170,168),(150,130,110)))
@tex
def lastriko(): _terrazzo('lastriko',(188,176,152),(188,176,152),((120,104,84),(226,220,206)),1)
@tex
def plytki_marmur():
    r=rng('plytki_marmur'); d,i,_,_=bricks(4,8,.5); v=r.uniform(0,1,32)[i]; a=noise(r,2.4,1,120); ve=np.abs(noise(r,2.2,2,80)-.5); g=sm(.004,.02,d)
    col=mix((186,182,172),(118,116,110),np.clip(v*.8+(a-.5)*.8,0,1)); col=mix(col,(210,206,198),sm(.03,0,ve)*.5); save('plytki_marmur',mix((96,92,84),col,g),g*.2,.3+.15*a,.9)
@tex
def marmur():
    r=rng('marmur'); a=noise(r,2.6,1,60); ve=np.abs(noise(r,2.4,1,60)-.5); b=noise(r,1.5,1,300)
    col=mix((222,218,208),(186,182,172),a); save('marmur',mix(col,(150,146,138),sm(.035,0,ve)*.55),b*.1,.3+.15*b,.5)
@tex
def marmur_szary():
    r=rng('marmur_szary'); a=noise(r,2.4,1,80); b=noise(r,.5,60,500); save('marmur_szary',mix((150,142,126),(108,100,88),np.clip(a+(b-.5)*.6,0,1)),b*.15,.45+.1*a,.7)
@tex
def linoleum():
    r=rng('linoleum'); a=noise(r,2.2,1,80); b=noise(r,.3,80,512); save('linoleum',mix((190,162,118),(168,138,94),np.clip(a+(b-.5)*.7,0,1)),b*.08,.36+.15*a,.4)
@tex
def plytki_wc():
    r=rng('plytki_wc'); d,i,_,_=bricks(5,5,0.); v=r.uniform(-1,1,25)[i]; g=sm(.006,.03,d); save('plytki_wc',mix((170,168,162),np.ones((N,N,3))*[228,228,224]*(1+.025*v)[...,None],g),g*.35,.16+.4*(1-g),1.2)
@tex
def trawa():
    r=rng('trawa'); n=N; H=np.zeros((n,n)); C=np.zeros((n,n,3)); im=Image.new('RGB',(n*3,n*3),(58,64,30)); hm=Image.new('L',(n*3,n*3),20); D,E=ImageDraw.Draw(im),ImageDraw.Draw(hm)
    k=26000; px=r.uniform(0,n,(k,2)); an=r.uniform(0,2*np.pi,k); L=r.uniform(14,46,k); hue=r.uniform(0,1,k)
    for t in range(k):
        q=t/k; c=(int(58+50*q+30*hue[t]),int(76+56*q+8*hue[t]),int(36+26*q)); e=(L[t]*np.cos(an[t]),L[t]*np.sin(an[t])*.8)
        for i in range(3):
            for j in range(3):
                x,y=px[t]+[i*n,j*n]
                if n-60<x<2*n+60 and n-60<y<2*n+60: D.line((x,y,x+e[0],y+e[1]),fill=c,width=3 if q<.6 else 2); E.line((x,y,x+e[0],y+e[1]),fill=int(40+200*q),width=3 if q<.6 else 2)
    im=np.asarray(im.crop((n,n,2*n,2*n)),float); h=np.asarray(hm.crop((n,n,2*n,2*n)),float)/255; a=noise(r,2.4,1,16)
    save('trawa',im*(.75+.5*a)[...,None],blur(h,.7)*.5,.9,1.6)
@tex
def ziemia():
    r=rng('ziemia'); a=noise(r,1.6,1,400); b=noise(r,2.6,1,20); p=r.uniform(0,N,(5000,2)); d,i=voronoi(p); s=r.uniform(0,1,5000)[i[...,0]]; ch=(s>.6)*sm(7,3,d[...,0]*(.6+s)); col=mix((142,128,106),(98,86,68),np.clip(a+(b-.5),0,1)); col=mix(col,mix((178,170,154),(116,110,102),s),ch*.8)
    save('ziemia',col,ch*.35+a*.4,.95,1.8)
@tex
def sciolka():
    r=rng('sciolka'); n=N; im=Image.new('RGB',(n,n),(58,46,32)); hm=Image.new('L',(n,n),20); D,E=ImageDraw.Draw(im),ImageDraw.Draw(hm)
    for t in range(5200):
        x,y=r.uniform(0,n,2); a=r.uniform(0,6.28); L=r.uniform(8,24); w=L*.32; q=t/5200; pal=[(116,86,50),(86,62,38),(134,104,58),(74,84,38),(98,110,48)][r.integers(5)]; c=tuple(int(v*(.55+.5*q)) for v in pal)
        ca,sa=np.cos(a),np.sin(a); pts=[(L,0),(0,w),(-L,0),(0,-w)]
        for i in(-n,0,n):
            for j in(-n,0,n):
                P=[(x+i+u*ca-v*sa,y+j+u*sa+v*ca) for u,v in pts]; D.polygon(P,fill=c); E.polygon(P,fill=int(30+210*q))
    a=noise(r,2.2,1,20); save('sciolka',np.asarray(im,float)*(.75+.5*a)[...,None],blur(np.asarray(hm,float)/255,.8)*.5,.95,1.6)
@tex
def asfalt():
    r=rng('asfalt'); a=noise(r,.2,100,512); b=noise(r,2.4,1,30); save('asfalt',mix((112,110,106),(74,73,72),np.clip((a-.5)*1.6+b,0,1)),a*.4,.93,1.6)
@tex
def dachowka():
    r=rng('dachowka'); n=N;y,x=np.mgrid[0:n,0:n]/n; c=8;fx=(x*c)%1;fy=(y*6)%1;v=r.uniform(-1,1,48)[(np.floor(x*c)*6+np.floor(y*6)).astype(int)%48]; a=noise(r,1.5,1,200); h=np.sin(fx*np.pi)**.7*.6+fy*.4; save('dachowka',mix((168,84,54),(110,52,36),np.clip(a+.3*v+(fy<.06)*.6,0,1)),h,.85,2.)
@tex
def eternit():
    r=rng('eternit'); n=N;y,x=np.mgrid[0:n,0:n]/n; a=noise(r,2,1,200,ay=.3); h=.5+.5*np.sin(x*12*2*np.pi); save('eternit',mix((128,126,122),(78,78,78),np.clip(a+(1-h)*.3-.1,0,1)),h*.9,.9,2.)
@tex
def kora():
    r=rng('kora'); a=noise(r,1.6,2,200,ay=.22) ; b=noise(r,1.,20,500); h=np.abs(a-.5)*3; save('kora',mix((56,46,38),(122,108,90),np.clip(h+(b-.5)*.6,0,1)),np.clip(h,0,1)*.8,.95,2.6)
@tex
def tkanina():
    r=rng('tkanina'); a=noise(r,1.4,6,60); b=noise(r,1.4,6,60); col=mix((128,104,94),(66,50,50),sm(.4,.6,a)); col=mix(col,(182,160,142),sm(.58,.72,b)); save('tkanina',col,noise(r,.2,150,512)*.3,.95,.8)

# --- wycinki ze skanów i grafika alfa ---
def _wrap(im,m):  # miękkie zszycie krawędzi
    a=np.asarray(im,float); return a
@tex
def flizy_sciana():
    im=Image.open(f'{ROOT}/dokumentacja/nid/palac-161512-strony/strona-42.jpg').convert('RGB'); k=im.width/1100
    im=im.crop([int(v*k) for v in FL]).resize((N,N),Image.LANCZOS); a=np.asarray(im,float); a=a*[1.0,1.0,1.12]; save('flizy_sciana',a,None,.14)
@tex
def flizy_pas():
    im=Image.open(f'{ROOT}/dokumentacja/nid/palac-161512-strony/strona-40.jpg').convert('RGB'); k=im.width/1100
    im=im.crop([int(v*k) for v in PAS]).resize((512,2048),Image.LANCZOS); a=np.asarray(im,float)*[1.0,1.07,1.34]
    Image.fromarray(np.uint8(np.clip(a,0,255))).save(f'{OUT}/flizy_pas_c.jpg',quality=92)
FL=(376,128,842,587); PAS=(18,44,189,758)  # px przy szerokości strony 1100
def spiral(D,cx,cy,r0,turns,a0,sgn,w,s,fill=255):
    P=[]; 
    for t in np.linspace(0,1,70): a=a0+sgn*turns*2*np.pi*t; r=r0*(1-t)**.8+r0*.06; P.append(((cx+r*np.cos(a))*s,(cy+r*np.sin(a))*s))
    D.line(P,fill=fill,width=int(w*s),joint='curve'); x,y=P[-1]; q=w*s*.9; D.ellipse((x-q,y-q,x+q,y+q),fill=fill)
@tex
def krata():
    # ażurowe skrzydło drzwi (karta il. 27, 44; film 14 s); alfa w osobnym kanale
    W,H=512,1024; s=2; im=Image.new('L',(W*s,H*s),0); D=ImageDraw.Draw(im); w=11
    D.rectangle((6*s,6*s,(W-6)*s,(H-6)*s),outline=255,width=w*s); D.line((0,760*s,W*s,760*s),fill=255,width=w*s); D.line((W//2*s,0,W//2*s,H*s),fill=255,width=w*s)
    for sg in(-1,1):
        cx=lambda v:256+sg*v
        for (x,y,r,t,a) in [(120,120,92,1.6,1.57),(118,300,84,1.7,-1.57),(122,470,92,1.6,1.57),(120,650,88,1.7,-1.57),(60,210,46,1.3,0),(62,385,46,1.3,3.1),(64,560,46,1.3,0),(200,215,36,1.2,1),(200,390,36,1.2,2),(200,560,36,1.2,1),(125,890,86,1.6,1.57),(210,820,34,1.2,0),(210,960,34,1.2,3)]:
            spiral(D,cx(x),y,r,t,a if sg>0 else np.pi-a,sg,7,s)
        for y in range(780,1010,38): D.line((256*s,y*s,cx(250)*s,(y+38)*s),fill=255,width=4*s)
    for y in(210,470,890): D.ellipse(((256-26)*s,(y-34)*s,(256+26)*s,(y+34)*s),outline=255,width=8*s); D.ellipse(((256-10)*s,(y-14)*s,(256+10)*s,(y+14)*s),fill=255)
    a=im.resize((W,H),Image.LANCZOS); Image.merge('RGBA',[Image.new('L',(W,H),c) for c in(46,48,54)]+[a]).save(f'{OUT}/krata_c.png')
@tex
def podstopnica():
    W,H=512,96; im=Image.new('RGB',(W,H),(214,202,176)); D=ImageDraw.Draw(im); c=(40,34,30)
    for i in range(8):
        x=32+i*64
        for dx,dy in((0,-16),(0,16),(-15,0),(15,0)): D.ellipse((x+dx-7,48+dy-7,x+dx+7,48+dy+7),fill=c)
        D.ellipse((x+32-5,43,x+32+5,53),fill=c)
    D.rectangle((0,0,W,5),fill=(120,100,80)); im.save(f'{OUT}/podstopnica_c.jpg',quality=92)
@tex
def ksiazki():
    r=rng('ksiazki'); W,H=1024,1024; im=Image.new('RGB',(W,H),(34,20,14)); D=ImageDraw.Draw(im); pal=[(120,30,34),(28,50,92),(30,78,56),(188,170,130),(70,44,30),(196,190,180),(150,96,40),(54,54,60),(196,60,40),(90,120,140)]
    for s in range(5):
        x=0; y1=(s+1)*H//5-14
        while x<W-6:
            w=int(r.uniform(10,30)); h=int(r.uniform(118,172)); c=tuple(int(v*r.uniform(.7,1.1)) for v in pal[r.integers(10)])
            if r.random()>.05:
                D.rectangle((x,y1-h,x+w-2,y1),fill=c); D.line((x+1,y1-h,x+1,y1),fill=tuple(min(255,v+30) for v in c)); D.rectangle((x+3,y1-h+18,x+w-5,y1-h+34),fill=(210,196,150) if r.random()>.5 else (30,30,30))
            x+=w
        D.rectangle((0,y1,W,y1+14),fill=(78,46,28))
    im.save(f'{OUT}/ksiazki_c.jpg',quality=88)
def run(n): T[n](); return n
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    names=sys.argv[1:] or list(T)
    with ProcessPoolExecutor(4) as ex:
        for n in ex.map(run,names): print(n,flush=True)
