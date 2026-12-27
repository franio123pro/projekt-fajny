const eave=2*F;
// Coordinates estimated in centimetres from the two 1983 drawings. The same outlines
// bound the slabs, curved masonry, collision checks and both plan views.
const metres=points=>points.map(([x,z])=>[x/100,z/100]);
const bayX=1.30;
const bayShoulder=metres([[218,-638],[218,-674],[207,-680],[197,-688],
 [188,-696],[180,-706],[174,-717],[169,-730],[166,-744],[165,-760]]);
const stairShoulder=metres([[264,827],[120,971],[120,978]]);
const portalShoulder=metres([[1148,1735],[1076,1735],[1069,1750],[1058,1764],
 [1045,1777],[1030,1788],[1014,1797],[996,1804],[977,1809],[958,1811]]);
const bayEdge=s=>bayShoulder.map(([x,z])=>[bayX+s*x,z]);
const stairEdge=s=>stairShoulder.map(([x,z])=>[s*x,z]);
const portalEdge=s=>portalShoulder.map(([x,z])=>[x,19.65+s*(19.65-z)]);
const bayOutline=[[-.88,-5.35],...bayEdge(-1),...bayEdge(1).reverse(),[3.48,-5.35]];
const stairOutline=[[-2.64,6.45],...stairEdge(-1),[-1.2,10.27],[1.2,10.27],
 ...stairEdge(1).reverse(),[2.64,6.45]];
const portalOutline=[...portalEdge(-1),...portalEdge(1).reverse()];
const profileEdges=[],cornerSolids=[];
function prism(points,y,h,color,material){
 const path=new T.Shape(points.map(([x,z])=>new T.Vector2(x,-z)));
 const geometry=new T.ExtrudeGeometry(path,{depth:h,bevelEnabled:false});
 shape(geometry,0,y,0,1,1,1,color,material,-PI/2)
}
function corner(edge,inner){
 const polygon=[...edge,...inner.slice().reverse()];
 profileEdges.push(edge);
 const xs=polygon.map(p=>p[0]),zs=polygon.map(p=>p[1]);
 cornerSolids.push({polygon,minX:Math.min(...xs)-.205,maxX:Math.max(...xs)+.205,
  minZ:Math.min(...zs)-.205,maxZ:Math.max(...zs)+.205});
 prism(polygon,0,eave,plaster,'wall');
 // Follow the outside edge only. A second full prism would flicker on the plaster.
 for(let i=1;i<edge.length;i++){
  const [x,z]=edge[i-1],[u,v]=edge[i];
  for(const y of [.23,F,eave])
   box((x+u)/2,y,(z+v)/2,Math.hypot(u-x,v-z)+.025,.19,.12,sill,'stone',0,Math.atan2(z-v,u-x))
 }
}
function cornerCollision(x,z){
 for(const {polygon,minX,maxX,minZ,maxZ} of cornerSolids){
  if(x<minX||x>maxX||z<minZ||z>maxZ)continue;
  let inside=false;
  for(let i=0;i<polygon.length;i++){
   const [u,v]=polygon[i],[a,b]=polygon[(i+1)%polygon.length];
   const dx=a-u,dz=b-v;
   if((v>z)!==(b>z)&&x<u+dx*(z-v)/dz)inside=!inside;
   const t=T.MathUtils.clamp(((x-u)*dx+(z-v)*dz)/(dx*dx+dz*dz),0,1);
   if((x-u-t*dx)**2+(z-v-t*dz)**2<.205**2)return true
  }
  if(inside)return true
 }
 return false
}
// Recess slab edges in the masonry so no faces coincide on the facade.
function insetSlab(outline,cx,cz){
 return outline.map(([x,z])=>[x+(cx-x)*.04,z+(cz-z)*.04])
}
function projections(){
 for(const s of [-1,1]){
  corner(bayEdge(s),[[bayX+s*1.68,-6.38],[bayX+s*1.19,-7.12],[bayX+s*1.19,-7.6]]);
  corner(stairEdge(s),[[s*2.18,8.27],[s*1.2,9.25],[s*1.2,9.78]]);
  corner(portalEdge(s),[[11.48,19.65+s*1.44],[11,19.65+s*1.44],
   [10.26,19.65+s*.92],[9.58,19.65+s*.92]]);
 }
 // Return the outline to the front planes at the window jambs.
 for(const s of [-1,1]){
  profileEdges.push([[bayX+s*1.65,-7.6],[bayX+s*1.19,-7.6]]);
  profileEdges.push([[s*1.2,9.78],[s*1.2,10.27]]);
  profileEdges.push([[9.58,19.65+s*1.44],[9.58,19.65+s*.92]])
 }
 const baySlab=insetSlab(bayOutline,bayX,-5.35);
 const portalSlab=insetSlab(portalOutline,11.48,19.65);
 for(const b of [0,F]){
  prism(baySlab,b-.17,.17,white,'parquet');
  prism(baySlab,b+F-.24,.16,white,'wall');
  prism(portalSlab,b-.17,.17,white,'stone');
  prism(portalSlab,b+F-.24,.16,white,'wall');
  for(const s of [-1,1]){
   wall(1,bayX+s*1.93,-6.38,-5.35,b,windows([b?-6.02:-5.91],b?.62:.87),plaster,F,.5,bayX+s*2.18);
   wall(1,s*2.41,6.45,8.27,b,[],plaster,F,.46,s*2.64)
  }
  wall(0,-7.36,.11,2.49,b,windows([.63,1.89],.94),plaster,F,.48,-7.60);
  wall(0,10.025,-1.2,1.2,b,windows([0],1.96,b?.02:1.55,b?2.45:2.28),plaster,F,.49,10.27);
  wall(1,9.92,18.73,20.57,b,[[19.65,1.57,b?'win':'door']],plaster,F,.68,9.58)
 }
 prism(insetSlab(stairOutline,0,6.45),7.44,.18,0x6a918e,'wall');
 for(const y of [.23,F,eave]){
  box(bayX,y,-7.37,3.32,.19,.59,sill,'stone');
  for(const s of [-1,1])box(bayX+s*1.93,y,-5.86,.59,.19,1.05,sill,'stone')
 }
}
// Ground-floor room and connecting passage on NID plan p. 20.
const towerGround = {
 back:-4.54, front:-1.86, inner:12.74, outer:15.30,
 door:-2.52, width:.86, top:2.55
};
// NID p. 22. Measure the opening and stair footprint against the tower
// outline, whose axes are shared with the ground floor in the model.
const towerFirst = {
 back:-4.59, front:-1.55, inner:12.02, outer:14.97,
 door:-4.04, width:1.04, top:2.55
};
function towerStorey(level, dimensions){
 const {back,front,inner,outer,door,width,top}=dimensions;
 const west=10.885,east=16.015,north=-5.665,south=-.455;
 function masonry(x1,x2,z1,z2,y1=0,y2=F){
  solid((x1+x2)/2,level+(y1+y2)/2,(z1+z2)/2,x2-x1,y2-y1,z2-z1,0xc7b598,'stone');
 }
 if(level){
  const windowWall=(north+back)/2;
  wall(0,windowWall,west,east,level,windows([13.52],1.02,1.08,1.35),plaster,F,back-north,north);
 }else masonry(west,east,north,back);
 masonry(west,east,front,south);
 masonry(outer,east,back,front);
 masonry(west,inner,back,door-width/2);
 masonry(west,inner,door+width/2,front);
 masonry(west,inner,door-width/2,door+width/2,top,F);
 floor(west,east,north,south,level,white,'stone');
 if(!level){
  vault((inner+outer)/2,(back+front)/2,outer-inner,front-back,2.38,.94,cream,1);
  box((inner+outer)/2,3.04,(back+front)/2,.28,.14,.28,ivory,'glow');
  zone('Sklepiona sala wieży','Pałac　/　Parter',west,east,back,front);
  return;
 }
 // Only the stair fragment shown in plan is modeled. It has no destination
 // until the upper landing and floor elevations can be established.
 for(let i=0;i<5;i++){
  const h=(i+1)*.18;
  solid(inner+.37,level+h/2,-3.02+i*.23,.74,h,.23,walnut,'wood');
 }
 for(let i=0;i<3;i++){
  const h=(i+6)*.18;
  solid(inner+.86+i*.23,level+h/2,-1.92,.23,h,.74,walnut,'wood');
 }
 zone('Klatka wieży','Pałac　/　I piętro',west,east,back,front,level);
}
// End-wall openings on NID elevation 26 and photo 48 (card p. 37).
// Their vertical registration with the model's eaves is approximate.
const westEyes=[
 {dx:-2.34,dy:1.40,rx:.47,ry:.31},
 {dx: 2.34,dy:1.40,rx:.47,ry:.31},
 {dx:0,dy:3.66,rx:.47,ry:.31}
];
function westGlazing(){
 for(const {dx,dy,rx,ry} of westEyes){
  const x=attic.centre+dx,y=eave+dy,back=dx?attic.far+.06:29.07;
  function ellipse(ax,ay,z,depth,color,kind,hole=false){
   const outline=new T.Shape();
   outline.absellipse(0,0,ax,ay,0,TAU,false);
   if(hole)cutOvals(outline,[{dx:0,dy:0,rx,ry}]);
   shape(new T.ExtrudeGeometry(outline,{depth,bevelEnabled:false}),x,y,z,1,1,1,color,kind);
  }
  if(dx)ellipse(rx+.04,ry+.04,back,29-back,ivory,'wall',true);
  ellipse(rx+.04,ry+.04,29.07,.09,ivory,'wall',true);
  ellipse(rx+.19,ry+.15,29.41,.08,0xa18e7c,'stone',true);
  ellipse(rx,ry,28.96,.025,0xb4cbd6,'glass');
  for(const u of [-.235,0,.235]){
   const h=2*ry*Math.sqrt(1-(u/rx)**2);
   box(x+u,y,28.97,.043,h,.077,walnut,'wood')
  }
 }
}
function rightRoof(){
 const x=attic.centre,span=10.17,rise=5.65,run=span/2+.36;
 const roofY=u=>eave+rise*(1-abs(u-x)/run);
 const {width,height,sill,hoodWidth}=atticGlazing;
 const sillY=attic.level+sill;
 const glassOffset=run-(sillY-eave-.055)*run/rise;
 const rearOffset=2.57;
 const openings=[];
 for(const {side,z} of atticWindows){
  const front=x+side*glassOffset,rear=x+side*rearOffset;
  const half=hoodWidth/2;
  openings.push({side,x1:Math.min(front,rear),x2:Math.max(front,rear),z1:z-half,z2:z+half});
  // The roof-framing plan shows curved hoods. Across the opening their
  // rise follows an arch, which tapers into the main roof towards the ridge.
  for(let i=0,n=28;i<n;i++){
   const part=(i+.5)/n*2-1;
   const at=z+part*half;
   const cap=roofY(front)+.76*Math.max(0,Math.cos(part*PI/2))**1.8;
   const slope=Math.atan2(roofY(rear)-cap,rear-front);
   box((front+rear)/2,(cap+roofY(rear))/2,at,
    Math.hypot(rear-front,roofY(rear)-cap),.10,hoodWidth/n+.004,slate,'roof',0,0,slope);
   const from=abs(at-z)<width/2?sillY+height:roofY(front)-.08;
   if(cap>from)box(front,(cap+from)/2,at,.105,cap-from,hoodWidth/n+.004,plaster,'wall');
  }
  const cy=sillY+height/2;
  box(front,cy,z,.035,height,width,0xaccfe4,'glass');
  for(const distance of [-width/2,0,width/2])box(front,cy,z+distance,.083,height+.074,.046,walnut,'wood');
  for(const y of [sillY,sillY+height])box(front,y,z,.086,.041,width+.065,walnut,'wood');
  // The reveal is open from the room through both roof skins.
  const inside=x+side*(attic.knee-(sill+.03-attic.low)*(attic.knee-attic.flat)/(attic.high-attic.low));
  const depth=abs(front-inside)+.23;
  box((front+inside)/2,sillY-.036,z,depth,.067,width+.12,ivory,'wall');
  // Pale returns screen the exposed underside of the roof covering.
  const insideTop=x+side*(attic.knee-(sill+height+.05-attic.low)*
    (attic.knee-attic.flat)/(attic.high-attic.low));
  box((front+insideTop)/2,sillY+height+.051,z,abs(front-insideTop)+.045,.055,width+.14,ivory,'wall');
  for(const sign of [-1,1])
   box((front+insideTop)/2,sillY+height/2,z+sign*(width/2+.033),abs(front-insideTop),
       height+.10,.041,ivory,'wall');
 }
 roof(x,15.4,span,27.2,eave,rise,true,slate,openings,westEyes);
 westGlazing();
}
function palaceShell(){
 projections();
 // NID 1983, p. 20. Wall axes offset 0.14 m from dimensioned faces.
 for(let b of [0,F]){
 wall(0,6.45,-19,-2.62,b,[...windows([-17.25,-14.5,-9.6,-6.8]),b?[-4.32,1.5,'win']:[-4.32,2.02,'gate']]);
 wall(0,6.45,2.62,11.48,b,[...windows([4.3,7.1,9.55])]);
 wall(0,-5.35,-29.84,-.88,b,[...windows(b?[-27.8,-23.9,-19.95,-17.5,-14,-12.23,-9,-6.1]:[-27.8,-23.9,-19.95,-17.5,-14,-12.23,-9]),...(b?windows([-3.61]):[[-3.61,1.98,'win',.12,2.77]])]);
 wall(0,-5.35,3.48,11,b,windows([5.85,9]));
 wall(1,-29.84,-5.35,29.3,b,windows(b?[-2.2,2,5.1,8.7,12.7,16,19.5,23.1,26.4]:[2,5.1,8.7,12.7,16,19.5,23.1,26.4]));
 wall(1,-19,6.4,29.3,b,[...windows([9,13,16.2,21.9,26.7]),b?[19,1.35,'win']:[19,1.6]]);
 wall(0,29.3,-29.84,-19,b,windows([-27,-23]));
 // First-floor window axes estimated from the adaptation plan. On the
 // landing a single window lights the turning stair.
 wall(1,21.65,1.8,29,b,b?[...windows([4,8.3]),[14.74,1.07,'win',.98,1.43],
  [19.65,1.08,'win',.91,1.55],[24.58,.98,'win',1.11,1.32]]:windows([4,8.3,12,16,20,24,27]));
 wall(0,1.8,11,21.65,b,windows([14.6,18.8]));
 wall(1,11.48,6.4,17.35,b,b?[[8.7,1,'win',.98,1.37],[13.93,1.07,'win',.98,1.37]]:
  [...windows([13.4,16.4]),[9.5,1.55]]);
 wall(1,11.48,21.95,29,b,b?windows([25.06],1,1.03,1.36):windows([23.2,26.6]));
 wall(0,29,11.48,21.65,b,b?[[14.67,.99,'win',1.08,1.27],[18.84,1,'win',1.06,1.27]]:windows([14,19.25]));
 const tower=b?towerFirst:towerGround;
 wall(1,11,-5.34,1.85,b,[[tower.door,tower.width]]);
 for(let s of [-1,1])for(let i=0;i<8;i++){
  for(let z of [6.67,8.15])box(s*2.58,b+.25+i*.49,z,.27,.3,.28,i%2?white:burg,'wall')
 }
 }
 for(let z of [1.55,2.93,3.84,6.33])box(0,z,9.99,1.96,.09,.08,brass);
 for(let x of [-.97,-.32,.32,.97])box(x,3.94,9.96,.09,4.84,.12,walnut,'wood');
 for(let x of [-.65,0,.65]){
  chain(t=>[x+.29*cos(t*PI),5.66+.6*sin(t*PI),9.91],15,.045,0x098897);
  for(let s of [-1,1])box(x+s*.27,3.73,9.91,.026,4.13,.032,0xf3b932)
 }
 for(let y of [.23,F,eave]){
 let c=y==.23?0xc1ac91:0xbdb7aa;
 for(let [x,z,w,d] of [[-24.42,29.3,11.28,.42],[16.565,29,10.57,.41],[-10.8,6.45,16.35,.49],[7.05,6.45,8.86,.49],[-29.84,12,.48,34.9],[-19,18,.48,22.8],[11.48,17.75,.48,22.58],[21.65,15.4,.48,27.46],[-15.36,-5.35,28.96,.48],[7.24,-5.35,7.52,.48]]){
 if(y<F&&z==6.45&&x<0)continue;
 if(y<F&&d>21&&(x==11.48||x==-19))continue;
 box(x,y,z,w,.19,d,c,'stone');
 if(y>1)box(x,y-.145,z,w+.055,.087,d+.055,sill,'stone')
 }}
 roof(-9.18,.55,41.32,11.8,eave,6.05);roof(-24.42,11.975,10.84,34.65,eave,5.8,true);rightRoof();
 // Garden bay, NID p. 27. The octagonal cap meets the main roof.
 onion(bayX,-6.02,eave,2.39,5.04);
 for(let x of [.63,1.89])for(let b of [0,F])
  chain(t=>[x+.53*cos(PI*t),b+2.91+.32*sin(PI*t),-7.65],18,.1,ivory,'stone');
 gable(-24.42,29.46,eave,5.56);gable(attic.centre,29.16,eave,5.23,westEyes);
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
 box(0,7.57,10.26,2.65,.26,.34,sill,'stone');
 crown(0,6.4,10.43,2.45);
 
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
 towerStorey(0,towerGround);
 towerStorey(F,towerFirst);
 solid(13.45,(26.4+2*F)/2,-3.06,5.13,26.4-2*F,5.21,0xc7b598,'stone');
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
 // Stone base under the recessed window, beyond the circular treads.
 prism([[-2.18,8.27],[-1.2,9.25],[-1.2,9.78],[1.2,9.78],[1.2,9.25],[2.18,8.27]],0,1.55,ivory,'stone');
 for(let x of [-.76,0,.76])plant(x,1.55,9.48,.42)
}
function plan(){
 floor(-29.84,11,-5.4,6.5,0);
 floor(-6.31,4.79,.95,6.5,.008,white,'checker');floor(-5.15,-2,-5.35,1,.009,white,'checker');
 floor(-29.84,11,-5.4,3,F);floor(-29.84,-2.53,3,6.56,F);floor(2.53,11,3,6.56,F);
 for(let b of [0,F]){
 wall(1,-19,-5.38,6.39,b,[[-2.8],[3.46]]);
 wall(1,-11.25,-5.38,6.39,b,[[-2.9],[3.44]]);
 wall(0,-.45,-29.84,-11.25,b,b?[]:[[-21.08]]);
 wall(0,1,-11.25,11,b,b?[[1.65,1.66],[-8],[9.1]]:[[-3.77,1.94],[6.3],[-8.23]]);
 wall(1,11,1.88,6.46,b,[[4.05]]);
 if(b)ceiling(-9.42,.63,40.84,11.89,b+F-.05,false);else{ceiling(-9.42,-1.2,40.84,8.35,F-.21,false);ceiling(-16.21,4.76,27.26,3.54,F-.21,false);ceiling(6.78,4.76,8.44,3.54,F-.21,false)}
 floor(11,11.48,1.8,6.45,b);
 ceiling(11.24,4.125,.48,4.65,b+F-.24,false);
 if(!b){
  floor(-29.84,-19,6.48,29.32,0);
  floor(11.48,21.65,1.8,29,0);
  splitSlab(-29.84,-19,6.48,29.32,-25.85,-21.55,18.05,21.39,F,true);
  rightLandingSlabs(true);
 }else{
  splitSlab(-29.84,-19,6.48,29.32,-25.85,-21.55,18.05,21.39,F);
  ceiling(-24.42,17.9,10.84,22.84,2*F-.24,false);
  rightLandingSlabs(false);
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
