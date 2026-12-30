"""Liście, igły i sztandar (PNG z przezroczystością)."""
import numpy as np,math,cv2,os
from PIL import Image,ImageDraw
OUT=os.path.join(os.path.dirname(__file__),'..','tekstury')
def liscie():
    R=np.random.default_rng(4); n=2048; im=Image.new('RGBA',(n,n),(58,84,30,0)); D=ImageDraw.Draw(im)
    for k in range(4):
        ox,oy=(k%2)*1024,(k//2)*1024; c=np.array([ox+512,oy+512]); tw=[]
        for b in range(15):
            t=b*2.39996+R.uniform(-.2,.2); L=R.uniform(200,455); P=[c+np.array([math.cos(t+.25*s),math.sin(t+.25*s)])*L*s for s in np.linspace(0,1,12)]; D.line([tuple(p) for p in P],fill=(74,62,38,255),width=5)
            for i,p in enumerate(P[1:]):
                for sg in(-1,1): tw.append((p,t+sg*R.uniform(.5,1.2)))
            tw.append((P[-1],t))
        R.shuffle(tw)
        for p,a in tw:
            L=R.uniform(46,78); w=L*.62; g=R.uniform(.7,1.2); kol=np.clip(np.array([70,100,32])*g+R.normal(0,5,3)+[12*(g-1)*2,0,0],0,255).astype(int); d=np.array([math.cos(a),math.sin(a)]); q=np.array([-d[1],d[0]]); s=np.linspace(0,1,12); W=w/2*np.sin(math.pi*s**.8)**.85
            lo=[tuple(p+d*L*x+q*y) for x,y in zip(s,W)]+[tuple(p+d*L*x-q*y) for x,y in zip(s[::-1],W[::-1])]; D.polygon(lo,fill=(*kol,255)); D.polygon(lo[:12],fill=(*(kol*.86).astype(int),255)); D.line([tuple(p),tuple(p+d*L*.95)],fill=(*np.clip(kol*1.35,0,255).astype(int),255),width=3)
            for x in(.3,.5,.7): D.line([tuple(p+d*L*x),tuple(p+d*L*(x+.14)+q*w*.36)],fill=(*np.clip(kol*1.18,0,255).astype(int),255),width=2); D.line([tuple(p+d*L*x),tuple(p+d*L*(x+.14)-q*w*.36)],fill=(*np.clip(kol*1.15,0,255).astype(int),255),width=2)
    im.resize((1024,1024),Image.LANCZOS).save(OUT+'/liscie_c.png',optimize=True)
def igly():
    R=np.random.default_rng(5); n=1024; im=Image.new('RGBA',(n,n),(34,52,30,0)); D=ImageDraw.Draw(im)
    for k in range(4):
        c=np.array([(k%2)*512+256,(k//2)*512+30])
        def gal(p,a,L,d):
            q=p+np.array([math.cos(a),math.sin(a)])*L; D.line([tuple(p),tuple(q)],fill=(70,52,34,255),width=4)
            for s in np.linspace(.05,1,int(L/3.2)):
                for sg in(-1,1): b=a+sg*R.uniform(.6,1.0); e=p+(q-p)*s; l=R.uniform(16,26); g=R.uniform(.7,1.25); D.line([tuple(e),tuple(e+np.array([math.cos(b),math.sin(b)])*l)],fill=(int(40*g),int(64*g),int(38*g),255),width=2)
            if d: [gal(p+(q-p)*s,a+sg*.75,L*.55*(1.1-s),0) for s in(.15,.35,.55,.75) for sg in(-1,1)]
        gal(c,math.pi/2,440,1)
    im.save(OUT+'/igly_c.png',optimize=True)
def sztandar():
    n=512; im=Image.new('RGB',(n,n),(150,8,20)); D=ImageDraw.Draw(im); D.rectangle((6,6,n-7,n-7),outline=(196,160,80),width=5); w=(232,230,226)
    # orzeł uproszczony do sylwetki; napisu z filmu nie odtwarzamy litera po literze
    for s in(-1,1):
        for i in range(7): a=-.9+i*.27; x=256+s*24; y=235; D.line([(x,y),(x+s*math.cos(a)*118,y-math.sin(-a)*118*-1)],fill=w,width=31); 
        D.line([(256+s*14,320),(256+s*52,372)],fill=(200,170,90),width=9)
    D.ellipse((218,190,294,345),fill=w); D.ellipse((236,140,284,196),fill=w); D.polygon([(236,160),(214,172),(238,176)],fill=(200,170,90)); D.polygon([(236,142),(240,118),(250,132),(260,114),(270,132),(281,118),(284,142)],fill=(206,172,84)); [D.line([(256,330),(256+q*16,398)],fill=w,width=13) for q in(-2,-1,0,1,2)]
    a=np.array(im).astype('f4'); u=np.linspace(0,1,n); a*=(1+.10*np.sin(u*21)+.06*np.sin(u*47+1))[None,:,None]; Image.fromarray(np.clip(a+np.random.default_rng(1).normal(0,4,a.shape),0,255).astype('u1')).save(OUT+'/sztandar_c.jpg',quality=88)
def gres_wil():
    """posadzka sieni willi: beż z szachownicą miodowych ośmioboków (film 11-12 s)"""
    n=1020; c=n//6; R=np.random.default_rng(6); a=np.full((n,n,3),(196,180,150),'f4'); m=np.zeros((n,n),'u1')
    for i in range(6):
        for j in range(6):
            a[j*c:(j+1)*c,i*c:(i+1)*c]*=R.uniform(.97,1.03)
            if (i+j)%2==0: t=np.arange(8)*math.pi/4+math.pi/8; cv2.fillPoly(m,[np.round(np.stack([(i+.5)*c+c*.45*np.cos(t),(j+.5)*c+c*.45*np.sin(t)],1)*16).astype(np.int32)],255,cv2.LINE_AA,4)
    m=cv2.GaussianBlur(m,(0,0),3).astype('f4')[...,None]/255; a=a*(1-m*.75)+np.array([186,140,82],'f4')*m*.75
    for k in range(6): a[max(k*c-1,0):k*c+2]*=.8; a[:,max(k*c-1,0):k*c+2]*=.8
    a*=1+cv2.GaussianBlur(R.normal(0,1,(n,n)).astype('f4'),(0,0),9,borderType=cv2.BORDER_REFLECT)[...,None]*.5; a+=R.normal(0,2.5,(n,n,1)); Image.fromarray(np.clip(a,0,255).astype('u1')).save(OUT+'/gres_wil_c.jpg',quality=90)
    # mapa _n: normalna (x,y) i chropowatość w kanale niebieskim, jak w tekstury.py
    h=np.ones((n,n),'f4')
    for k in range(6): h[max(k*c-2,0):k*c+3]=0; h[:,max(k*c-2,0):k*c+3]=0
    f=h.copy(); h=cv2.GaussianBlur(np.tile(h,(3,3)),(0,0),1.5)[n:2*n,n:2*n]; gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5; s=1/np.sqrt(gx*gx+gy*gy+1); r=.9-.3*f+R.normal(0,.015,(n,n))
    Image.fromarray(np.clip(np.stack([(-gx*s*.5+.5)*255,(gy*s*.5+.5)*255,r*255],2),0,255).astype('u1')).save(OUT+'/gres_wil_n.jpg',quality=93)
if __name__=='__main__': liscie(); igly(); sztandar(); gres_wil()
