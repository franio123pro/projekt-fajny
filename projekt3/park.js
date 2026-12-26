function park(){
 floor(-860,845,-865,920,-.068,0xc3d480,'grass');
 // Paved approaches and estate lanes
 for(let [x,z,w,d] of [[-4,19,30.1,25.15],[-1,33,66,4],[32.5,35,3.8,27],[38,51,6,6],[38,62,7,31],[0,44.5,6.5,22],[-22,46,5.5,25],[-38,77,5.2,89],[0,134.5,122,8.5],[58,71,4,130],[114,73,4,217],[53,57,31,3],[67,10,24,3],[49,-15,130,3.2],[-34,-10,4,91],[2,-10,72,3.3],[63,174,4.8,116],[75,214,31,4],[88,218,5,14],[1,190,5,66],[39,204,81,4],[54,99,10,3],[34,99,7,3],[33,76,3,47],[25,71,16,3]]){
 floor(x-w/2,x+w/2,z-d/2,z+d/2,-.024,w==30.1?0xe4e8eb:0xf5ebd6,w>20&&d>20||z==33?'cob':'sand')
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
  for(let i=0;i<3100;i++){
   let a=rand()*TAU,r=rand()**.59*242;
   let x=256+cos(a)*r,y=256+sin(a)*r*.9;
   g.fillStyle='hsl(54, '+(7+rand()*19)+'%, '+(47+rand()*43-y*.046)+'%)';g.beginPath();g.ellipse(x,y,6+rand()*11,3.3+rand()*5,rand()*PI,0,TAU);g.fill()
  }});
 mat('leaf',leaves,0,{side:T.DoubleSide,alphaTest:.49});
 function tree(x,z,h=10){
 let r=h*.34,tone=pick([0x667938,0x5c772c,0x7d8c34,0x49622b,0x8c852e,0xa27b26,0x486434]);
 rod(x,h*.36,z,h*.058,h*.73,0x927c68,'bark');shadow(x,-.048,z,r*3.3,r*3.3);hit(x,z,.49,.49);
 for(let i=0;i<8;i++){
 let a=i*2.394,r2=rand()*.65*r+.13*r,u=x+cos(a)*r2,v=z+sin(a)*r2,w=h*(.55+rand()*.4);
 beam([x,h*.33,z],[u,w,v],h*.024,0x8d7060,'bark');
 for(let j=0;j<3;j++)shape(quad,u,w,v,r*1.52,r*1.59,1,tone,'leaf',j==2?-1.12:rand()*.61-.28,a+j*1.06,rand()*.48)
 }
 }
 for(let i=0;i<440;i++){
 let x=rand()*285-119,z=rand()*423-88;
 if((x>-60&&x<118&&z>-68&&z<160)||(x>-13&&x<60&&z>180)||(x>68&&x<113&&z>203&&z<266)||abs(x+67)<9||x< -54&&z>12&&z<133||abs(x-156)<7&&abs(z-99)<30)continue;
 if(((x-99)/34)**2+((z-302)/43)**2>1)tree(x,z,9+rand()*12)
 }
 for(let [x,z] of [[-17.5,37],[-59,13],[-58,53],[-56,49],[-58,31],[-49,34],[-52,-4],[-28,53],[12,35],[16,38],[-14,46],[5,46],[20,33],[-23,38],[10,56],[8,43],[-12,41],[-16,52],[42,35],[49,37],[-28,-16],[-13,-19],[3,-17],[-6,-15],[-11,-23],[5,-26],[14,-22],[9,-14],[21,-16],[34,24],[33,18],[45,22],[37,9]])tree(x,z,10+rand()*7)
 for(let i=0;i<15;i++){
 for(let x of [62,109])tree(x+rand()*3,-21+10.2*i,14+rand()*6)
 if(i<11)for(let x of [76,104])if(x!=104||i<4||i>7)tree(x,-8+i*4.4,9+rand()*8)
 for(let x of [-30,-12,8,22])if(i%2==0)tree(x+rand()*7,61+i*4.4,13+rand()*5)
 }
 for(let j=0;j<13;j++)for(let x of [-45,69,101])tree(x,179+j*9.15,10+rand()*8)
 for(let i=0;i<210;i++){
 let x=rand()*91-40,z=rand()*53-18;if(abs(x)<22&&z>5)continue;
 if(z<30&&z>-8&&x>-31&&x<23)continue;
 for(let j=0;j<8;j++)shape(quad,x+rand()*.48,.139,z+rand()*.41,.37,.45,1,pick([0x688128,0x82962e,0x536e28]),'leaf',-.17,rand()*PI)
 }
}
