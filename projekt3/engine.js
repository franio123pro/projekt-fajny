'use strict';
const T=THREE,PI=Math.PI,TAU=2*PI,sin=Math.sin,cos=Math.cos,abs=Math.abs,V=(...a)=>new T.Vector3(...a),id=s=>document.getElementById(s);
let seed=1947;
function rand(){return (seed=seed*16807%2147483647)/2147483647}
function pick(a){return a[Math.floor(rand()*a.length)]}
const sc=new T.Scene,cam=new T.PerspectiveCamera(65,1,.045,580);
let renderer;
try{
 renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'})
}catch(error){
 console.warn('WebGL niedostępny, uruchamiam tryb CPU.',error);
 renderer=softwareRenderer()
}
const canvas=renderer.domElement;
document.body.append(canvas);
function resize(){renderer.setPixelRatio(Math.min(1.45,devicePixelRatio));renderer.setSize(innerWidth,innerHeight);cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix()}
onresize=resize;resize();
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false;
const sun=new T.DirectionalLight(0xffefd6,2.1);
sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
Object.assign(sun.shadow.camera,{left:-63,right:63,top:63,bottom:-63,near:1,far:240});sun.shadow.normalBias=.023;sun.shadow.bias=-.00023;
sc.add(sun,sun.target,new T.HemisphereLight(0xfffbf4,0xe3dae0,1.63));
sc.fog=new T.FogExp2(0xcfdbe0,.0044);
const tex={},mats={},pending=[],loader=new T.TextureLoader;
for(let [n,url] of Object.entries(maps)){
 let t=loader.load(url);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=2;tex[n]=t;
 pending.push(new Promise((res,rej)=>{let check=()=>t.image?res():setTimeout(check,40);check();setTimeout(()=>rej(n),17000)}))
}
tex.sky.mapping=T.EquirectangularReflectionMapping;sc.background=tex.sky;sc.backgroundIntensity=1.42;
function drawTex(size,draw,h=size){
 let a=document.createElement('canvas');a.width=size;a.height=h;draw(a.getContext('2d'),size,h);
 let m=new T.CanvasTexture(a);m.colorSpace=T.SRGBColorSpace;m.wrapS=m.wrapT=T.RepeatWrapping;m.anisotropy=4;return m
}
function mat(key,map,scale=0,params={}){
 let m=new T.MeshLambertMaterial({map,...params});
 if(scale){
 // Project in metres so adjacent blocks share the same texture scale.
 m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <uv_vertex>',`#include <uv_vertex>
 vec3 pw = (instanceMatrix * vec4(position,1.)).xyz;
 vec3 nw = abs(normalize(mat3(instanceMatrix)*normal));
 vMapUv = (nw.y>0.71?vec2(pw.x,-pw.z):(nw.x>nw.z?vec2(pw.z,pw.y):pw.xy)) / ${Number(scale).toFixed(3)};
 `)};
 m.customProgramCacheKey=()=>key
 }
 mats[key]=m
}
for(let [k,n,d] of [['wall','painted_plaster_wall',3],['stone','plaster_grey_04',2],['grass','leafy_grass',5],['sand','coast_sand_01',4],['cob','cobblestone_square',2.45],['roof','roof_slates_02',3.3],['wood','dark_wood',2],['oak','wood_table',2],['brick','red_brick_03',3],['bark','bark_brown_02',3],['parquet','herringbone_parquet',3.4],['board','wooden_floor_01',3.7],['marble','marble_01',3]])mat(k,tex[n],d)
mat('plain',null);mats.glass=new T.MeshPhongMaterial({transparent:true,opacity:.27,shininess:85,depthWrite:false,envMap:tex.sky,reflectivity:.48});mats.glow=new T.MeshBasicMaterial();
const white=0xfff8ea,cream=0xffe6c1,ink=0x292426,walnut=0xb48561,brass=0xc39c60,sill=0xb49b81,burg=0x724436,blue=0x354752,ivory=0xfff4da,slate=0x677381,plaster=0xfffbf3;
const boxGeo=new T.BoxGeometry,round=new T.SphereGeometry(.5,12,8),cyl=new T.CylinderGeometry(.5,.5,1,14),leafBlob=new T.DodecahedronGeometry(.55,0),batches=new Map(),tmp=new T.Object3D,colliders=[],zones=[],stops=[];
function shape(g,x,y,z,w,h,d,c,k='plain',rx=0,ry=0,rz=0){
 tmp.position.set(x,y,z);tmp.scale.set(w,h,d);tmp.rotation.set(rx,ry,rz,'YXZ');
 if(rx?.isQuaternion)tmp.quaternion.copy(rx);
 tmp.updateMatrix();
 let tag=(k==='leaf'||k==='bark'?Math.floor(x/42)+':'+Math.floor(z/42):'')+';'+g.id+'-'+k+'-'+(z>184?7:z>117?3:z>35?(x<-35?5:x<36?2:6):x>56?4:1);
 if(!batches.has(tag))batches.set(tag,{g,k,arr:[]});
 batches.get(tag).arr.push([tmp.matrix.clone(),new T.Color(c)])
}
function box(x,y,z,w,h,d,c,k,rx,ry,rz){shape(boxGeo,x,y,z,w,h,d,c,k,rx,ry,rz)}
// Static collision boxes are shared with the walk tests. The spatial index
// limits each movement check to local boxes while retaining exact bounds.
const collisionCellSize=4, collisionCells=new Map(), largeColliders=[];
function collisionCell(x,z){return Math.floor(x/collisionCellSize)*65536+Math.floor(z/collisionCellSize)}
function hit(x,z,w,d,b=0,h=3){
 const halfWidth=w/2+.205,halfDepth=d/2+.205;
 const bounds=[x,z,halfWidth,halfDepth,b,b+h];
 colliders.push(bounds);
 const left=Math.floor((x-halfWidth)/collisionCellSize),right=Math.floor((x+halfWidth)/collisionCellSize);
 const near=Math.floor((z-halfDepth)/collisionCellSize),far=Math.floor((z+halfDepth)/collisionCellSize);
 if((right-left+1)*(far-near+1)>64){largeColliders.push(bounds);return}
 for(let i=left;i<=right;i++)for(let j=near;j<=far;j++){
  const key=i*65536+j;
  if(!collisionCells.has(key))collisionCells.set(key,[]);
  collisionCells.get(key).push(bounds);
 }
}
function blockedByBox(x,z,y){
 function overlaps([u,v,w,d,b,t]){
  return y+1.82>b&&y+.16<t&&abs(x-u)<w&&abs(z-v)<d
 }
 return !!collisionCells.get(collisionCell(x,z))?.some(overlaps)||largeColliders.some(overlaps);
}
function solid(x,y,z,w,h,d,c,k){box(x,y,z,w,h,d,c,k);hit(x,z,w,d,y-h/2,h)}
function ball(x,y,z,w,h,d,c,k,rx,ry,rz){shape(round,x,y,z,w,h,d,c,k,rx,ry,rz)}
function rod(x,y,z,w,h,c,k){shape(cyl,x,y,z,w,h,w,c,k)}
function beam(a,b,w,c,k='plain',g=cyl,d=w){
 let v=V(...b).sub(V(...a)),l=v.length();
 let q=new T.Quaternion().setFromUnitVectors(V(0,1,0),v.normalize());
 let p=V(...a).lerp(V(...b),.5);shape(g,p.x,p.y,p.z,w,l,d,c,k,q)
}
function chain(fn,n,w,c,k,g){let a=fn(0);for(let i=1;i<=n;i++){let b=fn(i/n);beam(a,b,w,c,k,g);a=b}}
function ring(x,y,z,r,w,c,flat=false,rz=r){chain(t=>[x+r*cos(t*TAU),y+(flat?0:rz*sin(t*TAU)),z+(flat?rz*sin(t*TAU):0)],28,w,c)}
function finish(){
 for(let {g,k,arr} of batches.values()){
 let mesh=new T.InstancedMesh(g,mats[k],arr.length);
 mesh.userData.surface=k;
 arr.forEach(([a,b],i)=>{mesh.setMatrixAt(i,a);mesh.setColorAt(i,b)});
 mesh.castShadow=!['glass','glow','shade','sunlit'].includes(k);mesh.receiveShadow=true;mesh.computeBoundingSphere();sc.add(mesh)
 }
 batches.clear()
}
function zone(name,area,x1,x2,z1,z2,b=0,h=3.7){zones.push({name,area,x1,x2,z1,z2,b,h})}
function stop(name,desc,x,y,z,yaw=0,pitch=0){stops.push({name,desc,x,y,z,yaw,pitch})}
function textPanel(x,y,z,w,h,t,angle=0,col='#efe3bf',bg='#293d38'){
 let a=drawTex(512,(g,W,H)=>{
 g.fillStyle=bg;g.fillRect(0,0,W,H);g.strokeStyle=col;g.lineWidth=3;g.strokeRect(8,8,W-16,H-16);g.textAlign='center';g.fillStyle=col;g.font='600 '+Math.floor(H*.54)+'px Georgia';g.fillText(t,W/2,H*.69,W*.90)
 },Math.floor(512*h/w));
 let p=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:a}));p.position.set(x,y,z);p.rotation.y=angle;sc.add(p)
}
const soft=drawTex(128,g=>{let grad=g.createRadialGradient(64,64,5,64,64,64);grad.addColorStop(0,'rgba(24,12,6,.47)');grad.addColorStop(1,'rgba(24,12,6,0)');g.fillStyle=grad;g.fillRect(0,0,128,128)})
mats.shade=new T.MeshBasicMaterial({map:soft,transparent:true,depthWrite:false});
const quad=new T.PlaneGeometry;
function shadow(x,y,z,w,d){shape(quad,x,y+.012,z,w,d,1,0xffffff,'shade',-PI/2)}
function floor(x1,x2,z1,z2,y,c=white,k='parquet'){box((x1+x2)/2,y-.085,(z1+z2)/2,x2-x1,.17,z2-z1,c,k)}
