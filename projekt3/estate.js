function villa(){
 // Local long axis follows the park, with an axial hall and a rounded stair bay.
 for(let b of [0,villaFloor]){
 wall(1,21.6,38.5,48.59,b,windows([41,46.6]),cream,villaFloor);
 wall(1,21.6,51.38,60.3,b,windows([52.92,57.4]),cream,villaFloor);
 wall(1,34.8,38.5,60.3,b,[...windows([40.8,44,47.26,53.51,57.8]),b?[50,1.51,'win']:[50,1.86]],cream,villaFloor);
 for(let z of [38.5,60.3])wall(0,z,21.57,34.85,b,windows([24.62,31.6]),cream,villaFloor);
 for(let z of [48.59,51.38])wall(0,z,21.65,34.82,b,[[26.92,1.36],[32.68]],cream,villaFloor)
 for(let z of [43.84,55.91])wall(0,z,21.64,34.8,b,[[26.3],[32.68]],plaster,villaFloor);
 for(let [a,e] of [[38.5,48.59],[51.38,60.3]])wall(1,28.22,a,e,b,[[a+2.63],[e-2.27]],plaster,villaFloor);
 for(let j=0;j<4;j++){
 let a=[38.5,43.84,51.38,55.91][j],e=[43.84,48.59,55.91,60.3][j];
 for(let k=0;k<2;k++){
 let x=k?28.22:21.6,u=k?34.8:28.22;
 let title=(b?['Język niemiecki','Obsługa gościa','Język obcy','Logistyka','Spedycja','Gospodarka materiałowa','Logistyka transportu','Język niemiecki']:['Biblioteka','Recepcja','Jadalnia','Hotelarstwo','Technologia żywienia','Gastronomia','Pracownia usług','Pracownia hotelarska'])[j*2+k];
 let kind=b?['lang','hotel','lang','log','pc','log','pc','lang'][j*2+k]:j==0&&!k?'library':'hotel';
 if(j%2==0){
 classroom(x,u,a,e,b,title,kind,'Willa')
 }else{
 zone(title,'Willa　/　'+(b?'Piętro':'Parter'),x,u,a,e,b);
 for(let t of [a+1.35,e-1.42]){
 table((x+u)/2,b,t,2.1,.88,white);
 for(let s of [-1,1]){chair((x+u)/2+s*.54,b,t+.55,blue);rod((x+u)/2+s*.54,b+.83,t,.35,.025,white)}
 }
 chandelier((x+u)/2,b+3.45,(a+e)/2)
 }
 }}
 zone('Willa pałacowa','Główna 2b',21.5,34.94,38.4,60.4,b);
 }
 floor(21.54,34.84,38.46,60.32,0);floor(21.54,34.84,38.46,48.59,villaFloor);floor(21.54,34.84,51.38,60.32,villaFloor);
 floor(25.46,34.84,48.59,51.38,villaFloor);
 ceiling(28.18,49.39,13.2,21.86,7.56,false);
 for(let [x,w,z,d] of [[28.17,13.13,43.53,10],[28.17,13.13,55.88,8.94],[30.17,9.12,49.98,2.77]])ceiling(x,z,w,d,3.55,false);
 for(let y of [.26,3.8,7.56])for(let x of [21.54,34.83]){
 if(x>30&&y<1)continue;
 box(x,y,49.4,.51,.19,22,white,'stone')
 }
 roof(28.18,49.38,13.44,21.88,7.66,4.22,true,0x728396);
 for(let z of [42,46,53.7,57]){box(33,8.52,z,2.58,1.72,1.85,cream,'wall');box(34.32,8.6,z,.13,1.32,1.16,blue);roof(33, z,2.77,2.12,9.34,.9)}
 for(let z of [48.7,51.29]){rod(35.44,1.8,z,.41,3.6,sill,'stone');for(let y of [.34,3.41])rod(35.44,y,z,.57,.3,cream,'stone')}
 box(35.15,3.63,50,1.88,.31,3.57,cream,'stone');
 for(let i=0;i<13;i++)rod(35.97,4.11,48.51+i*.25,.085,.8,ivory,'stone');
 box(35.97,4.51,50,.19,.15,3.46,ivory,'stone');textPanel(36.096,3.62,50,1.41,.28,'Willa',PI/2);
 onion(21.58,50,7.69,2.31,3.66);
 villaStairs()
}
const villaRun=3.86,villaRad=.73,villaSpan=2*villaRun+PI*villaRad;
function villaRise(a,b,h){
 if(a>=25.46||a<20.025||b<48.59||b>51.38)return;
 let u=a-21.6,v=b-49.985;
 if(Math.hypot(Math.min(u,0),v)<.194)return null;
 let t=u<0?villaRun+villaRad*Math.atan2(-u,v):v>0?villaRun-u:villaSpan-villaRun+u;
 return villaFloor*t/villaSpan
}
function villaStairs(){
 const pos=(t,r=.73)=>{
 let a=T.MathUtils.clamp((t-villaRun)/villaRad,0,PI);
 let x=21.6-r*sin(a)+Math.max(0,villaRun-t,t-villaSpan+villaRun);
 return [x,49.985+r*cos(a),a]
 }
 for(let j=0;j<20;j++){
 let a=(j+.5)*PI/20,u=21.6-1.397*sin(a),v=49.985+1.397*cos(a);
 let win=j>=8&&j<12;
 for(let b of [0,villaFloor]){
 box(u,b+villaFloor/2,v,.231,villaFloor,.218,win?0xb7d2cb:cream,win?'glass':'wall',0,-a);
 if(win){
 for(let [y,h] of [[.476,.952],[3.47,.76]])box(u,b+y,v,.242,h,.231,cream,'wall',0,-a);
 for(let y of [.951,2.34,3.12])box(u,b+y,v,.245,.081,.271,walnut,'wood',0,-a);
 if(j%2==0)box(u,b+1.96,v,.037,2.18,.264,walnut,'wood',0,-a);
 }
 }
 hit(u,v,.186,.183,0,7.68)
 }
 for(let b of [.01,2*villaFloor])rod(21.6,b-.12,49.985,2.75,.163,cream,'wall');
 let n=30;
 for(let j=0;j<n;j++){
 let t=(j+.5)*villaSpan/n,[u,v,a]=pos(t),h=villaFloor*(j+1)/n;
 let L=t>villaRun-.16&&t<villaSpan-villaRun+.16?.657:.357;
 box(u,h-.127,v,L,.227,1.31,0xb78148,'wood',0,-a);
 box(u,h-.024,v,L+.036,.055,1.334,0xf2bc82,'board',0,-a);
 for(let r of [.134,1.283]){
 let [x,z]=pos(t,r),[x2,z2]=pos(t+villaSpan/n,r);
 rod(x,h+.427,z,j%5?.038:.065,.887,walnut,'wood');
 for(let y of [.136,.692])ball(x,h+y,z,.073,.102,.073,walnut,'wood');
 beam([x,h+.87,z],[x2,h+.87+villaFloor/n,z2],.081,walnut,'wood')
 }
 }
 for(let b of [0,villaFloor]){
 for(let x of [27.9,31.23,34.05])ball(x,b+3.281,49.994,.394,.154,.394,white,'glow');
 for(let z of [48.762,51.212]){
 for(let [x,d] of [[25.527,1.217],[29.825,4.118],[33.982,1.021]]){
 box(x,b+.615,z,d,1.145,.044,0xe3c7a4,'wall');
 box(x,b+1.187,z,d,.059,.067,walnut,'wood')
 }
 }
 }
}
function vault(x,z,w,d,y,h,tone,bays){
 for(let i=0;i<30;i++){
 let t=PI*(i+.5)/30,a=-w/2*cos(t),b=y+h*sin(t),dx=.5*w*sin(t),dy=h*cos(t);
 box(x+a,b,z,.108*Math.hypot(dx,dy),.13,d,tone,'plain',0,0,Math.atan2(dy,dx))
 }
 for(let j=0;j<bays;j++){
 let u=z+d*(j/bays-.5);
 for(let s of [-1,1])chain(t=>[x-.493*w*cos(t*PI),y-.07+h*sin(t*PI),u+d/bays*(.5+s*(.5-t))],18,.093,ivory);
 ball(x,y+h-.12,u+d/bays*.5,.34,.14,.34,ivory)
 }}
function hoop(x,z,y,side){
 box(x,y,z,1.81,1.09,.088,white);box(x,y-.12,z+side*.06,.67,.49,.044,ink);box(x,y-.12,z+side*.094,.59,.403,.045,white);
 ring(x,y-.34,z+side*.35,.25,.034,0xb53515,true);
 for(let j=0;j<12;j++){let a=j*PI/6;beam([x+.25*cos(a),y-.35,z+side*.35+.25*sin(a)],[x+.16*cos(a+.5),y-.77,z+side*.35+.16*sin(a+.5)],.012,white)}
}
function lines(x,z,w,d,col,y=.018){
 for(let s of [-1,1]){
 box(x+s*w/2,y,z,.052,.014,d,col);
 box(x,y,z+s*d/2,w,.014,.052,col)
 }}
function net(x,z,w,top){
 for(let i of [-1,1]){rod(x+i*w/2,top/2,z,.085,top+.14,blue);hit(x+i*w/2,z,.12,.12)}
 for(let j=0;j<=10;j++)box(x,top-j*.1,z,w,j==0?.055:.009,.014,j==0?white:ink)
 for(let j=-w/2;j<=w/2;j+=.102)box(x+j,top-.5,z,.009,1,.009,ink)
}
function gym(){
 let x=-48,z=72.6,col=0xffe6aa;
 zone('Sala gimnastyczna','Dawna ujeżdżalnia　/　Główna 2d',-54.5,-41.45,58.56,86.67,0,8);
 floor(-54.5,-41.5,58.6,86.6,0);
 for(let a of [58.6,86.6])wall(0,a,-54.5,-41.5,0,[],col,7.31)
 wall(1,-54.5,58.6,86.6,0,windows([60.6,64.6,68.6,72.6,76.6,80.6,84.6],1.53,1.7,2.35),col,7.31);
 wall(1,-41.5,58.6,86.6,0,[...windows([60.6,64.6,68.6,76.6,80.6,84.6],1.52,1.7,2.35),[72.6,1.74]],col,7.31);
 roof(x,z,13,28,7.3,2.12,true);vault(x,z,12.85,27.83,2.62,4.29,0xf2d193,7);
 for(let s of [-1,1]){
 let a=x+s*6.29;
 for(let j=0;j<7;j++){
 let u=60.6+j*4;
 if(j!=3||s<0){box(a,.63,u,.07,.63,2.9,walnut,'wood');for(let i=-9;i<=9;i++)box(a-s*.046,.63,u+i*.14,.06,.47,.12,white)}
 for(let f of [-1,1])box(x+s*6.69,2.69,u+f*1.43,.2,5.34,.24,ivory,'wall')
 chain(t=>[x+s*6.69,5.3+.89*sin(t*PI),u+1.43*cos(t*PI)],15,.178,ivory)
 ball(x+s*5.04,5.01,u,.16,.33,.32,0xfffcde,'glow')
 }
 let end=z+13.67*s;
 hoop(x,end-s*.31,3.35,-s);
 for(let j=-5;j<=5;j++)box(x+j*.92,1.38,end,.075,2.76,.165,0xecc288,'board');
 for(let i=0;i<14;i++)box(x,.18+i*.194,end,9.19,.051,.056,0xeec582,'board');
 box(x,.02,z+3*s,9,.012,.05,white);
 for(let k=-1;k<=1;k++)box(x+s*6.22,2.11,z+4.1*k,.19,1.12,1.1,blue)
 }
 for(let s of [-1,1]){box(x+4.53*s,.02,z,.045,.02,22,0xae4431);for(let t of [-1,1])box(x+t*5.62,.45,z+s*8.46,.46,.075,5.2,walnut,'oak')}
 lines(x,z,9,18,white);ring(x,.025,z,1.62,.036,0xb64c2e,true);net(x,z,10.36,2.35);
 for(let i=0;i<3;i++){ball(-42.45,.15,61.25+i*.36,.29,.29,.29,0xe3aa42);shadow(-42.45,0,61.25+i*.36,.47,.47)}
 textPanel(-41.28,3.6,z,2.3,.42,'Gimnastyka',PI/2);
 solid(-48,4.3,104,13,8.6,34.8,white,'wall');roof(-48,104,13,34.8,8.6,2.62,true);
 for(let j=0;j<9;j++)for(let y of [2.4,6.2])box(-41.47,y,88.8+j*3.77,.12,1.76,1.4,blue)
}
function internat(){
 let x=44,z=99;
 wall(1,37.23,68.5,129.5,0,[[98.99,1.74],...windows(Array.from({length:16},(_,i)=>70.8+3.48*i+(i>=8?3.92:0)),1.71)],white,dormFloor);
 wall(1,50.75,68.5,129.5,0,windows(Array.from({length:17},(_,i)=>70.8+3.5*i),1.8),white,dormFloor);
 for(let a of [68.5,86,96.8,101.2,111.5,120.4,129.5])wall(0,a,37.23,50.75,0,a==68.5||a==129.5?[]:[[44,1.89]],plaster,dormFloor);
 floor(37.19,50.82,68.5,129.5,0,white,'marble');floor(37.19,50.82,68.5,86,.006,0xffe1b4,'checker');
 zone('Stołówka','Internat',37.2,50.8,68.5,86);zone('Świetlica','Internat',37.2,50.8,86,96.8);zone('Hol internatu','Internat',37.2,50.8,96.8,101.2);
 for(let z of [73,77.2,81.4]){
 for(let a of [39.1,41.74,46.24,48.89]){
 table(a,0,z,1.86,1.18,0xf1df9b);
 for(let i=-4;i<=4;i++)box(a+i*.2,.81,z,.065,.01,1.18,0xaea26b)
 for(let j=-2;j<=2;j++)box(a,.813,z+j*.2,1.86,.008,.075,0xb3a67b)
 for(let s of [-1,1])chair(a+s*.58,0,z+.78,pick([0x9aaa32,0xe19437]))
 }
 rod(42.97,1.91,z,.29,3.82,cream);light(40,0,z);light(47,0,z)
 }
 for(let a of [39.5,47.9]){
 bookcase(a,0,86.53,3.24);table(a,0,91,2.02,1);chair(a,0,91.74,0xa32936);
 for(let s of [-1,1]){box(a+s*.89,.41,95.88,1.64,.75,.85,0x46433c);box(a+s*.89,.81,96.23,1.64,.85,.22,0x635042)}
 light(a,0,92)
 }
 for(let a of [101.2,111.5,120.4]){
 let end=a==101.2?111.5:a==111.5?120.4:129.5;
 for(let side of [-1,1]){
 wall(1,44+side*1.37,a,end,0,[[a+2.31]],plaster,dormFloor);
 let u=44+side*4;
 zone('Pokój internatu','Przykładowe wyposażenie',u-2.54,u+2.54,a,end);
 for(let j of [-1,1]){let v=u+j*1.49;solid(v,.28,end-1.51,1.27,.54,2.43,walnut,'board');box(v,.6,end-1.51,1.21,.17,2.37,0x964a48);box(v,.76,end-2.27,.91,.16,.56,white)}
 table(u,0,a+2.54,1.48);chair(u,0,a+3.07,0x9c3836);solid(u,1.15,a+.57,2.11,2.3,.71,white,'board');light(u,0,a+3.7)
 }}
 solid(x,5.74,z,13.6,3.85,61,white,'wall');roof(x,z,13.6,61,7.64,3.72,true);
 for(let j=0;j<17;j++)for(let s of [-1,1]){
 let u=70.9+j*3.52;
 box(x+s*6.84,5.62,u,.11,1.86,1.89,blue);box(x+s*6.92,5.62,u,.08,1.87,.08,ivory);box(x+s*6.95,6,u,.08,.08,1.92,ivory)
 if(j%3!=2){box(x+s*5.59,8.51,u,2.36,1.88,2.29,white,'wall');box(x+s*6.8,8.55,u,.11,1.25,1.91,blue);roof(x+s*5.59,u,2.57,2.68,9.43,.71)}
 }
 textPanel(37.06,2.99,99,1.52,.38,'INTERNAT',-PI/2,'#fff9ef','#872231')
}
function horse(x,z,c,flip=1){
 const B=(u,y,v,a,b,d,k=c,r=0)=>ball(x+u*flip,y,z+v,a,b,d,k,'plain',0,0,r*flip);
 B(0,1.31,0,1.77,.73,.68);B(-.59,1.37,0,.75,.74,.72);B(.53,1.37,0,.64,.76,.62);B(.8,1.72,0,.53,1.04,.47,c,-.49);B(.61,1.89,0,.29,.88,.4,ink,-.67);B(1.16,2.025,0,.78,.36,.33,c,-.56);B(1.43,1.84,0,.28,.24,.31,0x443832,-.59);
 for(let q of [-1,1]){
 B(1.05,2.3,.092*q,.095,.25,.072,c,-.36);B(1.15,2.09,.154*q,.056,.055,.031,ink);
 for(let s of [-1,1]){
 let a=x+flip*(s*.59+.052*q),v=z+q*.2,t=a+(s<0?-.18:.044)*flip;
 B(s*.59+.052*q,1.073,.2*q,.33,.673,.245);
 beam([a,1.16,v],[t,.54,v],.145,c);ball(t,.54,v,.18,.2,.16,c);beam([t,.54,v],[a,.123,v],.11,c);ball(a,.086,v,.21,.17,.17,ink)
 }}
 for(let j=0;j<5;j++)chain(t=>[x-flip*(.87+.33*t),1.52-1.23*t,z+.04*j-.08+.05*sin(6*t)],8,.077,ink);
 shadow(x,0,z,3.54,1.4);hit(x,z,2.18,.79)
}
function stables(){
 zone('Stajnia','Dawny folwark',-59,17,139.5,155.05);
 floor(-59,17,139.6,155,0,0x957057,'cob');
 for(let s of [-59,17])wall(1,s,139.6,155,0,[[147.25,2.77,'gate']],white,5.3);
 for(let z of [139.6,155])wall(0,z,-59,17,0,[[-2,3.12,'gate'],[-40,3.13,'gate'],...windows([-55,-50,-45,-35,-30,-25,-20,-15,-10,-6,3,8,13],1.28,2.42,1.11)],0xf2e5d3,5.3);
 roof(-21,147.3,76.4,15.7,5.31,3.53);
 for(let i=0;i<24;i++){
 let t=PI*(i+.5)/24;
 box(-21,2.47+1.88*sin(t),147.3+2.43*cos(t),75.74,.17,.36,white,'wall',t-PI/2);
 }
 for(let i=0;i<20;i++)chain(t=>[-58.8+i*3.94,2.41+1.87*sin(t*PI),147.3+2.3*cos(t*PI)],14,.17,ivory,'wall'); // central length adjusted below
 for(let j=0;j<19;j++){
 let x=-57+j*4;
 if(j==4||j==14)continue;
 for(let s of [-1,1]){
 let z=147.3+s*2.35,v=147.3+s*5;
 rod(x-1.75,1.46,z,.42,2.93,white,'stone');rod(x-1.75,2.81,z,.68,.26,sill,'stone');rod(x-1.75,.15,z,.64,.29,sill,'stone');
 solid(x-1.75,.67,v,.16,1.36,5.19,white,'wall');
 solid(x,.62,z,3.55,1.24,.15,walnut,'oak');for(let i=-8;i<=8;i++)rod(x+i*.19,1.72,z,.034,.98,ink);
 box(x,2.21,z,3.66,.08,.08,ink);
 chain(t=>[x-1.75,z*0+2.86+1.05*sin(t*PI),z+s*4.97*t],12,.23,white,'wall')
 if((j+3*s)%3==0)horse(x,v-s*1.35,pick([0x704128,0x9d542c,0x49332d,0xc0ad94]),-s)
 }
 if(j%2==0){rod(x,4.1,147.3,.024,1.9,ink);rod(x,3.13,147.3,.42,.18,white,'glow')}
 }
 for(let z of [144.97,149.62])box(-21,3.99,z,75.8,.82,.39,white,'wall');
 textPanel(-2,3.81,139.42,3.4,.51,'Stajnia',PI);
 solid(30,4.77,149.34,25.89,9.54,18.48,0xf3dbba,'wall');roof(30,149.34,26,18.5,9.54,4.14);
 for(let i=0;i<5;i++)for(let y of [2,5.58,8.35])box(19.2+i*5.42,y,140,.95,1.29,.21,blue);
 // Riding hall and adjacent all-weather paddock
 zone('Kryta ujeżdżalnia','Jeździectwo',83,97,224,253,0,8);
 floor(83,97,224,253,0,0xf2debd,'sand');
 for(let x of [83,97]){
 wall(1,x,224,253,0,windows([226,230,234,238,242,246,250],1.82,2.66,2.04),white,5.54);
 for(let j=0;j<8;j++)box(x,2.77,224.12+4.1*j,.59,5.54,.43,0xc17b53,'brick');
 box(x==83?83.23:96.77,.74,238.5,.15,1.48,28.9,0x975e48,'wood')
 }
 for(let z of [224,253]){
 wall(0,z,83,97,0,[[88,3.55,'gate']],white,5.54);
 for(let x of [83,92,97])box(x,2.77,z,.52,5.54,.49,0xc88054,'brick')
 }
 roof(90,238.5,14,29,5.54,2.31,true,0x904034);
 for(let j=0;j<7;j++){
 let z=226+j*4;
 box(90,5.22,z,13.83,.21,.21,walnut,'wood');for(let s of [-1,1])beam([90+s*6.79,4.14,z],[90+s*4.4,5.2,z],.17,walnut,'wood')
 }
 horse(91,236,0x71412a);
 for(let [x,z,w,d] of [[-1,249,22,59],[35,296,26,74]]){
 floor(x-w/2,x+w/2,z-d/2,z+d/2,.006,white,'sand');
 for(let s of [-1,1]){
 for(let j=-d/2;j<=d/2;j+=2.9)rod(x+w/2*s,.71,z+j,.145,1.42,white);
 for(let y of [.66,1.24]){
 box(x+w/2*s,y,z,.092,.078,d,white);
 for(let q of [-1,1])box(x+(w/4+1)*q,y,z+d/2*s,w/2-2,.091,.092,white)
 }
 hit(x+w/2*s,z,.1,d);for(let q of [-1,1])hit(x+(w/4+1)*q,z+d/2*s,w/2-2,.1);
 }
 for(let j=0;j<4;j++){
 let u=x+(j%2?4:-4),v=z-14+j*9;
 for(let s of [-1,1])rod(u+s*1.83,.76,v,.105,1.52,white);
 for(let i=-5;i<=5;i++)box(u+i*.332,.94,v,.333,.086,.092,i%2?0xa82c28:white);
 hit(u,v,3.76,.17)
 }}
 horse(4,231,0xa27047);horse(-6,253,0x544139,-1);
 zone('Plac jeździecki','Jeździectwo',-12,11,219,279)
}
function court(){
 let x=89.75,z=10.4;
 zone('Boisko wielofunkcyjne','Sport　/　Park',78,101,-11,32);
 floor(79,100.5,-10.65,31.42,0,0xe67552,'wall');
 floor(80,99.5,-9.6,30.4,.008,0x8ca577,'wall');
 for(let s of [-1,1]){
 let v=z+19.36*s;
 box(x,.014,v-3*s,5.1,.009,6.1,0xc95639,'wall');
 hoop(x,v-s*1.23,3.34,-s);rod(x,1.75,v+s*.58,.141,3.51,blue);
 beam([x,3.5,v+s*.58],[x,3.48,v-s*1.15],.111,blue);
 for(let k of [-1,1]){rod(x+k*1.5,1.022,v,.09,2.06,white);for(let j=0;j<18;j++)box(x+k*1.51,.069+j*.114,v,.103,.106,1.33,white)}
 box(x,2.06,v,3.1,.097,.097,white);
 for(let j=0;j<22;j++)box(x+.14*j-1.48,1,v+s*.71,.016,2,.016,white);
 for(let i=0;i<17;i++)box(x,.11*i,v+s*.71,3,.019,.019,white);
 chain(t=>[x+5.86*cos(PI*t),.038,v-s*5.86*sin(t*PI)],44,.06,0xffd341);
 for(let j=0;j<=14;j++)rod(x+10.98*s,2.24,z+3*j-21,.102,4.5,0x2a553f);
 for(let j=0;j<7;j++)rod(x-9+3*j,2.24,z+21*s,.102,4.5,0x284432)
 }
 mat('wire',drawTex(128,g=>{g.fillStyle='#27583d';g.fillRect(0,0,128,4);g.fillRect(0,0,4,128)}),.127,{alphaTest:.16,side:T.DoubleSide});
 for(let s of [-1,1]){
 box(x,2.23,z+21*s,21.98,4.46,.01,white,'wire');hit(x,z+21*s,21.98,.02);
 for(let k of [-1,1]){box(x+10.98*s,2.23,z+11.66*k,.01,4.46,18.66,white,'wire');hit(x+10.98*s,z+11.66*k,.018,18.66)}
 }
 lines(x,z,19.5,39.8,white,.032);lines(x,z,9,18,0xffff88,.035);ring(x,.034,z,2.99,.052,white,true);box(x,.029,z,19.6,.01,.063,white);
 for(let j=0;j<4;j++){
 let z=3+j*5;
 rod(72,1,z,.23,2,0x427737);rod(72,2.1,z,.48,.19,0x595c5d);
 for(let s of [-1,1]){
 let a=72+.72*s;beam([72,.58,z],[a,.58,z],.12,blue);rod(a,.77,z,.08,.44,0x337b36);rod(a,1,z,.52,.094,0x424535);
 ring(a,1.48,z,.31,.069,0x419844)
 }}
}
