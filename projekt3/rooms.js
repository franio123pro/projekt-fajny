function plant(x,b,z,s=1){
 rod(x,b+.21*s,z,.54*s,.42*s,0x90472c,'stone');rod(x,b+.42*s,z,.61*s,.095*s,0xb06548,'stone');shadow(x,b,z,1.3*s,1.3*s);
 for(let i=0;i<24;i++){
 let a=i*2.39,r=rand()*.63*s,h=(1.61-r/s+rand()*.26)*s;
 let X=x+cos(a)*r,Z=z+sin(a)*r;
 beam([x,b+.42*s,z],[X,b+h,Z],.018*s,0x436527);
 ball(X,b+h,Z,.21*s,.065*s,.69*s,pick([0x507631,0x5d782d,0x364923]),'plain',.32,PI/2-a)
 }}
function table(x,b,z,w=1.5,d=.69,t=0xf5c289){
 solid(x,b+.77,z,w,.071,d,t,t==white?'plain':'board');shadow(x,b,z,w+.96,d+1);
 for(let s of [-1,1])for(let q of [-1,1])box(x+(w/2-.078)*s,b+.38,z+(d/2-.07)*q,.049,.76,.049,ink)
}
function chair(x,b,z,c=walnut){
 box(x,b+.435,z,.42,.053,.44,c);box(x,b+.75,z+.19,.42,.24,.055,c,'plain',-.1);
 for(let s of [-1,1])for(let q of [-1,1])box(x+s*.18,b+(q==1?.41:.21),z+q*.17,.026,q==1?.82:.42,.026,ink)
}
function light(x,b,z,mount=3.55){box(x,b+mount,z,1.48,.093,.37,0x756957);box(x,b+mount-.06,z,1.41,.03,.31,0xfffcdd,'glow')}
function screen(x,y,z,colour=0x345869){
 box(x,y,z,.57,.34,.044,ink);box(x,y,z+.024,.522,.286,.008,colour);
 box(x,y-.191,z+.127,.557,.024,.313,0x28282a);
 for(let j=0;j<5;j++)box(x-.028,y-.177,z+.048+j*.035,.437,.006,.026,0x454947);
 for(let u of [-.21,-.162,-.114,-.065,-.016,.031,.079,.126,.174])box(x+u,y-.173,z+.116,.006,.004,.172,ink);
 box(x-.04,y-.17,z+.231,.177,.008,.024,0x606467);
 box(x,y-.109,z+.034,.184,.015,.003,0x77989a);
 for(let j of [-.018,.025])box(x+j,y+.018,z+.035,.038,.038,.002,0x5b8589);
 for(let j of [-.018,.025])box(x+j,y-.025,z+.035,.038,.038,.002,0x446977);
}
function bookcase(x,b,z,w){
 solid(x,b+1.23,z,w,2.44,.38,walnut,'oak');
 for(let i=0;i<6;i++){
 box(x,b+.15+.38*i,z+.2,w,.046,.09,walnut,'wood');
 for(let a=-w/2+.065;a<w/2-.06;a+=.1){let h=.23+rand()*.115;box(x+a,b+.17+i*.38+h/2,z+.215,.097,h,.064,pick([0x926144,0x656558,0x906739,0x2d443d,0x664035,0x944137,0x435969,0xb09466,0xe2c893]))}
 }}
function classroom(x1,x2,z1,z2,b,title,type='school',building='Pałac'){
 const X=(x1+x2)/2,Z=(z1+z2)/2,W=x2-x1,D=z2-z1;
 zone(title,building+'　/　'+(b==attic.level?'II piętro':b?'I piętro':'Parter'),x1,x2,z1,z2,b);
 const clearHeight=building==='Willa'?villaFloor-.3:
  b===F&&x1>=11.48?palaceY('westCeiling')-F:F-.32;
 if(b===attic.level){
 // Lighting design, rysunki-poddasze.pdf p. 9. Three rows of three
 // longitudinal fittings in each classroom. Spacing is approximate.
 for(const row of [-1,0,1])for(const column of [-1,0,1]){
  const a=X+column*1.48,z=Z+row*D*.30,mount=b+attic.high-.13;
  box(a,mount,z,.32,.10,1.27,white);
  box(a,mount-.055,z,.28,.026,1.23,slate);
  for(let i=-5;i<=5;i++)box(a,mount-.078,z+i*.11,.25,.033,.09,white,'glow')
 }
 }else for(let s of [-1,1])light(X+s*W*.24,b,Z,clearHeight-.05)
 let green=type=='lab'||type=='bio'||type=='log';
 let boardX=X+(title==='Matematyka'?1.36:0);
 let width=building.includes('skrzydło')?Math.max(3.05,Math.min(3.54,W-4.9)):W-.43;
 const backingHeight=b===attic.level?2.16:clearHeight-.05;
 box(boardX,b+backingHeight/2+.05,z1+.176,width,backingHeight,.038,green?0xb5c279:type=='lang'?0xf8d099:white,'wall');
 box(boardX,b+1.83,z1+.25,2.95,1.52,.11,walnut,'wood');
 box(boardX,b+1.84,z1+.32,2.83,1.39,.05,green?white:0x27443d);
 textPanel(boardX,b+2.01,z1+.35,2.41,.39,title,0,green?'#273834':'#e9eee2',green?'#f5f1e7':'#203a30')
 box(boardX,b+1.12,z1+.42,2.96,.06,.18,0x7d695b);
 for(let j=0;j<3;j++)box(boardX+1-j*.141,b+1.164,z1+.432,.117,.022,.026,[white,0xadd7de,0xe2d693][j]);
  if(type=='library'){for(let x of [x1+1.7,x2-1.7])bookcase(x,b,z1+.58,2.69);bookcase(X,b,z2-.72,W-.8);table(X,b,Z,2,.98);chair(X,b,Z+.61);return}
 // Leave a clear approach on the room side of each palace doorway.
 const doors=palaceDoors.filter(d=>d.level===b&&(d.side?
  (d.pos===x1||d.pos===x2)&&d.center>z1&&d.center<z2:
  (d.pos===z1||d.pos===z2)&&d.center>x1&&d.center<x2));
 let cols=W<4.2?1:W<6.4?2:3,rows=D<4.65?2:D>6.8?4:3;
 for(let i=0;i<cols;i++)for(let j=0;j<rows;j++){
 let x=X+(i-(cols-1)/2)*(W-1.55)/cols-(b===attic.level&&i===0?.34:0),z=z1+1.35+(D-2.52)*j/(rows-1),y=b+.817;
 const deskWidth=Math.min(1.46,(W-2)/cols);
 if(doors.some(d=>d.side?
  abs(x-d.pos)<deskWidth/2+1.08&&abs(z+.18-d.center)<.54+d.w/2:
  abs(z+.18-d.pos)<1.62&&abs(x-d.center)<deskWidth/2+d.w/2))continue;
 if(type=='hotel'){if(i==1&&j==1){table(x,b,z,1,1,white);ball(x,y+.13,z,.16,.28,.16,brass)}else if(j%2==0){table(x,b,z,1.56,.86,white);chair(x,b,z+.61,0x33404c);for(let s of [-1,1])rod(x+s*.33,y,z,.34,.024,ivory)}continue}
 if((b===attic.level&&i===0&&(j===rows-1||j===0))||(title==='Matematyka'&&i===0&&j===rows-1))continue;
 table(x,b,z,deskWidth,.65,['pc','bio','lang','lab','design'].includes(type)?white:0xfce0b1);
 for(let s of [-1,1]){
 let a=x+s*.32;
 chair(a,b,z+.48,type=='lang'?blue:walnut);
 if(['pc','bio','design'].includes(type))screen(a,y+.2,z-.14,pick([0x142737,0x1e495d,0x244047]));
 else if(type=='lang'){
 box(a,y+.046,z,.21,.08,.2,0x333632);
 box(a,y+.094,z-.053,.14,.016,.058,0x4e7673);
 for(let v of [-.067,-.026,.018,.064])rod(a+v,y+.093,z+.03,.021,.012,white);
 chain(t=>[a+.119*cos(t*PI),y+.115+.14*sin(t*PI),z],10,.027,ink);for(let q of [-1,1])ball(a+q*.112,y+.11,z,.067,.14,.12,0x52585c)
 }else if(type=='lab'){
 for(let j=0;j<3;j++){rod(a+j*.115-.12,y+.086,z,.088,.16,pick([0x77969b,0x948367,0xb9cfd2]));rod(a+j*.115-.12,y+.195,z,.034,.072,0x90b9b9)}
 }else if(type=='log'&&s==1){box(a,y+.14,z,.42,.28,.33,0xbd956d);box(a,y+.14,z,.06,.285,.34,0xd4b68b)}
 else if(rand()<.24)box(a,y,z,.32,.018,.23,pick([0xcebd92,0x3e5257,0xa95a38]),'plain',0,rand()*.4)
 }}
 if(type=='lab'){solid(x2-.85,b+1.14,z1+.57,1.26,2.27,.78,white);box(x2-.85,b+1.45,z1+.973,1.08,.93,.04,0x6a8082)}
 if(type=='pc'){
 const station=doors.some(d=>!d.side&&d.pos===z1&&abs(d.center-(x1+1))<1.6)?x2-1:x1+1;
 table(station,b,z1+.62,1.12,.62);for(let a of [-.3,.3])box(station+a,b+1.14,z1+.62,.046,.69,.052,ink);for(let y of [.88,1.32,1.46])box(station,b+y,z1+.62,.64,.04,.18,ink);rod(station,b+1.28,z1+.62,.09,.13,brass)}
 if(type=='bio'){table(X,b,z1+.59,1.28,.6);ball(X,b+1.1,z1+.6,.75,.42,.31,ivory);for(let i=0;i<7;i++)ball(X-.26+i*.08,b+1.13,z1+.73,.045,.36,.076,0xba9275)}
 if(type=='school')plant(x2-.67,b,z1+.72,.62)
}
function palaceRooms(){
 lobby();
 zone('Sala historyczna','Pałac　/　I piętro',-5.18,7.6,-7.6,1,F);
 for(let x of [-5.01,-2.2]){
 for(let [a,b] of [[-5.26,-3.04],[-1.42,.84]]){
 panels(1,x,a,b,0,1.32);strip(1,x,(a+b)/2,2.17,b-a,1.66,.051,white,'tile2');
 for(let j of [a+.028,b-.028])strip(1,x,j,2.17,.045,1.66,.085,brass)
 }
 strip(1,x,-2.22,2.84,1.7,.26,.07,white,'tile2')
 }
 passage();
  // Blue faience surrounds and shaped plaster mouldings
 for(let [s,p,a,b] of [[0,-.27,-18.82,-16.11],[0,-.27,-14.5,-11.44],[1,-18.83,-.27,2.68],[1,-18.83,4.21,6.3],[1,-11.43,-.27,2.66],[1,-11.43,4.24,6.3]]){
 let u=(a+b)/2;
 for(let v of [a+.142,b-.142])strip(s,p,v,1.56,.28,2.92,.055,white,'tile1');
 for(let v of [.38,F-.53])strip(s,p,u,v,b-a,.28,.06,white,'tile0');
 for(let j of [0,.072]){
 let c=(b-a)/2-.51-j,h=1.03-j;
 let pts=[[-c+.28,h],[c-.28,h],[c,h-.28],[c,-h+.28],[c-.28,-h],[-c+.28,-h],[-c,-h+.28],[-c,h-.28],[-c+.28,h]];
 for(let i=1;i<pts.length;i++)beam(...pts.slice(i-1,i+1).map(([v,y])=>s?[p,y+1.62,u+v]:[u+v,y+1.62,p]),.05,j?0xbfb8ab:white)
 }}
 for(let y of [.39,F-.53])box(-15.13,y,6.272,7.45,.28,.072,white,'tile0');
 for(let x of [-18.6,-16.02,-13.02,-11.62])box(x,1.61,6.26,.28,2.75,.071,white,'tile1');
 box(-18.13,1.46,.45,1.79,2.92,.53,white,'tile0',0,PI/4);box(-17.95,.59,.63,1.12,1.16,.19,ink,'plain',0,PI/4);
 ceiling(-15.1,3,7.5,6.56,F-.28);chandelier(-13.1,F-.35,3);plant(-18.13,0,5.54);
 laguna();
  for(let x of [-1.83,4.63])for(let [a,b] of [[-5.14,-3.66],[-1.25,.84]])panels(1,x,a,b,0,F-.30);
 panels(0,.82,-1.85,4.64,0,F-.35);
 ceiling(1.4,-2.11,6.32,5.99,F-.24);table(1.56,0,-2.33,3,1.15);chair(1.5,0,-1.52);screen(1.43,1.03,-2.39);
 offices();
  // Former salon
 ceiling(1.26,-2.16,12.4,6.05,2*F-.11);chandelier(-2.87,2*F-.28,-2.1);chandelier(5.35,2*F-.28,-2.1);
 for(let x of [-1.73,3.83])box(x,2*F-.37,-2.18,.24,.36,6.17,walnut,'wood')
 for(let x of [-3.46,5.75])for(let i=0;i<5;i++)for(let j=0;j<3;j++){
 let X=x+(i-2)*.49,Y=F+1.36+j*.66;
 box(X,Y,-5.09,.442,.592,.063,walnut,'wood');box(X,Y,-5.048,.385,.534,.03,pick([0x682f25,0x895543,0x57352b]));
 }
 for(let x of [-3.36,-.45,2.64,5.76])for(let z of [-3.89,-2.41,-.96]){
 table(x,F,z,1.82,.64);for(let a of [-.46,.46])chair(x+a,F,z+.51)
 }
 for(let x of [.09,2.51])plant(x,F,-6.3);
 for(let s of [-1,1])box(7.23,F+.77,-3.3+.89*s,.43,1.58,.27,ivory,'marble');
 box(7.37,F+.6,-3.3,.14,1.2,1.55,ink);
 box(7.18,F+1.57,-3.3,.61,.18,2.34,white,'marble');
 wingRooms()
}
