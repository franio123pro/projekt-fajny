function eagle(x,y,z,s,a){
 let p=(u,v,w,h,r=0)=>ball(x+u*s*cos(a),y+v*s,z-u*s*sin(a),w*s,h*s,.043,ivory,'plain',0,a,r)
 p(0,0,.24,.63);p(.056,.332,.216,.178);
 for(let q of [-1,1])for(let i=0;i<6;i++){p(q*(.142+.058*i),.063+.032*i,.08,.53,-q*.47);p(q*(.032+i*.03),-.327,.062,.27,q*.56)}
}
const fir=0x1d483c;
function fence(ax,az,bx,bz){
 let len=Math.hypot(ax-bx,az-bz),n=Math.ceil(len/2.63),a=Math.atan2(bx-ax,bz-az),w=len/n;
 for(let j=0;j<=n;j++){
 let x=ax+(bx-ax)*j/n,z=az+(bz-az)*j/n;
 box(x,.996,z,.081,2,.081,fir);
 if(j==n)break;
 x+=sin(a)*w*.5;z+=cos(a)*w*.5;
 box(x,.226,z,.34,.47,w,0xb4a597,'stone',0,a);box(x,.478,z,.397,.067,w,0xa39a8b,'stone',0,a)
 box(x,1.203,z,.017,1.324,w-.12,0xc3cfb8,'mesh',0,a);
 for(let y of [.55,1.869])box(x,y,z,.056,.055,w-.11,fir,'plain',0,a);
 for(let t of [-1,1])box(x+t*sin(a)*(w/2-.078),1.2,z+t*cos(a)*(w/2-.078),.035,1.33,.034,fir,'plain',0,a)
 for(let k=0;k<4;k++){let d=w*((k+.5)/4-.5);hit(x+d*sin(a),z+d*cos(a),.28+abs(sin(a))*w/4,.28+abs(cos(a))*w/4)}
 }
}
function schoolEntry(){
 const x=-50.7;
 for(let z of [38.54,44.22,45.68]){
 solid(x,1.14,z,.14,2.29,.14,fir);ball(x,2.33,z,.18,.22,.18,fir);
 }
 box(x,2.23,44.95,.072,.062,1.51,fir);
 for(let s of [-1,1]){
 let z=s<0?38.54:44.22;
 let p=(u,v)=>[x+u*.973,v,z-u*s*.217];
 for(let y of [.14,1.87])beam(p(0,y),p(2.77,y),.065,fir,'plain',boxGeo);
 for(let u of [.05,2.74])beam(p(u,.11),p(u,1.91),.067,fir,'plain',boxGeo);
 for(let j=-5;j<8;j++){
 let t=j*.36;
 for(let d of [1,-1]){
 let a=Math.max(0,-t),b=Math.min(1.71,2.77-t);
 if(b>a)beam(p(a+t,d==1?a+.15:1.86-a),p(b+t,d==1?b+.15:1.86-b),.018,fir)
 }}
 for(let j=0;j<7;j++)hit(x+j*.4,z-s*.09*j,.32,.052);
 }
 for(let [r,c,dx] of [[.698,0xd02823,0],[.545,white,-.016]])ball(x+dx,1.32,46.21,.059,r,r,c)
 for(let z of [36.39,37.58])rod(x-.233,1.59,z,.056,3.184,fir);
 for(let [j,t] of ['POWIATOWY ZESPÓŁ SZKÓŁ NR 1','TECHNIKUM','SZKOŁA BRANŻOWA','SZKOŁA POLICEALNA'].entries()){
 let y=2.6-j*.31;
 box(x-.24,y,36.98,.058,.306,1.37,0x851d23);
 textPanel(x-.28,y,36.98,1.316,.28,t,-PI/2,'#fff8df','#90262b')
 }
 box(x-.24,3.184,36.98,.075,.654,.509,0xa62426);
 eagle(x-.31,3.17,36.98,.405,-PI/2);
 rod(x-.89,.384,37.21,1.03,.754,fir);hit(x-.89,37.21,1,1);
 for(let j=0;j<135;j++){
 let t=j*2.39,y=rand(),r=.545-.403*y*y;
 ball(x-.89+r*sin(t),.66+y,37.21+r*cos(t),.25,.236,.253,pick([0x37591a,0x28461f,0x376228,0x941b22,0xc62626]))
 }
 zone('Brama szkoły','Ulica Główna',-59,-45,35,46.1)
}
function bus(){
 let x=-59.62,z=55.88,c=0x166092;
 floor(x-1.72,x+1.31,z-2.71,z+2.63,.011,white,'paving');
 for(let s of [-1,1]){
 for(let u of [-.88,.88]){
 rod(x+u,1.134,z+s*2.02,.087,2.27,c);rod(x+u,.106,z+s*2.02,.146,.204,ink)
 }
 for(let y of [.194,2.19])box(x,y,z+s*2.02,1.86,.079,.065,c)
 box(x,1.19,z+s*2.02,1.76,1.91,.039,0xb9dada,'glass');hit(x,z+s*2.02,1.73,.049);
 }
 box(x+.88,1.19,z,.037,1.91,4.03,0xb9dada,'glass');hit(x+.88,z,.055,4.02);
 for(let y of [.2,1.226,2.18])box(x+.88,y,z,.072,.075,4.09,c);
 for(let s of [-1,1])rod(x+.88,1.114,z+s*.694,.06,2.22,c);
 for(let v of [-2.04,-.7,.7,2.04])chain(t=>[x-1.26+2.33*t,2.267+.34*sin(t*PI),z+v],24,.068,c);
 for(let j=0;j<14;j++){
 let t=(j+.5)/14;
 box(x-1.26+2.33*t,2.275+.34*sin(t*PI),z,.188,.041,4.39,0x7bb6da,'glass',0,0,.431*cos(PI*t))
 }
 for(let u of [-1.26,1.06])box(x+u,2.267,z,.074,.078,4.42,c);
 for(let i=0;i<4;i++)box(x+.26+i*.113,.483,z,.102,.056,3.74,0xcf9054,'board');
 for(let s of [-1,1])box(x+.49,.239,z+s*1.59,.48,.489,.074,ink);
 hit(x+.49,z,.468,3.77);
 for(let j of [-1,1]){
 let a=x+j*.535;
 rod(a,.47,z+2.59,.069,.94,ink);rod(a,.519,z+2.59,.391,.597,j>0?0x0d5790:0x154382);
 rod(a,.936,z+2.59,.421,.061,0x273b4d)
 }
 let q=-61.26,r=60.33;
 rod(q,1.443,r,.075,2.886,0x186c87);
 box(q,2.577,r,.736,.784,.033,white);box(q,2.577,r-.022,.478,.539,.018,0x1a4097);box(q,2.577,r-.034,.411,.469,.015,white);
 box(q,2.577,r-.045,.34,.136,.011,ink);
 for(let j=0;j<5;j++)box(q-.131+j*.064,2.607,r-.054,.052,.061,.009,white);
 for(let u of [-.11,.104])ball(q+u,2.502,r-.052,.061,.064,.02,ink);
 notice(x+.817,1.622,z-.11,.637,.739,-PI/2);
 for(let j=0;j<11;j++){box(x+.778,1.765-j*.037,z-.11,.011,.026,.55,j%2?white:0xbfcbd0)}
 for(let i=0;i<26;i++)box(-55.72-i*.124,.472,57.99,.105,1.01,.066,0xc2b7a3,'board');
 box(-57.32,.56,57.99,3.26,.084,.085,fir);
 for(let j=0;j<2;j++){let v=64.7+j*1.64;rod(-58.72,.526,v,1.32,1.074,0x167564);ball(-58.72,1.02,v,1.32,1.294,1.32,0x187564);box(-59.354,1.197,v,.041,.17,.395,ink)}
 zone('Przystanek','Ulica Główna　/　Przy szkole',-63,-56,46.31,61.44);
}
function sportsShelter(){
 let x=108.67,z=15.99;
 floor(x-2.77,x+2.77,z-5.3,z+5.3,.018,0xc9ae88,'paving');
 roof(x,z,5.67,10.73,2.74,1.38,true,0x99492e)
 for(let s of [-1,1]){
 for(let i=-1;i<=1;i++){
 let a=x+2.5*s,b=z+i*4.89;
 solid(a,1.36,b,.225,2.72,.225,walnut,'wood');box(a,.245,b,.382,.51,.382,greyColor,'stone');
 for(let t of [-1,1])if(i!=t)beam([a,1.83,b],[a,2.69,b+t*.948],.148,walnut,'wood',boxGeo);
 beam([a,1.89,b],[a-s*.89,2.721,b],.16,walnut,'wood',boxGeo);
 box(x,2.7,b,5.53,.174,.198,walnut,'wood')
 }
 box(x+s*2.5,2.68,z,.27,.249,10.23,walnut,'wood')
 for(let j=0;j<5;j++)box(x,.12+j*.176,z+4.89*s,4.94,.143,.087,0xd89a62,'board');
 hit(x,z+4.89*s,4.94,.08);
 table(x,0,z+s*2.27,1.21,2.96,0xfad293);
 for(let t of [-1,1]){box(x+.936*t,.478,z+s*2.27,.421,.088,2.965,walnut,'board');for(let j of [-1,1])box(x+.936*t,.246,z+s*2.27+j*1.14,.33,.396,.13,walnut,'wood')}
 }
 zone('Wiata','Park　/　Przy boisku',105.8,111.61,10.55,21.36);
}
function street(){
 mat('mesh',drawTex(128,(g,W)=>{
 g.strokeStyle='#154d37';g.lineWidth=6;
 for(let i=-1;i<=1;i++)for(let q of [-1,1]){g.beginPath();g.moveTo(W*i,0);g.lineTo(W*(i+q),W);g.stroke()}
 }),.132,{alphaTest:.2,side:T.DoubleSide});
 mat('paving',drawTex(512,(g,w)=>{
 g.fillStyle='#817c75';g.fillRect(0,0,w,w);
 for(let i=0;i<16;i++)for(let j=-1;j<8;j++){g.fillStyle='hsl(32 9% '+(62+rand()*12)+'%)';g.fillRect(j*64+(i%2)*32+1,i*32+1,62,30)}
 }),2.09)
 const lane=(x,z,u,v,width,k='stone',c=0x706f72,y=-.036)=>{
 box((x+u)/2,y-.04,(z+v)/2,width,.08,Math.hypot(x-u,z-v)+.23,c,k,0,Math.atan2(u-x,v-z))
 }
 let road=[[-64.4,-245],[-64.4,-15],[-64.6,24.5],[-65,41.6],[-65.5,54.8],[-66.4,82.3],[-67.5,104.7],[-68.6,127],[-75,150],[-106,209],[-117,245]];
 for(let i=1;i<road.length;i++){
 let [x,z]=road[i-1],[u,v]=road[i];
 lane(x,z,u,v,6.83);lane(x+4.437,z,u+4.437,v,2.08,'paving',white,-.02);
 lane(x+3.46,z,u+3.46,v,.166,'stone',0xd1cdbf,-.004);
 lane(x-3.46,z,u-3.46,v,.14,'stone',0xb7b5af,-.009)
 }
 // Ogrodowa, Dębowa, Zacisze and field tracks.
 for(let [width,path] of [
  [5.4,[[-64.4,-186],[15,-185],[119,-190],[340,-177]]],
  [5.2,[[-64.4,-186],[-151,-193],[-222,-189],[-279,-155]]],
  [4.6,[[-158,125],[-68.6,127],[-60,134.5]]],
  [3.8,[[61,134.5],[136,134],[328,135]]],
  [3,[[114,-35.5],[114,-19],[249,-20],[384,-19]]],
  [3,[[245,-183],[249,-20]]]
 ])for(let i=1;i<path.length;i++)lane(...path[i-1],...path[i],width,width<4?'sand':'stone',width<4?0xc1aa83:0x747274,-.029);
 for(let j=-4;j<=4;j++)box(-67.5+j*.727,-.027,104.7,.388,.02,3.9,white);
 floor(-96,-71,69.8,88,-.038,0xa49b90,'paving');
 for(let j=0;j<9;j++)box(-73-j*2.51,-.029,72.58,.077,.016,5.24,white);
 lane(-66,82.3,-86,82.3,5.9,'stone',0x817872,-.031);
 for(let path of [[[-62,41.6],[-46,41.2],[-38.3,42.6],[-29.2,48.9]],[[-62,25.4],[-57.9,26.8],[-38.3,42.6]],[[-29.2,48.9],[-26,44.7],[-18,33.2]],[[-38,42.6],[-38,51],[-31,54],[-21,53]]]){
 for(let j=1;j<path.length;j++)lane(...path[j-1],...path[j],5.63,'cob',0xe8ddcc,-.013-j*.001)
 }
 for(let [u,v,w,d] of [[-53.8,-57,-58.8,12.7],[-58.8,12.7,-50.7,24.7],[-50.7,24.7,-50.7,29.3],[-50.7,36.1,-50.7,38.54],[-50.7,45.68,-50.7,58.4],[-50.7,58.4,-41.6,58.4],[-41.5,121.5,-54.4,121.5]])fence(u,v,w,d)
 for(let z of [0,19,49,76,108,136]){
 let x=z>80?-73.1:-70.92;
 rod(x,3.777,z,.127,7.6,greyColor);beam([x,7.46,z],[x+2.37,8.35,z],.085,greyColor);ball(x+2.37,8.33,z,.89,.23,.386,blue)
 }
 for(let j=0;j<5;j++)for(let s of [-1,1]){
 let x=-37.4+3.35*j,z=42.72+j*1.59+s*3.86;
 box(x,.54,z,3.94,1.135,1.29,0x81963a,'grass',0,-.441)
 }
 schoolEntry();bus();sportsShelter();frontage()
}
function frontage(){
 // Courtyard paving, borders, runoff and contrasting stone bands.
 for(let [x,z,r] of [[-4.1,18.79,8.48],[-4.1,18.79,4.6]]){
 for(let i=0;i<212;i++){
 let t=i*TAU/212;
 box(x+cos(t)*r,-.017,z+sin(t)*r,.176,.015,r*.029,0xdedacc,'stone',0,-t)
 }}
 for(let z of [7.54,30.42])box(-4,-.014,z,29.3,.019,.17,0xe9e3d7,'stone')
 for(let x of [-18.16,10.06])box(x,-.013,19,.16,.019,22.58,0xe9e3d7,'stone')
 for(let z of [10.26,27.54])for(let x of [-12.44,4.36]){
 box(x,-.009,z,.57,.021,.57,ink);
 for(let j=0;j<12;j++)box(x-.252+j*.046,.003,z,.019,.018,.504,greyColor)
 }
 for(let x of [-18.71,11.2])for(let z of [6.82,17.4,28.76])rod(x,3.86,z,.112,7.77,0x524438);
 for(let [x,z,s] of [[11.48,19.65,-1],[-19,eastHall.entry,1],[11.48,9.5,-1]]){
 let p=x+(z==19.65?1.98:.2)*s;
 for(let a of [-1,1]){
 box(p,1.41,z+a*.925,.31,2.91,.197,0xe0d5c4,'stone');
 for(let y of [.17,2.66,2.747])box(p,y,z+a*.921,.368,.094,.291,0xf5e6d3,'stone')
 }
 box(p,2.9,z,.328,.241,2.36,0xe4dccf,'stone');
 if(x>0)chain(t=>[p+s*.07,2.63+.49*sin(PI*t),z+.954*cos(PI*t)],32,.152,white,'stone')
 box(p+s*.81,-.011,z,1.09,.024,1.61,0x454240,'stone');
 if(z==19.65){rod(p, .399,z-1.841,.57,.841,ink);for(let i=0;i<18;i++)box(p+.282*cos(i*TAU/18),.386,z-1.841+.282*sin(i*TAU/18),.067,.863,.069,walnut,'wood',0,-i*TAU/18)}
 }
 box(-4.32,-.009,7.943,1.98,.026,1.145,0x393935,'stone')
 for(let z of [7.86,14.46,24.38]){
 let x=12.42;
 box(x,8.693,z,.197,.482,1.437,0x383a3f);
 for(let a of [-.565,-.29,0,.29,.565])box(x-.11,8.61,z+a,.053,.393,.032,0x978879);
 chain(t=>[x-.13,8.41+.691*sin(t*PI),z+.813*cos(t*PI)],24,.154,slate,'roof')
 }
 for(let i=0;i<7;i++){
 let z=60.6+i*4;
 box(-54.683,2.79,z,.145,5.398,2.69,0xf1d697,'wall');
 box(-54.751,.379,z,.137,.881,4.01,0x968d83,'stone');
 box(-54.742,4.981,z,.082,.133,4.039,cream,'wall')
 }
 // Horse bust by the entrance to the park.
 let x=10.05,z=31.61,c=0x433e31;
 solid(x,.773,z,.735,1.62,.742,0x918a7f,'stone');box(x,1.596,z,.947,.137,.948,0xa69b85,'stone');
 box(x-.381,1.252,z,.026,.409,.363,0x9b3733);eagle(x-.416,1.276,z,.282,-PI/2);
 ball(x,2.06,z,.521,1.023,.455,c,'plain',0,0,-.116);
 ball(x-.239,2.501,z,.729,.456,.34,c,'plain',0,0,.51);ball(x-.571,2.221,z,.383,.286,.282,c);
 for(let s of [-1,1]){
 ball(x-.01,2.844,z+.105*s,.139,.337,.11,c,'plain',0,0,.24);
 ball(x-.261,2.536,z+s*.157,.065,.057,.043,0x1e1c19)
 }
 for(let j=0;j<9;j++)ball(x+.23-.097*cos(.29*j),2.645-.103*j,z,.29,.263,.213,0x2d2b24)
}
// Courtyard entrances. Hinged leaves open as the visitor approaches.
const entries=[];
function doors(){
 for(let [u,b,v,w,kind,rotation=0] of [[gardenDoor.x,0,gardenDoor.z,gardenDoor.width,1,PI/2],[-19,0,eastHall.entry,1.6,0],[9.92,0,19.65,1.57,1],[11.33,0,9.5,1.54,1],[-6.3,0,3.64,1.7,2],[-11.25,0,3.44,1.46,2],[-11.25,0,-2.9,1.46,2],[-2.03,0,-2.15,1.46,0]]){
 let group=new T.Group();group.position.set(u,b,v);group.rotation.y=rotation;sc.add(group);
 let wings=[];
 for(let s of [-1,1]){
 let root=new T.Group();root.position.set(0,0,s*w/2);group.add(root);wings.push(root);
 let m=new T.InstancedMesh(boxGeo,new T.MeshLambertMaterial(),152),i=0;
 let add=(x,y,z,d,h,l,c,t=0)=>{
 tmp.position.set(x,y,-s*z);tmp.rotation.set(t,0,0);tmp.scale.set(d,h,l);tmp.updateMatrix();
 m.setMatrixAt(i,tmp.matrix);m.setColorAt(i++,new T.Color(c))
 };
 let col=[0x694027,0x523325,0xf4eee2][kind],frame=[0x4c2b1d,0x261d1e,0xddd3c1][kind];
 let width=w/2;
 add(0,.39,width/2,.081,.77,width-.036,col);
 for(let j of [.068,width-.071])add(0,1.292,j,.093,2.58,.086,frame)
 for(let y of [.118,.734,2.53])add(0,y,width/2,.115,.084,width-.018,frame);
 if(kind!=1){
 add(0,1.61,width/2,.081,1.721,width-.049,col);
 for(let j=0;j<3;j++){
 let h=j==0?.426:j==1?.667:.79;
 let y=j==0?.433:j==1?1.171:2.021;
 add(0,y,width/2,.099,h,width-.218,frame);add(0,y,width/2,.111,h-.056,width-.285,col)
 }
 }else{
 for(let t=0;t<3;t++)add(0,1.62,width/2+(t-1)*.178,.032,1.77,.028,ink);
 for(let j=0;j<3;j++)for(let q of [-1,1])for(let a of [-1,1])for(let l=0;l<8;l++){
 let t=l*PI/6;
 add(.01,1.069+j*.538+a*(.144+.083*cos(t)),width/2+q*(.143+.087*sin(t)),.028,.065,.028,ink,-s*a*q*(t+PI/2))
 }
 }
 add(0,1.13,width-.134,.187,.241,.043,brass);
 m.count=i;m.receiveShadow=true;m.castShadow=false;root.add(m)
 }
 entries.push({u,b,v,wings,angle:0})
 }
 for(const [b,leaves] of [[F,firstDoors],[attic.level,atticDoors]])
 for(const {side,pos,center,hinge,open,width=.90,height=2} of leaves){
  const u=side?pos:center,v=side?center:pos;
  const group=new T.Group();
  group.position.set(u,b,v);
  group.rotation.y=side?-PI/2:0;
  sc.add(group);
  const pivot=new T.Group();
  pivot.position.x=hinge*(width/2-.022);
  group.add(pivot);
  function leafPart(x,y,z,w,h,d,color){
   const part=new T.Mesh(boxGeo,new T.MeshLambertMaterial({color}));
   part.position.set(-hinge*x,y,z);
   part.scale.set(w,h,d);
   part.receiveShadow=true;
   pivot.add(part);
  }
  const span=width-.062;
  leafPart(span/2,height/2+.005,0,span,height-.02,.046,b===F?0xab7750:0xc0ad8e);
  if(b===F)for(const y of [height*.25,height*.75]){
   leafPart(span/2,y,0,span-.19,.80,.058,0x855536);
   leafPart(span/2,y,0,span-.25,.74,.064,0xaf805b);
  }
  leafPart(span-.103,1.02,0,.069,.19,.055,0x666260);
  for(const sign of [-1,1])leafPart(span-.124,1.057,sign*.044,.114,.028,.063,0xa7a39a);
  entries.push({u,b,v,wings:[pivot],directions:[open],angle:0})
 }
}
function swingSides(dt){
 for(let d of entries){
 const openingDistance=d.directions?1.12:2.57;
 let target=!air&&abs(d.b-y)<1.17&&Math.hypot(x-d.u,z-d.v)<openingDistance?1.545:0;
 if(abs(target-d.angle)<.0001)continue;
 d.angle=dt>.3?target:T.MathUtils.damp(d.angle,target,10,dt);
 for(let i=0;i<d.wings.length;i++)d.wings[i].rotation.y=(d.directions?.[i]??((d.u==9.92||d.u==11.33?-1:1)*(i*2-1)))*d.angle;
 signal=true
 }
}
