const eave=2*F;
function palaceShell(){
 // NID 1983, p. 20. Wall axes offset 0.14 m from dimensioned faces.
 for(let b of [0,F]){
 wall(0,6.45,-19,-2.62,b,[...windows([-17.25,-14.5,-9.6,-6.8]),b?[-4.32,1.5,'win']:[-4.32,2.02,'gate']]);
 wall(0,6.45,2.62,11.48,b,[...windows([4.3,7.1,9.55])]);
 wall(0,-5.35,-29.84,-1.7,b,[...windows(b?[-27.8,-23.9,-19.95,-17.5,-14,-12.23,-9,-6.1]:[-27.8,-23.9,-19.95,-17.5,-14,-12.23,-9]),...(b?windows([-3.61]):[[-3.61,1.98,'win',.12,2.77]])]);
 wall(0,-5.35,3.8,11,b,windows([5.85,9]));
 for(let u of [-1.7,3.8])wall(1,u,-7.85,-5.26,b,windows([-6.6],1.16));
 wall(0,-7.85,-1.82,3.92,b,windows([-.25,2.37],1.95));
 wall(1,-29.84,-5.35,29.3,b,windows(b?[-2.2,2,5.1,8.7,12.7,16,19.5,23.1,26.4]:[2,5.1,8.7,12.7,16,19.5,23.1,26.4]));
 wall(1,-19,6.4,29.3,b,[...windows([9,13,16.2,21.9,26.7]),b?[19,1.35,'win']:[19,1.6]]);
 wall(0,29.3,-29.84,-19,b,windows([-27,-23]));
 wall(1,21.65,1.8,29,b,windows([4,8.3,12,16,20,24,27]));
 wall(0,1.8,11,21.65,b,windows([14.6,18.8]));
 wall(1,11.48,6.4,29,b,[...windows([13.4,16.4,23.2,26.6]),b?[9.5,1.42,'win']:[9.5,1.55],b?[19.65,1.5,'win']:[19.65,1.5]]);
 wall(0,29,11.48,21.65,b,windows([14,19.25]));
 wall(1,11,-5.34,1.85,b);
 for(let s of [-1,1])wall(1,2.65*s,6.48,9.19,b);
 wall(0,9.19,-2.65,2.65,b,windows([0],3.64,b?.02:1.55,b?2.45:2.28));
 for(let s of [-1,1])for(let i=0;i<5;i++){
 let X=s*(1.9+i*.16),Z=9.25-i*.13;
 box(X,b+1.93,Z,.18,F,.17,walnut,'wood')
 }
 for(let z of [1.55,2.93,3.84,6.33])box(0,z,9.15,3.68,.09,.08,brass);
 for(let x of [-1.79,-.59,.59,1.79])box(x,3.94,9.17,.12,4.84,.12,walnut,'wood');
 for(let s of [-1,1])for(let i=0;i<8;i++){
 box(s*2.7,b+.25+i*.49,9.22,.35,.3,.38,i%2?white:burg,'wall');
 box(s*2.7,b+.25+i*.49,6.67,.35,.3,.38,i%2?white:burg,'wall')
 }
 }
 for(let x of [-1.18,0,1.18]){
 chain(t=>[x+.51*cos(t*PI),5.66+.6*sin(t*PI),9.06],15,.045,0x098897);
 for(let s of [-1,1])box(x+s*.49,3.73,9.06,.026,4.13,.032,0xf3b932)
 }
 for(let y of [.23,F,eave]){
 let c=y==.23?0xc1ac91:0xbdb7aa;
 for(let [x,z,w,d] of [[-24.42,29.3,11.28,.42],[16.565,29,10.57,.41],[-10.8,6.45,16.35,.49],[7.05,6.45,8.86,.49],[-29.84,12,.48,34.9],[-19,18,.48,22.8],[11.48,17.75,.48,22.58],[21.65,15.4,.48,27.46],[-15.77,-5.35,28.44,.48],[7.3,-5.35,7,.48],[1.05,-7.85,6,.48]]){
 if(y<F&&z==6.45&&x<0)continue;
 if(y<F&&d>21&&(x==11.48||x==-19))continue;
 box(x,y,z,w,.19,d,c,'stone');
 if(y>1)box(x,y-.145,z,w+.055,.087,d+.055,sill,'stone')
 }}
 roof(-9.18,.55,41.32,11.8,eave,6.05);roof(-24.42,11.975,10.84,34.65,eave,5.8,true);roof(16.565,15.4,10.17,27.2,eave,5.65,true);
 // Garden bay, NID p. 27. The octagonal cap meets the main roof.
 onion(1.05,-6.56,eave,3,5.04);
 for(let s of [-1,1]){
  const edge=1.05+s*2.72;
  for(let i=0;i<17;i++)box(edge,.23+i*.44,-7.98,i%2?.37:.55,.395,.24,sill,'stone');
  for(let h of [.31,F,eave])box(edge,h,-6.6,.48,.21,2.99,ivory,'stone')
 }
 for(let x of [-.25,2.37])for(let b of [0,F])
  chain(t=>[x+1.02*cos(PI*t),b+2.91+.46*sin(PI*t),-8.06],18,.12,ivory,'stone');
 gable(-24.42,29.46,eave,5.56);gable(16.565,29.16,eave,5.23);
 for(let x of [-14.45,-7.62,5.52]){
 box(x,8.9,5.27,2.8,2.45,2.4,plaster,'wall');
 gable(x,6.35,9.65,1.57);box(x,8.91,6.5,1.74,1.84,.13,walnut,'wood');
 for(let s of [-1,1])box(x+s*.406,8.91,6.58,.695,1.65,.06,blue,'glass');
 box(x,9.85,6.6,2.65,.165,.31,sill,'stone');box(x,8.02,6.58,2,.16,.34,sill,'stone')
 }
 for(let [x,z] of [[-23.9,6],[-24.42,20],[-13,1],[-3,1],[6,1],[16.565,16]]){
 box(x,13.65,z,1.05,2,.8,0xb48c74,'brick');box(x,14.6,z,1.2,.17,.98,0x855445,'brick');
 for(let j of [-.35,0,.35])rod(x+j,14.8,z,.27,.39,burg,'brick')
 }
 onion(0,7.45,eave,3.27,5.8);
 box(0,7.57,9.47,5.9,.26,.56,sill,'stone');
 crown(0,6.4,9.55,3.3);
 
 // Rusticated portal with fluted columns, shell motif and balcony
 for(let x of [-5.59,-3.05]){
 rod(x,1.67,6.98,.52,3.24,0xc0ad8e,'stone');
 for(let i=0;i<12;i++)rod(x+.246*cos(i*PI/6),1.62,6.98+.246*sin(i*PI/6),.04,2.1,sill,'stone');
 for(let y of [.17,.41,2.74,2.88,3.07])box(x,y,6.98,.69,.19,.74,sill,'stone');
 for(let y of [2.67,2.95])rod(x,y,6.98,.77,.1,ivory,'stone')
 }
 box(-4.32,3.3,6.99,3.59,.33,1.21,sill,'stone');
 crown(-4.32,3.44,7.65,3.3);
 for(let i=0;i<12;i++)rod(-5.84+i*.276,4.13,7.34,.103,.75,sill,'stone');
 box(-4.32,4.56,7.34,3.46,.16,.31,sill,'stone');
 chain(t=>[-4.32+1.08*cos(PI*t),2.64+.53*sin(PI*t),6.74],20,.15,sill,'stone');
 textPanel(-6.19,1.89,6.61,.91,.39,'PZS NR 1',0,'#fff6dc','#902a20');
 for(let x of [-6.9,-2.47]){
 beam([x,3,6.61],[x,2.86,7.23],.055,ink);rod(x,2.76,7.23,.38,.09,ink);rod(x,2.53,7.23,.24,.39,0xffdb94,'glow');rod(x,2.29,7.23,.28,.08,ink)
 }
 // Tower on the garden elevation
 solid(13.45,13.2,-3.06,5.13,26.4,5.21,0xc7b598,'stone');
 for(let s of [-1,1])for(let j of [-1,1])for(let i=0;i<30;i++)box(13.45+s*2.44,.41+i*.87,-3.06+2.47*j,.42,.64,.41,0x9e886e,'brick');
 box(13.45,28.55,-3.06,5.68,5.1,5.68,0xb86a51,'brick');
 for(let i=-3;i<=3;i++)for(let s of [-1,1]){
 let x=13.45+i*.81,z=-3.06+i*.81;
 for(let [X,Z] of [[x,-3.06+s*2.65],[13.45+s*2.65,z]]){
 box(X,26.2,Z,.41,.82,.41,0x94513a,'brick');box(X,31.4,Z,.51,.51,.51,0xa05d40,'brick');
 }
 if(i%2==0)box(x,27.68,-.2,.32,1.61,.1,0x603829,'brick')
 }
 for(let [x,w,y] of [[12.6,.45,19.4],[14.3,.45,19.4],[13.45,.34,24.5]])box(x,y,-.432,w,1.45,.12,ink)
 for(let s of [-1,1]){
 for(let i=-3;i<=3;i++){
  const u=i*.74;
  for(let side of [true,false])chain(t=>{
   const a=u+.36*cos(PI*t),h=25.77+.39*sin(PI*t);
   return side?[13.45+a,h,-3.06+s*2.68]:[13.45+s*2.68,h,-3.06+a]
  },9,.135,sill,'stone')
 }
 }
 {
 let z=-3.06+2.666;
 ball(13.45,21.95,z,1.91,1.91,.11,ink);ball(13.45,21.95,z+.06,1.69,1.69,.105,white);
 for(let j=0;j<12;j++)box(13.45+.73*sin(j*PI/6),21.95+.73*cos(j*PI/6),z+.13,.047,.14,.035,ink,'plain',0,0,-j*PI/6);
 for(let a of [-1.1,.98])beam([13.45,21.95,z+.16],[13.45+.58*sin(a),21.95+.58*cos(a),z+.16],.076,ink)
 }
}
const mainRun=3.6,mainRadius=1.32,mainSpan=2*mainRun+PI*mainRadius;
function staircase(){
 // Straight flights joined by a half-circle under the stained glass.
 let pt=t=>t<0?[-1.32,6.6+t]:t>PI*1.32?[1.32,6.6-(t-PI*1.32)]:[-1.32*cos(t/1.32),6.6+1.32*sin(t/1.32)];
 for(let i=0;i<30;i++){
 let t=-mainRun+(i+.5)*mainSpan/30,p=pt(t),h=F*(i+1)/30;
 let a=Math.max(0,Math.min(PI,t/1.32));
 box(p[0],h/2,p[1],2.42,h,(a==0||a==PI)?.418:.73,0xddd8d3,'stone',0,a);
 box(p[0],h,p[1],2.44,.037,(a==0||a==PI)?.43:.74,0xfffcf6,'marble',0,a)
 box(p[0],h+.021,p[1],1.28,.014,(a==0||a==PI)?.42:.61,0xafaaa3,'stone',0,a);
 for(let s of [-1,1])ball(p[0]+s*.73*cos(a),h+.024,p[1]-s*.73*sin(a),.045,.04,.045,brass);
 }
 solid(0,1.49,4.93,.36,2.98,4.38,0xc9bda9,'marble');
 for(let i=0;i<34;i++){
 let z=2.86+i*.131,h=4.85-(z-2.86)*.39;
 box(0,(2.86+h)/2,z,.36,h-2.86,.141,ivory,'marble');
 for(let j=0;j<4;j++)box(0,h+j*.045,z,.42+.074*sin(j),.068,.15,white,'marble',.37)
 }
 box(0,7.53,7.8,5.5,.18,2.7,0x6a918e);
 for(let x of [-2.53,2.53])solid(x,F+1.78,4.77,.173,3.82,3.68,white,'wall')
 wall(0,3,-2.62,2.62,F,[[1.31,2.33,'gate']]);
 wall(0,3,.12,2.62,0);
 wall(1,2.55,3,6.45,0);
 wall(1,-2.55,3,6.45,0);
 for(let x of [.15,2.47])box(x,F+1.31,3,.164,2.7,.45,0x773f31,'wood')
 for(let j=0;j<33;j++){
 let t=(j+.5)/33*PI,u=1.31+1.16*cos(t),h=.51*sin(t);
 box(u,F+2.67+h/2+.255,3,.12*sin(t)+.01,.54-h,.36,ivory,'wall')
 }
 for(let z of [2.77,3.23])chain(t=>[1.31+1.16*cos(t*PI),F+2.65+.51*sin(t*PI),z],36,.158,0x833e28,'wood');
 chain(t=>[1.31+1.16*cos(t*PI),F+2.65+.51*sin(t*PI),3],32,.128,0x803e2c,'wood',boxGeo);
 for(let x of [-1.1,0,1.1])plant(x,2.15,8.75,.48)
}
function plan(){
 floor(-29.84,11,-5.4,6.5,0);floor(-1.75,3.85,-7.87,-5.36,0);
 floor(-6.31,4.79,.95,6.5,.008,white,'checker');floor(-5.15,-2,-5.35,1,.009,white,'checker');
 floor(-29.84,11,-5.4,3,F);floor(-29.84,-2.53,3,6.56,F);floor(2.53,11,3,6.56,F);floor(-1.8,3.85,-7.9,-5.36,F);
 for(let b of [0,F]){
 wall(1,-19,-5.38,6.39,b,[[-2.8],[3.46]]);
 wall(1,-11.25,-5.38,6.39,b,[[-2.9],[3.44]]);
 wall(0,-.45,-29.84,-11.25,b,[[-21.08]]);
 wall(0,1,-11.25,11,b,b?[[1.65,1.66],[-8],[9.1]]:[[-3.77,1.94],[6.3],[-8.23]]);
 wall(1,11,1.88,6.46,b,[[4.05]]);
 if(b)ceiling(-9.42,.63,40.84,11.89,b+F-.05,false);else{ceiling(-9.42,-1.2,40.84,8.35,F-.21,false);ceiling(-16.21,4.76,27.26,3.54,F-.21,false);ceiling(6.78,4.76,8.44,3.54,F-.21,false)}ceiling(1,-6.57,5.68,2.6,b+F-.03,false);
 floor(11,11.48,1.8,6.45,b);
 ceiling(11.24,4.125,.48,4.65,b+F-.24,false);
 for(let left of [true,false]){
 let x=left?-29.84:11.48,u=left?-19:21.65,z=left?6.48:1.82,e=left?29.32:29;
 let [l,r,s,t]=left?[-25.85,-21.55,18.05,21.39]:[15.2,18.54,18.17,22.47];
 for(let level of b?[F]:[0]){
 if(!level)floor(x,u,z,e,0);
 else splitSlab(x,u,z,e,l,r,s,t,F);
 }
 if(left&&b)ceiling((x+u)/2,(z+e)/2,u-x,e-z,2*F-.24,false);
 else splitSlab(x,u,z,e,l,r,s,t,b+F,true);
 }
 }
 wall(1,-6.3,1,6.45,0,[[3.64,1.7]]);
 wall(1,-5.18,-5.37,1,0,[[-2.3]]);
 wall(1,-2.03,-5.37,1,0,[[-2.15]]);
 wall(1,4.81,-5.37,6.45,0,[[-2.85],[3.47,1.82]]);
 wall(1,-5.18,-5.37,1,F,[[-1.63]]);
 wall(1,7.6,-5.37,1,F,[[-1.8]]);
 staircase();wingPlan()
}
function splitSlab(x,u,z,e,l,r,s,t,h,under=false){
 for(let [a,b,c,d] of [[x,l,z,e],[r,u,z,e],[l,r,z,s],[l,r,t,e]]){
 if(under)ceiling((a+b)/2,(c+d)/2,b-a,d-c,h-.24,false);
 else floor(a,b,c,d,h,white,'stone')
 }
}
