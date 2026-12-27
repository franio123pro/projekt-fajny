function park(){
 floor(-860,845,-865,920,-.068,0xc3d480,'grass');
 // Paved approaches and estate lanes
 for(let [x,z,w,d] of [[-3.76,19,30.58,25.15],[-1,33,66,4],[32.5,35,3.8,27],[38,51,6,6],[38,62,7,31],[0,44.5,6.5,22],[-22,46,5.5,25],[-38,77,5.2,89],[0,134.5,122,8.5],[58,71,4,130],[114,73,4,217],[53,57,31,3],[67,10,24,3],[49,-15,130,3.2],[-34,-10,4,91],[2,-10,72,3.3],[63,174,4.8,116],[75,214,31,4],[88,218,5,14],[1,190,5,66],[39,204,81,4],[54,99,10,3],[34,99,7,3],[33,76,3,47],[25,71,16,3]]){
 floor(x-w/2,x+w/2,z-d/2,z+d/2,-.024,w==30.58?0xe4e8eb:0xf5ebd6,w>20&&d>20||z==33?'cob':'sand')
 }
 street();
 for(let j=0;j<21;j++){
 let x=j%2==0?55:-33,z=6+j*6;
 rod(x,1.98,z,.105,4,ink);rod(x,.41,z,.23,.84,ink);ball(x,4.12,z,.54,.56,.54,white,'glow');rod(x,4.49,z,.33,.13,ink)
 }
 // Glasshouse outlines and garden pavilion
 for(let [x,z,w,d] of [[19,-73,8,19],[91,-60,32,3.7],[54,-60,33,3.6],[18,-60,16.3,4.1],[156,99,9.78,50.4]]){
 solid(x,1.79,z,w,3.58,d,white,'wall');roof(x,z,w,d,3.65,1.74,d>w,0x8c4c34);
 for(let i=1;i<w/1.82;i++)box(x-w/2+1.82*i,1.85,z+d/2,1.56,2,.1,blue)
 }
 for(let x of [-.5,5.56])wall(1,x,-39,-33,0,[],cream,4.42)
 wall(0,-39,-.55,5.6,0,[],cream,4.42);wall(0,-33,-.55,5.6,0,[[2.5,1.92,'gate']],cream,4.42);
 roof(2.5,-36,6.3,6.1,4.43,1.13,true);gable(2.5,-32.84,4.37,2.89);crown(2.5,3.17,-32.61,2.41);floor(-.55,5.58,-39,-33,0,white,'marble');
 zone('Pawilon ogrodowy','Park',-2,7,-40,-30);
 // Irregular tree crowns built out of leaf clusters with alpha cutouts
 let leaves=drawTex(512,g=>{
  // Group leaves around branch tips, leaving light between the sprays.
  for(let j=0;j<93;j++){
   let t=j*2.4,radius=203*Math.sqrt(rand());
   let cx=256+cos(t)*radius,cy=256+sin(t)*radius*.93;
   let light=rand()*24+41-cy*.045;
   for(let i=0;i<32;i++){
   let a=rand()*TAU,r=rand()**.62*49;
   let x=cx+cos(a)*r,y=cy+sin(a)*r*.85;
   g.fillStyle='hsl(54, '+(7+rand()*19)+'%, '+(light+rand()*31)+'%)';g.beginPath();g.ellipse(x,y,5+rand()*9,2.8+rand()*5,rand()*PI,0,TAU);g.fill()
  }}});
 mat('leaf',leaves,0,{side:T.DoubleSide,alphaTest:.49});
 function tree(x,z,h=10){
 let r=h*(.25+.17*rand()),tone=new T.Color(pick([0x748e42,0x668538,0x94a749,0x507337,0x84934a,0x526d34]));
 // Root flares and a darker contact shadow under the canopy.
 shadow(x,-.04,z,h*.32,h*.32);
 if(h>8)for(let i=0;i<5;i++){
  let a=i*TAU/5+h;
  beam([x,h*.068,z],[x+h*.051*cos(a),0,z+h*.051*sin(a)],h*.021,0x7f6a54,'bark')
 }
 rod(x,h*.36,z,h*.058,h*.73,0x927c68,'bark');shadow(x,-.048,z,r*3.3,r*3.3);hit(x,z,.49,.49);
 for(let i=0;i<8;i++){
 let a=i*2.394,r2=rand()*.65*r+.13*r,u=x+cos(a)*r2,v=z+sin(a)*r2,w=h*(.55+rand()*.4);
 // Branch tips by the end walls must stay outside the two wings. Keep
 // the trunks fixed and account for the diagonal of each rotated leaf card.
 const edge=x>=11.34-2*r&&x<=21.79+2*r?29.14:
  x>=-29.98-2*r&&x<=-18.86+2*r?29.44:0;
 if(edge&&z>edge)v=Math.max(v,edge+.45+Math.hypot(.84*r,.845*r));
 beam([x,h*.33,z],[u,w,v],h*.024,0x8d7060,'bark');
 let tint=tone.clone().multiplyScalar(.56+(w/h-.55)*1.48);
 for(let j=0;j<3;j++)shape(quad,u,w,v,r*1.68,r*1.69,1,tint,'leaf',j==2?-1.12:rand()*.61-.28,a+j*1.06,rand()*.48)
 }
 }
 for(let i=0;i<440;i++){
 let x=rand()*285-119,z=rand()*423-88;
 if(x< -61||x>116&&z<132||z< -48||abs(z-134)<6||abs(x-114)<4)continue;
 if((x>-60&&x<118&&z>-68&&z<160)||(x>-13&&x<60&&z>180)||(x>68&&x<113&&z>203&&z<266)||abs(x+67)<9||x< -54&&z>12&&z<133||abs(x-156)<7&&abs(z-99)<30)continue;
 if(((x-99)/34)**2+((z-302)/43)**2>1)tree(x,z,9+rand()*12)
 }
 for(let [x,z] of [[-17.5,37],[-56,13],[-56,53],[-56,49],[-55,31],[-49,34],[-52,-4],[-28,53],[12,35],[16,38],[-14,46],[6,46],[20,33],[-25.5,38],[10,56],[8,43],[-12,41],[-16,52],[42,35],[49,37],[-28,-19],[-13,-19],[3,-20],[-6,-19],[-11,-23],[5,-26],[14,-22],[9,-19],[21,-20],[37,24],[36,18],[45,22],[37,9]])tree(x,z,10+rand()*7)
 for(let i=0;i<15;i++){
 for(let x of [62,109])tree(x+rand()*3,-21+10.2*i,14+rand()*6)
 if(i<11)for(let x of [76,104])if(x!=104||i<4||i>7)tree(x,-8+i*4.4,9+rand()*8)
 for(let x of [-30,-12,8,22])if(i%2==0)tree(x+rand()*7,61+i*4.4,13+rand()*5)
 }
 for(let j=0;j<13;j++)for(let x of [-45,69,101])tree(x,179+j*9.15,10+rand()*8)
 for(let i=0;i<210;i++){
 let x=rand()*91-40,z=rand()*53-18;if(abs(x)<24&&z>5||abs(z+15)<2||abs(x+34)<3||abs(z+10)<2||abs(x)<32&&z<6&&z>-9)continue;
 if(z<30&&z>-8&&x>-31&&x<23)continue;
 for(let j=0;j<8;j++)shape(quad,x+rand()*.48,.139,z+rand()*.41,.37,.45,1,pick([0x688128,0x82962e,0x536e28]),'leaf',-.17,rand()*PI)
 }
 for(let i=0;i<15;i++)tree(72+rand()*1.7,-30+i*5.1,10+rand()*6);
 for(let [x,z] of [[-43,3],[-38,16],[-50,22],[38,-26],[52,-35],[57,33],[67,51],[96,53]]){
  for(let j=0;j<23;j++){
   let a=j*2.4,r=rand()*4,h=.65+rand()*1.6;
   let u=x+r*cos(a),v=z+r*sin(a);
   shadow(u,-.053,v,2.9,2.9);
   for(let k=0;k<3;k++)shape(quad,u,h*.43,v,h*1.44,h,1,pick([0x537634,0x829c47,0x6a893c]),'leaf',-.33,k*1.05+a)
  }
 }
 outskirts(tree)
}

// Approximate outskirts in palace coordinates (+X west, +Z north).
// Satellite view for land use and roads, county site plan for the farm buildings.
function outskirts(tree){
 const fields=[
  [-47,27,-180,-89,0xb6b46f],[28,91,-180,-89,0x93af60],
  [94,133,-180,-89,0xcac580],[138,184,-180,-37,0x78914c],
  [191,240,-180,-37,0x819849],[250,390,-180,-37,0xd4bb81],
  [168,405,-26,121,0x87a65a],[-228,-96,-177,-104,0xd3be89],
  [-229,-96,-100,-64,0xa7b660],[-152,-76,-57,0,0x869b4e]
 ];
 for(let [a,b,c,d,tint] of fields){
  floor(a,b,c,d,-.055,tint,'grass');
  for(let u=a+2;u<b-1;u+=6.4)
   box(u,-.049,(c+d)/2,1.36,.018,d-c,new T.Color(tint).multiplyScalar(.86),'grass')
 }
 // Orchard rows, windbreaks along field tracks and the wooded eastern edge.
 for(let i=0;i<8;i++)for(let j=0;j<20;j++){
  if(j==10||rand()<.055)continue;
  tree(141+i*5.7+rand()*.45,-171+j*6.6,4.4+rand()*1.7)
 }
 for(let i=0;i<43;i++){
  tree(132+i*6.2,-31+rand()*5,8+rand()*9);
  tree(130+i*6.2,125+rand()*4,7+rand()*8)
 }
 for(let i=0;i<115;i++)tree(-181-rand()*91,-45+rand()*159,12+rand()*12);
 for(let i=0;i<38;i++)tree(-55+rand()*157,-54+rand()*9,12+rand()*10);
 for(let i=0;i<20;i++)tree(-55+rand()*9,-163+i*5,10+rand()*8);
 // Massing only. The heights and roof pitches are estimates.
 for(let [x,z,w,d,h,col] of [
  [-99,18,53,14,5,0x655f59],[-98,59,51,13,5,0x857669],
  [-142,55,12,25,5,0x91857c],[-164,53,15,51,6,0x99715b],
  [-99,146,34,16,6,0x716965],[-134,146,18,13,5,0x927c69],
  [-82,-82,10,22,4,0x964f3c],[-98,-84,11,17,4,0xa0583d],
  [-87,-115,11,25,5,0x995038],[-82,-166,24,10,4,0x874936],
  [4,-133,14,12,4,0x8c7967],[157,-49,21,9,4,0x82766c]
 ]){
  solid(x,h/2,z,w,h,d,0xd1bca0,'wall');
  roof(x,z,w,d,h,Math.min(w,d)*.29,d>w,col);
  box(x,.33,z,w+.14,.71,d+.14,0x95887d,'stone');
  shadow(x,-.054,z,w*1.6,d*1.65)
 }
 zone('Sad','Okolice parku',137,187,-177,-37);
 zone('Ogrodowa','Okolice szkoły',-66,330,-193,-179);
 zone('Zacisze','Okolice szkoły',-160,-60,121,137)
}
