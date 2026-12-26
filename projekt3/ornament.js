function ornaments(){
 ceilingReliefs();
 // Hall and tile corridor
 for(let s of [-1,1]){
 let a=s<0?-5.18:-2.03;
 for(let j=0;j<3;j++)strip(1,a-s*.22,-2.18,3.5+j*.05,6.1,.048,.078,j==0?brass:white);
 for(let z of [-4.18,-.34]){let x=a-s*.245;strip(1,x,z,1.19,.52,.049,.26,walnut,'oak');ball(x-s*.026,1.04,z,.2,.3,.16,brass)}
 }
 // Tiled fireplace cornice and stone apron
 for(let y of [.09,1.29,1.41,3.14])box(-17.88,y,.74,1.86,.11,.44,ivory,'marble',0,.785)
 for(let s of [-1,1])box(-17.89+s*.46,.74,.71-s*.46,.13,1.19,.16,white,'stone',0,.785)
 for(let i=0;i<8;i++)rod(-18.05+i*.1,.225,.97-i*.1,.02,.44,ink)
 // Plaster rosettes at the coves
 for(let x of [-17.96,-12.24])for(let z of [.63,5.39]){
 for(let j=0;j<10;j++){let t=j*PI/5;
 ball(x+cos(t)*.18,3.445,z+.18*sin(t),.27,.1,.082,ivory,'wall',0,-t)}
 ring(x,3.45,z,.34,.026,cream,true)
 }
 // Carved lion, curled mane and horn at the turn
 const pale=0xfff8e7;
 sculptLion();
  for(let j=0;j<5;j++)chain(t=>[(2.4-j*.155)*cos(t*PI),7.394,6.68+(2.31-j*.155)*sin(t*PI)],30,.063,j==1?brass:ivory);
 for(let i=0;i<11;i++){let t=i*PI/10;
 beam([0,7.39,6.68],[2.25*cos(t),7.39,6.68+2.25*sin(t)],.041,ivory)}
 // Panelling around the stair glazing
 for(let i=0;i<3;i++){
 let x=(i-1)*1.18;
 for(let s of [-1,1]){
 for(let j=0;j<5;j++)ball(x+s*(.17+.067*j),6.17-.076*j,9.041,.072,.135,.021,0x176c72,'plain',0,0,s*.61)
 }
 }
 // Villa scroll gable
 let outline=new T.Shape();
 outline.moveTo(-2.95,0);outline.bezierCurveTo(-3,2,-1.45,.64,-1.27,2.34);outline.lineTo(-.93,2.36);outline.bezierCurveTo(-.76,3.1,.76,3.1,.93,2.36);outline.lineTo(1.27,2.34);outline.bezierCurveTo(1.45,.64,3,2,2.95,0);outline.closePath();
 shape(new T.ExtrudeGeometry(outline,{depth:.38,bevelEnabled:false}),34.98,7.56,50,1,1,1,cream,'wall',0,PI/2);
 box(35.19,7.6,50,.51,.17,6.1,ivory,'stone');
 ball(35.39,9.36,50,.089,.51,.67,ink);
 for(let s of [-1,1]){
 for(let j=0;j<16;j++)box(35, .29+j*.47,50+s*2.15,.42,.23,.52,j%2==0?white:0xbda381,'stone')
 for(let j of [1.32,2.79]){let y=j==1.32?9.96:8.45;rod(35.24,y,50+s*j,.101,.86,sill);ball(35.24,y+.38,50+s*j,.26,.34,.26,white)}
 chain(t=>[35.42,7.99+1.79*t+.25*sin(t*TAU),50+s*(2.85-1.6*t)],17,.107,sill,'stone')
 }
 for(let z of [40.8,44,47.26,53.51,57.8]){
 for(let y of [.76,4.61])box(35.06,y,z,.35,.15,2.02,white,'stone')
 }
 // Upper trim and portraits
 for(let x of [-3.46,5.75])for(let i=0;i<5;i++)for(let j=0;j<3;j++){
 let n=(x<0?0:15)+(2-j)*5+i;
 let k='portrait'+n;
 if(!tex[k])continue;
 mat(k,tex[k]);shape(quad,x+(i-2)*.49,F+1.46+j*.689,-5.015,.395,.544,1,0xf6dcc6,k)
 }
 // Dining room furnishings and ceiling beams
 for(let z of [73,77.2,81.4]){
 box(44,3.54,z,13.3,.51,.43,ivory,'wall');
 rod(42.97,3.25,z,.55,.18,sill,'stone')
 }
 for(let x of [38.74,41.37,46.6,49.34]){
 box(x,2.15,68.74,1.61,1.25,.1,walnut,'wood');box(x,2.15,68.81,1.39,1.04,.061,ivory);
 box(x,2.1,68.851,1.22,.81,.032,0x657973,'grass')
 }
 for(let x of [-14.45,-7.62,5.52]){
 box(x,8.94,6.582,1.55,1.63,.085,0x283039);
 box(x,8.94,6.64,.073,1.63,.095,walnut,'wood');box(x,9.17,6.64,1.54,.064,.086,walnut,'wood')
 }
}
const hinges=[];
function gates(){
 for(let side of [-1,1]){
 const root=new T.Group();root.position.set(-4.32+side*.97,0,6.44);sc.add(root);
 let m=new T.InstancedMesh(boxGeo,new T.MeshLambertMaterial(),32),i=0;
 function add(x,y,z,w,h,d,c,rot=0){
 tmp.position.set(-side*x,y,z);tmp.rotation.set(0,0,rot);tmp.scale.set(w,h,d);tmp.updateMatrix();
 m.setMatrixAt(i,tmp.matrix);m.setColorAt(i++,new T.Color(c))
 }
 add(.48,.53,0,.96,1.04,.11,0x462614);
 for(let u of [.056,.9])add(u,1.57,0,.108,3.13,.125,0x4b2c19)
 for(let v of [.14,.91,2.97,3.16])add(.48,v,0,.95,.092,.146,0x653d25);
 for(let u of [.16,.32,.48,.64,.8])add(u,1.99,0,.026,1.99,.032,0x241d19);
 for(let j=0;j<4;j++)for(let s of [-1,1])for(let a of [-1,1])add(.48+a*.15,1.26+j*.43+s*.103,0,.03,.365,.037,0x352924,side*s*a*.97);
 add(.84,1.12,.13,.057,.414,.068,brass);m.count=i;m.receiveShadow=true;root.add(m);hinges.push(root)
 }}
let gateAngle=0,manual=false;
function gateDistance(){return Math.hypot(x+4.32,z-6.46)}
function swing(dt){
 const near=!air&&y<1&&gateDistance()<3.35;
 if(gateDistance()>6)manual=false;
 const target=(near||manual)?1.54:0;
 if(abs(gateAngle-target)>.0001){
 gateAngle=dt>.3?target:T.MathUtils.damp(gateAngle,target,9,dt);
 for(let i=0;i<2;i++)hinges[i].rotation.y=gateAngle*(1-i*2);
 signal=true
 }}
function parkDetails(){
 // The pond and remnants on the island are schematic.
 const water=new T.MeshPhongMaterial({color:0x536e64,envMap:tex.sky,reflectivity:.5,shininess:62});
 mats.pond=water;
 const basin=new T.CylinderGeometry(.5,.5,1,51);
 shape(basin,99,-.066,302,61,.118,89,0x93af92,'pond',0,-.55);
 shape(basin,104,.09,309,27,.37,32,0xcac995,'grass');
 for(let i=0;i<36;i++){
 let x=103+9*cos(i*TAU/36),z=307+8*sin(i*TAU/36);
 if(i>10&&i<15)continue;
 let h=.53+rand()*1.34;
 box(x,h/2,z,1.98,h,.84,0x9e836f,'brick',0,-i*TAU/36+PI/2)
 }
 for(let i=0;i<190;i++){
 let x=99+28*cos(i*.038),z=302+35*sin(i*.038);
 for(let j=0;j<3;j++)beam([x,-.06,z],[x+rand()*.28,.43+rand()*.67,z+rand()*.28],.022,pick([0x897e3e,0x64752d,0x686933]))
 }
 for(let i=0;i<42;i++){
 let a=i*TAU/42;
 hit(99+30*cos(a)*cos(.55)-44*sin(a)*sin(.55),302+30*cos(a)*sin(.55)+44*sin(a)*cos(.55),6,7)
 }
 // West wing doorway and faceted roof
 for(let z of [18.36,20.91]){
 box(10.91,3.83,z,.98,7.56,.36,plaster,'wall');
 for(let y of [.23,2.77,3.34,3.81,6.45,7.58])box(10.84,y,z,1.04,.21,.56,sill,'stone')
 }
 for(let y of [2.78,6.52])chain(t=>[10.39,y+.59*sin(PI*t),19.635+1.26*cos(PI*t)],18,.17,sill,'stone');
 box(10.94,3.54,19.65,1.22,.71,2.93,white,'stone');box(10.94,7.4,19.65,1.22,.97,2.93,plaster,'wall');
 for(let y of [3.83,7.72])box(10.97,y,19.65,1.46,.17,3.47,ivory,'stone');
 onion(11.35,19.65,7.78,2.04,4.35);
 for(let z of [18.9,19.65,20.4])box(10.54,5.27,z,.115,2.57,.108,walnut,'wood');
 box(10.54,5.36,19.65,.051,2.41,2.17,blue,'glass');
 // clipped evergreen beds along side elevations
 for(let u of [-31.17,22.88]){
 for(let j=0;j<6;j++){
 let z=1.62+j*4.68;
 box(u,.29,z,.99,.67,4.52,0x586637,'grass')
 }}
 // Additional brickwork on the tower
 for(let j=-3;j<=3;j++)for(let s of [-1,1]){
 let a=13.45+s*2.85,z=-3.06+j*.81;
 if(j%2==0)box(a,27.68,z,.06,1.51,.27,0x734333,'brick')
 box(13.45+j*.815,31.31,-3.06+s*2.76,.42,.29,.27,0x825c48,'brick')
 }
}

// Stylised plaster outlines from the ceiling drawings, NID pp. 23, 25, 29–30.
function ceilingReliefs(){
 function frame(x,z,y,w,d,lobes,amount){
  for(let offset of [0,.094]){
   chain(t=>{
    let a=t*TAU,r=1+amount*cos(lobes*a);
    return [x+(w-offset)*cos(a)*r,y,z+(d-offset)*sin(a)*r]
   },96,.047,offset?ivory:0xdec9a7)
  }
 }
 // Reading room, former office and bay.
 frame(-24.42,-2.9,3.51,2.44,.85,4,.17);
 frame(1.34,-2.12,3.54,2.22,2.05,4,.12);
 frame(1.05,-6.54,3.72,1.66,.92,4,.055);
 // The salon has paired scrolls framing the central ornament.
 for(let s of [-1,1]){
  frame(1.2+s*2.52,-2.16,7.44,2.36,1.83,4,.054);
  for(let side of [-1,1])for(let q of [-1,1]){
   const x=1.2+s*2.52+q*1.83,z=-2.16+side*1.45;
   chain(t=>[x+q*.5*(1-t)*cos(t*TAU),7.405,z+side*.4*(1-t)*sin(t*TAU)],25,.052,ivory);
   for(let j=0;j<5;j++)ball(x+q*.22*cos(j*.58),7.39,z+side*.21*sin(j*.58),.21,.08,.092,cream,'wall',0,-q*side*j*.58)
  }
 }
 frame(1.05,-6.54,7.57,1.47,.94,4,.1);
 frame(-15.13,3,F+3.51,1.12,.54,4,.09);
 frame(-26.565,25.8,F+3.51,2.05,2.24,8,.13)
}
