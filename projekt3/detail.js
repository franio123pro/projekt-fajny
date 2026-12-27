const F=3.85, villaFloor=3.85;
function tileSet(kind){
 let N=16,L=128;
 return drawTex(N*L,(g,W)=>{
 for(let j=0;j<N;j++)for(let i=0;i<N;i++){
 g.save();g.translate(i*L,j*L);g.scale(.8,.8);g.fillStyle='#a1a39c';g.fillRect(0,0,160,160);
 let ceramic=pick(['#f8f2e6','#f1f1ea','#e8f1f4','#fff9ec','#eef0ec']),glaze=g.createRadialGradient(87,79,34,81,79,118);
 glaze.addColorStop(0,ceramic);glaze.addColorStop(.83,'#d7e0e0');glaze.addColorStop(1,'#c8d6d6');g.fillStyle=glaze;g.fillRect(1,1,158,158);
 const ink=pick(['#184360','#1d5470','#295c73','#305e72','#214967']);
 function line(p,w=1.6,fill=false){g.beginPath();for(let [x,y] of p)g.lineTo(x,y);g.lineWidth=w;g.strokeStyle=g.fillStyle=ink;if(fill)g.fill();g.stroke()}
 function circle(x,y,r,w=1.5){g.strokeStyle=ink;g.lineWidth=w;g.beginPath();g.arc(x,y,r,0,TAU);g.stroke()}
 function whirl(x,y){for(let q of [-1,1]){g.save();g.translate(x,y);g.scale(q,1);g.beginPath();g.moveTo(0,0);g.bezierCurveTo(0,18,19,10,9,5);g.bezierCurveTo(4,4,5,11,9,9);g.strokeStyle=ink;g.lineWidth=2;g.stroke();g.restore()}}
 for(let k=0;k<4;k++){
 g.translate(160,0);g.rotate(PI/2);g.save();g.rotate(-PI/4);whirl(0,9);line([[0,3],[0,26],[4,32],[0,38],[-4,32],[0,26]],1,true);g.restore()
 if(kind==1){for(let a=1;a<6;a++)circle(0,0,3*a);for(let a=.1;a<1.6;a+=.25)circle(21*cos(a),21*sin(a),4,2)}
 }
 const framed=kind!=2||(j%8!=0&&[1,2,7,8,9,13,14].includes(i));
 if(kind==2&&framed){g.translate(17.5,17.5);g.scale(.78,.78)}
 if(kind==1){for(let u of [4,8])line([[35,u],[125,u],[160-u,35],[160-u,125],[125,160-u],[35,160-u],[u,125],[u,35],[35,u]])}
 else if(framed){circle(80,80,74);circle(80,80,71,1)}
 g.beginPath();if(framed)g.arc(80,80,70,0,TAU);else g.rect(2,2,156,156);g.clip();
 let h=89+rand()*19;
 if(kind==1){for(let j of [16,20,24]){g.globalAlpha=.27;line([[28,j],[129,j]],1.2)}}
 g.globalAlpha=1;
 
 for(let a=0;a<6;a++){let x=rand()*155,y=rand()*40+20;g.globalAlpha=.37;for(let b=0;b<4;b++)line([[x+rand()*8,y+b*2],[x+rand()*22+13,y+b*2+rand()*2]],1.8)}
 g.globalAlpha=1;line([[0,h],[50,h-1],[100,h+1],[160,h]],2);
 for(let a=0;a<60;a++){let x=rand()*160,y=h+rand()*50;g.globalAlpha=.25+rand()*.6;line([[x,y],[x+rand()*19,y+rand()*1.5]],.6+rand()*1.6)}
 g.globalAlpha=1;
 let vista=(i+3*j+kind)%6;
 for(let a=0;a<(vista==1?1:4);a++){
 let x=rand()*149,H=rand()*29+6,b=rand()*12+8;
 if(rand()<.4){
 line([[x,h],[x+2,h-H-8]],2.6);
 for(let m=0;m<14;m++){g.globalAlpha=.55;circle(x+rand()*12-5,h-H+rand()*14-10,rand()*3,2.1)}
 g.globalAlpha=1
 }else{
 line([[x,h],[x,h-H],[x+b,h-H],[x+b,h]],1.7);
 line([[x-3,h-H],[x+b*.48,h-H-rand()*12-4],[x+b+3,h-H]],1,true);
 for(let t=3;t<H;t+=6)line([[x+2,h-t],[x+2,h-t-3]],2)
 }}
 if(vista==2||vista==4){
 let x=rand()*60+31,t=h-46-rand()*14;
 line([[x,h],[x,t],[x+14,t],[x+14,h]],2);
 line([[x-3,t],[x+7,t-24],[x+17,t]],1.6,true);
 for(let j=0;j<7;j++){line([[x+2,h-j*6],[x+5,h-j*6-1]],2);line([[x+10,h-j*6],[x+13,h-j*6]],1.25)}
 for(let j=0;j<11;j++){g.globalAlpha=.31;line([[x+rand()*3,h+8+j*2],[x+16-rand()*8,h+8+j*2]],2)}
 g.globalAlpha=1
 }
 if(vista==1){
 let X=49+rand()*44,Y=h+5;
 line([[X-28,Y-2],[X-17,Y+5],[X+21,Y+5],[X+28,Y-3]],2,true);
 for(let s of [-1,1]){
 let a=X+s*11,t=Y-46-rand()*20;
 line([[a,Y],[a,t-10],[a+s*13,t-7],[a,t-4]],2.2);
 for(let j=0;j<5;j++)line([[a,t+j*3],[a+18*s-j*s,Y-10-j*2],[a,Y-7]],1.64);
 for(let j=0;j<9;j++){g.globalAlpha=.62;line([[a-13,Y+8+j*2],[a+8+rand()*14,Y+8+j*2]],1.4)}
 g.globalAlpha=1
 }
 }else if(vista==3){
 let X=48+rand()*53;
 line([[X-48,h+4],[X-19,h-3],[X+18,h-4],[X+48,h+5]],3.71);
 for(let a=-2;a<3;a++){
 let x=X+a*11,y=h-10-rand()*30;
 line([[x,h],[x+1,y]],2.7);
 for(let m=0;m<13;m++){g.globalAlpha=.7;circle(x+rand()*14-7,y+rand()*15-10,rand()*3.5,2.1)}
 g.globalAlpha=1
 }
 }else if(rand()<.64){let x=rand()*72+43,y=h+rand()*13+4,r=rand()*30+29;
 line([[x-24,y-6],[x+18,y-5],[x+11,y],[x-14,y]],2,true);line([[x,y],[x,y-r]],2);
 line([[x-3,y-r+8],[x-19,y-11],[x-4,y-10]],1.3,true);line([[x+3,y-r+9],[x+17,y-14],[x+3,y-10],[x+3,y-r+9]],2)
 }else{let x=50+rand()*48;line([[x,h],[x,h-59]],3);for(let k=0;k<4;k++){let a=PI*.18+k*PI/2;line([[x,h-46],[x+26*cos(a),h-46+26*sin(a)]],3.7)}}
 for(let m=0;m<540;m++){g.globalAlpha=rand()*.19;g.fillStyle=ink;g.fillRect(rand()*160,rand()*160,1.3,1.4)}
 g.restore()
 }})
}
// Fit a whole number of tiles to each surface. Separate offsets avoid
// identical designs at corresponding heights on the opposite walls.
for(let i=0;i<3;i++){
 const key='tile'+i;
 mat(key,tileSet(i));
 let m=mats[key];
 m.onBeforeCompile=shader=>{
 shader.vertexShader=shader.vertexShader.replace('#include <uv_vertex>',`#include <uv_vertex>
 vec3 dims=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));
 vec2 face = abs(normal.x)>.7?dims.zy:(abs(normal.y)>.7?dims.xz:dims.xy);
 vec3 centre = instanceMatrix[3].xyz;
 vec2 offs = floor(vec2(centre.x*47.+centre.z*13.+centre.y*7.,centre.x*57.-centre.z*23.));
 vMapUv=(uv*max(vec2(1.),floor(face/.142+.5))+mod(offs,16.))/16.;`);
 shader.fragmentShader=shader.fragmentShader.replace('#include <normal_fragment_begin>',`#include <normal_fragment_begin>
 vec2 local=fract(vMapUv*16.);
 float ridge=smoothstep(.435,.499,max(abs(local.x-.5),abs(local.y-.5)));
 normal=normalize(normal+vec3((local-.5)*(.02+ridge*.27),0.));`);
 shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`vec3 eyeDir=normalize(vViewPosition);
 float glint=pow(max(0.,dot(normal,normalize(eyeDir+vec3(-.2,.36,.78)))),25.);
 outgoingLight=outgoingLight*vec3(.994,1.055,1.115)+(.042*glint+.011)*(1.-ridge);
 #include <opaque_fragment>`)
 };
 m.customProgramCacheKey=()=>key
}
mat('checker',drawTex(512,(g,w)=>{g.fillStyle='#ede8d9';g.fillRect(0,0,w,w);g.fillStyle='#474744';for(let x of [0,256,512])for(let y of [0,256,512]){g.beginPath();for(let a=0;a<4;a++)g.lineTo(x+128*cos(a*PI/2),y+128*sin(a*PI/2));g.fill()}for(let j=0;j<8000;j++){g.fillStyle='rgba(114,104,89,.1)';g.fillRect(rand()*512,rand()*512,4,3)}}),1.42)
function strip(side,pos,u,y,len,h,d,c,k,block=false){
 let a=side?[pos,y,u,d,h,len]:[u,y,pos,len,h,d];(block?solid:box)(...a,c,k)
}
// Walls are specified by their transverse coordinate, endpoints and openings.
const layoutWalls=[],palaceDoors=[];
function wall(side,pos,a,b,y=0,open=[],color=plaster,height=F,th=.28,planPos=pos){
 if(side?pos>=-29.84&&pos<=21.65&&a>=-8&&b<=29.4:pos>=-8&&pos<=29.4&&a>=-29.84&&b<=21.65){
 let f=a;
 for(let [center,w=1.46,kind] of [...open].sort((a,b)=>a[0]-b[0])){
 layoutWalls.push([y,side,planPos,f,center-w/2,false]);f=center+w/2;
 if(kind=='win')layoutWalls.push([y,side,planPos,center-w/2,f,true]);
 else palaceDoors.push({level:y,side,pos,center,w,kind:kind||'door'})
 }
 layoutWalls.push([y,side,planPos,f,b,false])
 }
 let last=a;
 function part(s,e,base,H){if(e-s>.004&&H>0)strip(side,pos,(s+e)/2,y+base+H/2,e-s,H,th,color,'wall',true)}
 for(let [u,w=1.46,type='door',bot=.88,H=2.01] of open.sort((a,b)=>a[0]-b[0])){
 let start=u-w/2,end=u+w/2;
 part(last,start,0,height);last=end;
 let z=type=='win'?bot:0,h=type=='win'?H:type=='gate'?3.26:type=='wide'?height-.2:type=='lowdoor'||type=='metaldoor'?H:2.64;
 part(start,end,0,z);part(start,end,z+h,height-h-z);
 if(type=='metaldoor'){
  for(const sign of [-1,1])strip(side,pos,u+sign*w/2,y+h/2,.045,h,th+.045,greyColor);
  strip(side,pos,u,y+h+.03,w+.09,.065,th+.065,greyColor);
  continue
 }
 if(type=='wide')continue
 let is=type=='win',f=is?walnut:0x98633e,k='wood',dep=th+.085;
 let B=(u,v,W,H,D,c=f,m=k,p=pos)=>strip(side,p,u,y+v,W,H,D,c,m)
 for(let s of [-1,1]){
 B(u+s*w/2,z+h/2,.095,h+.09,dep);
 if(!is)B(u+s*(w/2+.065),h/2,.065,h+.24,dep+.025,sill,'stone')
 }
 B(u,z+h,w+.16,.12,dep);
 if(is){
 B(u,z+h*.5,w,h,.018,0xaed1df,'glass');
 B(u,z,w+.32,.105,dep+.23,white,'stone');
 B(u,z+h*.7,w,.055,dep*.6);
 B(u,z+h*.5,.063,h,dep*.65);
 if(w>1.85)for(let s of [-1,1])B(u+s*w*.25,z+h/2,.04,h,dep*.52)
 for(let s of [-1,1])B(u+s*(w/2+.085),z+h/2,.086,h+.14,dep-.02,white,'wall');
 B(u,z+h+.1,w+.3,.09,dep+.02,white,'stone')
 }else{B(u,h+.11,w+.37,.1,dep+.1,walnut,'oak');B(u,.013,w,.026,dep,brass,'stone')}
 }
 part(last,b,0,height)
}
function windows(a,w=1.42,b=.87,h=2.02){return a.map(u=>[u,w,'win',b,h])}
function panels(side,p,a,b,y,h=1.1,tone=0xca905d){
 let n=Math.max(1,Math.round((b-a)/1.12)),w=(b-a)/n;
 let B=(u,v,l,H,d,c=tone)=>strip(side,p,u,y+v,l,H,d,c,'wood')
 B((a+b)/2,h/2,b-a,h,.075);
 for(let j=0;j<n;j++){
 let u=a+(j+.5)*w;B(u,h*.49,w-.09,h-.24,.095,0x855634);B(u,h*.49,w-.18,h-.33,.12,tone);
 if(h>2)B(u,h*.29,w-.18,.06,.15,0x996c49)
 }
 for(let v of [.08,h-.08,h])B((a+b)/2,v,b-a,.075,.17)
}
// Split only the affected stretches of a sloping plane. The openings
// leave real gaps in the roof mesh for the room-side reveals.
function pitchedPanels(x1,x2,z1,z2,height,openings,thickness,color,material){
 const edges=[z1,z2,...openings.flatMap(o=>[o.z1,o.z2])].sort((a,b)=>a-b);
 function panel(a,b,c,d){
  if(b-a<.0001||d-c<.0001)return;
  const h1=height(a),h2=height(b),slope=Math.atan2(h2-h1,b-a);
  box((a+b)/2,(h1+h2)/2,(c+d)/2,Math.hypot(b-a,h2-h1),thickness,d-c,
      color,material,0,0,slope);
 }
 for(let i=1;i<edges.length;i++){
  const c=edges[i-1],d=edges[i],mid=(c+d)/2;
  const slots=openings.filter(o=>o.z1<mid&&mid<o.z2).sort((a,b)=>a.x1-b.x1);
  let start=x1;
  for(const slot of slots){
   panel(start,slot.x1,c,d);
   start=slot.x2;
  }
  panel(start,x2,c,d);
 }
}
function cutOvals(panel,windows){
 for(const {dx,dy,rx,ry} of windows){
  const hole=new T.Path();
  hole.absellipse(dx,dy,rx,ry,0,TAU,true);
  panel.holes.push(hole);
 }
}
function roof(x,z,w,d,y,H,across=false,col=slate,openings=[],endWindows=[]){
 let a=(across?w:d)/2+.36,r=Math.atan2(H,a),l=Math.hypot(H,a);
 for(let s of [-1,1]){
 if(across&&openings.length){
  const edge=x+s*a;
  pitchedPanels(Math.min(x,edge),Math.max(x,edge),z-(d+.74)/2,z+(d+.74)/2,
   u=>y+H*(1-abs(u-x)/a),openings.filter(o=>o.side===s),.18,col,'roof');
 }else if(across)box(x+s*a*.5,y+H/2,z,l,.18,d+.74,col,'roof',0,0,-r*s)
 else box(x,y+H/2,z+s*a*.5,w+.74,.18,l,col,'roof',s*r)
 }
 box(x,y+H,z,across?.22:w+.8,.22,across?d+.8:.22,col,'roof');
 for(let s of [-1,1]){
 if(across&&s===1&&endWindows.length){
  const face=new T.Shape();
  face.moveTo(-a,0);face.lineTo(a,0);face.lineTo(0,H);face.closePath();
  cutOvals(face,endWindows);
  shape(new T.ExtrudeGeometry(face,{depth:.07,bevelEnabled:false}),x,y,z+d/2,1,1,1,white,'wall');
  continue
 }
 let g=new T.BufferGeometry,pts=[[-a,0],[a,0],[0,H]];
 let pos=pts.flatMap(([u,v])=>across?[x+u,y+v,z+s*d/2]:[x+s*w/2,y+v,z+u]);g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.computeVertexNormals();
 let m=new T.Mesh(g,new T.MeshLambertMaterial({color:white,side:T.DoubleSide}));m.castShadow=m.receiveShadow=true;sc.add(m)
 }}
function onion(x,z,y,r,h){
 const path=[[1,0],[1.04,.04],[.81,.16],[.65,.32],[.56,.52],[.7,.54],[.7,.59],[.59,.66],[.38,.8],[.16,.85],[.09,1]];
 let geo=new T.LatheGeometry(path.map(([a,b])=>new T.Vector2(a*r,b*h)),8);shape(geo,x,y,z,1,1,1,0x897d72,'roof',0,PI/8);
 ball(x,y+h,z,.31,.36,.31,brass);rod(x,y+h+.42,z,.055,.8,ink)
}
function gable(x,z,y,r,windows=[]){
 const burg=0xb6a792;
 let sh=new T.Shape();sh.moveTo(-r,0);sh.lineTo(r,0);sh.lineTo(r,.16*r);
 sh.bezierCurveTo(.4*r,.18*r,.4*r,r*.74,.28*r,r*.78);sh.lineTo(.18*r,.78*r);sh.quadraticCurveTo(0,r*1.08,-r*.18,r*.78);sh.lineTo(-r*.28,.78*r);sh.bezierCurveTo(-.4*r,.74*r,-.4*r,.18*r,-r,.16*r);sh.closePath();
 cutOvals(sh,windows);
 let g=new T.ExtrudeGeometry(sh,{depth:.26,bevelEnabled:false});shape(g,x,y,z,1,1,1,white,'wall');
 if(windows.length){
  // The lower pilasters on the west gable flank the rectangular centre field.
  for(const sign of [-1,1]){
   box(x+sign*1.07,y+1.50,z+.29,.20,3,.12,burg,'stone');
   box(x+sign*1.61,y+3.68,z+.29,.19,1.42,.12,burg,'stone');
   for(const [u,v] of [[4.65,.98],[1.68,4.27]]){
    rod(x+sign*u,y+v+.25,z+.18,.115,.50,ink);
    ball(x+sign*u,y+v+.53,z+.18,.20,.27,.20,burg);
   }
  }
  for(const [v,w] of [[0,2*r+.1],[2.98,3.98],[4.36,3.57]])
   box(x,y+v,z+.29,w,.16,.13,burg,'stone');
  return
 }
 for(let s of [-1,1]){
 let a=x+r*s*.37;
 box(a,y+.36*r,z+.28,.14,.72*r,.14,burg,'stone');
 chain(t=>[x+s*r*(1-.64*t),y+r*(.16+.56*t*t),z+.29],13,.14,burg,'stone');
 for(let j of [1,.37]){let Y=y+r*(j==1?.17:.78),X=x+r*s*j;rod(X,Y+.21,z+.18,.115,.5,ink);ball(X,Y+.48,z+.18,.22,.29,.22,burg)}
 }
 for(let j of [0,.62,.78])box(x,y+r*j,z+.28,j==0?2*r+.1:r*.78,.15,.15,burg);
 for(let [u,v] of [[-.5,.29],[.5,.29],[0,.7]]){
 let X=x+u*r,Y=y+v*r;ball(X,Y,z+.27,r*.23,r*.16,.11,ink);ring(X,Y,z+.33,r*.12,.08,burg,false,r*.085);
 box(X,Y,z+.345,.05,.15*r,.045,greyColor)
 }}
const greyColor=0x938775;
function crown(x,y,z,w=1){
 chain(t=>[x+w*(t-.5),y+.32*w*sin(PI*t)**3,z],24,.12,0xc0ad8e,'stone');
 for(let s of [-1,1])chain(t=>[x+s*w*(.37+.08*t*cos(t*TAU)),y+w*(.07+.08*t*sin(t*TAU)),z+.06],18,.065,sill,'stone');
 ball(x,y+.175*w,z+.025,.23*w,.26*w,.15,0xaa9073,'stone');
 for(let i=-4;i<=4;i++)beam([x,y+.07*w,z+.12],[x+i*w*.022,y+(.28-.004*i*i)*w,z+.12],.045,ivory,'stone')
}
function chandelier(x,y,z){
 rod(x,y-.33,z,.025,.66,brass);ball(x,y-.7,z,.24,.31,.24,brass);
 for(let a=0;a<TAU-.01;a+=PI/4){
 let u=x+.46*cos(a),v=z+.46*sin(a);
 chain(t=>[x+(u-x)*t,y-.7-.12*sin(t*PI),z+(v-z)*t],6,.028,brass);
 rod(u,y-.68,v,.115,.055,brass);ball(u,y-.57,v,.115,.21,.115,0xffedc9,'glow');
 ball(u,y-.86,v,.05,.18,.05,ivory)
 }}
function ceiling(x,z,w,d,y,ornate=true){
 box(x,y,z,w,.16,d,white,'wall')
 if(!ornate)return;
 for(let i=0;i<3;i++){
 let a=.08+i*.1;
 for(let s of [-1,1]){
 box(x,y-.12,z+s*(d/2-a),w-a,.16-i*.04,.12,i==1?cream:white);
 box(x+s*(w/2-a),y-.12,z,.12,.16-i*.04,d-a,i==1?cream:white)
 }}
 for(let j of [0,.14])chain(t=>[x+(w*.41-j)*cos(t*TAU),y-.099,z+(d*.4-j)*sin(t*TAU)],56,.062,white);
 for(let i=0;i<14;i++){let a=TAU*i/14;ball(x+.38*cos(a),y-.14,z+.38*sin(a),.33,.115,.16,cream,'wall',0,-a)}
 chandelier(x,y-.1,z)
}
