// Run with node projekt3/test_walk.cjs. Build actual collision geometry without a GPU.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const THREE={...require('./three.min.js')};
const noop=()=>{};
const ctx=new Proxy({measureText:()=>({width:30})},{get:(obj,key)=>obj[key]||(()=>ctx)});
const element={append:noop,close:noop,replaceChildren:noop,querySelectorAll:()=>[],getContext:()=>ctx};
THREE.WebGLRenderer=class{domElement=element;shadowMap={};setPixelRatio(){} setSize(){}};
const elements=new Map();
function byId(key){
 if(!elements.has(key))elements.set(key,{...element});
 return elements.get(key)
}
const groundPlan=require('../plany/palace_ground_corrected.json');
const firstPlan=require('../plany/palace_first_corrected.json');
const measured=require('../pomiary/campus_buildings_measured.json').find(b=>b.uid==='bldg_065');
const env={model:{},groundPlan,firstPlan,measured,THREE,assert,console,document:{body:element,createElement:()=>element,getElementById:byId},
 maps:Object.fromEntries(fs.readdirSync(__dirname+"/materialy").map(f=>[f.split(".")[0],""])),onresize:null,onkeydown:null,onkeyup:null,onblur:null,onmousemove:null,innerWidth:800,innerHeight:600,devicePixelRatio:1};
THREE.TextureLoader=class{load(){return {image:true}}};
env.setTimeout=noop;
const read=name=>fs.readFileSync(__dirname+'/'+name+'.js','utf8');
if(process.argv.includes('--cpu')||process.argv.includes('--survey')){
 THREE.WebGLRenderer=class{constructor(){throw Error('WebGL disabled for test')}};
 env.console={...console,warn:noop};
 element.style={};
 ctx.createImageData=(w,h)=>({data:new Uint8ClampedArray(w*h*4)});
 ctx.putImageData=frame=>{env.pixels=frame.data};
}
if(process.argv.includes('--survey')){
 const page=fs.readFileSync(__dirname+'/../Krzyzowice-3.html','utf8');
 const scripts=[...page.matchAll(/<script>([\s\S]*?)<\/script>/g)];
 Object.assign(env,{window:{},location:{search:'?nid'},requestAnimationFrame:noop,URLSearchParams});
 vm.runInNewContext(scripts[1][1]+'\n'+read('test_survey'),env);
 return;
}
const code=['software','engine','effects','detail','palace','rooms','estate','park','ornament','inside','street','notes'].map(read).join('\n');
vm.runInNewContext(code+(process.argv.includes('--cpu')?'\n':'\nshape=finish=()=>{};\n')+read('tour').split('function menu(')[0]+'\n'+read('layout')+ `
// USTALENIA §3 supersedes levels_z in the two plans. Use an independent
// metre reference here, including the provisional 35 cm threshold datum.
function checkLevel(y,expected,feature){
 assert(abs(y+.35-expected)<.001,feature+' at '+(y+.35)+' instead of '+expected);
}
checkLevel(F,3.69,'first floor');
checkLevel(attic.level,6.89,'attic');
assert.equal(rightLower.runs.reduce((a,b)=>a+b),18);
const e1=groundPlan.openings.find(o=>o.label.startsWith('E1 '));
assert.equal(gardenDoor.width,e1.width_m);
assert(palaceDoors.some(d=>d.level===0&&!d.side&&d.pos===gardenDoor.z&&
 d.center===gardenDoor.x&&d.w===e1.width_m));
for(const [code,name,type] of [['21','Sala 22A','lang'],['22','Sala 22','lang'],['22a','Sala 21','pc'],['20','Sala przy łączniku','school']]){
 const room=westRooms[code],polygon=firstPlan.rooms.find(r=>r.code===code);
 assert.equal(room.name,name);
 assert.equal(room.type,type);
 // Coarse registration at the shared main stair axis. The point inside the
 // source polygon should be inside the corresponding model room.
 const [u,v]=polygon.spawn_uv,[left,right,start,end]=room.bounds;
 assert(left<20.54-u&&20.54-u<right&&start<v-6.50&&v-6.50<end,name);
 jump(room.stop);
 assert.equal(id('where').textContent,name);
 showView(2);
 assert(id('scheme').innerHTML.includes('data-jump="'+room.stop+'"'));
 assert(notes.some(n=>n[0]===name));
}
if(renderer.software){
 for(const i of [0,2,gardenStop]){
  jump(i);
  cam.position.set(x,y+1.67,z);cam.rotation.set(pitch,yaw,0,'YXZ');
  draw();
  const colors=new Set();
  for(let row=canvas.height>>2;row<canvas.height*.75;row+=10){
   for(let col=0;col<canvas.width;col+=2){
    const j=4*(row*canvas.width+col);
    colors.add((pixels[j]<<16)|(pixels[j+1]<<8)|pixels[j+2]);
   }
  }
  assert(colors.size>8,'empty scene '+i)
 }
 sc.updateMatrixWorld(true);
 // Measure actual mesh surfaces, including anything accidentally left above
 // the new roofline. Ridge caps sit 11 cm above the centre of the roof.
 function cast(from,direction,far=40){
  return new T.Raycaster(V(...from),V(...direction),0,far).intersectObjects(sc.children,true)[0];
 }
 function highest(u,v){return cast([u,34,v],[0,-1,0]).point.y}
 checkLevel(highest(13.45,-3.06),27.73,'tower platform');
 checkLevel(highest(13.45,-.44),28.70,'tower battlement');
 checkLevel(highest(16.07,-.44),measured.h_max_m,'tower tip');
 for(const [u,v,h] of [[-10,.55,12.85],[-24.42,14,12.85],[16.565,23,12.15]])
  checkLevel(highest(u,v)-.11,h,'roof ridge');
 checkLevel(cast([16,F+1,13],[0,1,0]).point.y,6.57,'west ceiling');
 checkLevel(cast([17.59,F+1,25],[0,1,0]).point.y,3.69+2.67,'room 21 beam');
 for(const [a,b] of [[attic.near,attic.northWall],[attic.southWall,attic.far]]){
  for(const column of [-1,0,1])for(const row of [-1,0,1]){
   const u=attic.centre+column*1.48,v=(a+b)/2+row*(b-a)*.30;
   assert.equal(cast([u,attic.level+1.5,v],[0,1,0]).object.userData.surface,'glow','attic luminaire');
  }
 }
 const lowerPitch=Math.atan((highest(-11,6.25)-highest(-11,7.25)))*180/PI;
 assert(abs(lowerPitch-34)<.01,'lower roof pitch');
 // E1 is clear even at ankle level. Test the moving leaves and plinth,
 // which are not part of the box-based collision model.
 jump(3);x=gardenDoor.x;z=gardenDoor.z;swingSides(1);sc.updateMatrixWorld(true);
 for(const h of [.11,1.3,1.82])for(const offset of [-.35,0,.35])
  assert(!cast([x+offset,h,z+1.1],[0,0,-1],2.2),'E1 obstructed at '+h);
 // Rotated foliage cards at the end of each wing must clear both rooms.
 const matrix=new T.Matrix4(),bounds=new T.Box3();
 const rooms=[new T.Box3(V(11.48,0,22.27),V(21.65,10,29)),
  new T.Box3(V(-29.84,0,22.3),V(-19,7.7,29.3))];
 for(const mesh of sc.children.filter(m=>m.userData.surface==='leaf')){
  mesh.geometry.computeBoundingBox();
  for(let i=0;i<mesh.count;i++){
   mesh.getMatrixAt(i,matrix);
   bounds.copy(mesh.geometry.boundingBox).applyMatrix4(matrix);
   assert(!rooms.some(room=>room.intersectsBox(bounds)),'foliage inside a classroom');
  }
 }
 for(const window of atticWindows){
  const y=attic.level+atticGlazing.sill+atticGlazing.height/2;
  const ray=new T.Raycaster(V(attic.centre,y,window.z+.18),V(window.side,0,0),0,5.6);
  const hits=ray.intersectObjects(sc.children,true);
  assert.equal(hits[0]?.object.userData.surface,'glass','blocked attic window at '+window.z);
 }
 for(const {dx,dy} of westEyes){
  for(const sign of [-1,1]){
   const from=sign===1?27.2:30;
   const ray=new T.Raycaster(V(attic.centre+dx+.12,eave+dy,from),V(0,0,sign),0,3);
   const closest=ray.intersectObjects(sc.children,true)[0];
   assert.equal(closest?.object.userData.surface,'glass','obstructed gable eye '+dx+' from '+from);
  }
 }
 console.log('CPU fallback, four roof windows and three gable openings OK')
}
for(let [i,s] of stops.entries()){
 jump(i);
 const place=zones.find(q=>q.x1<=x&&x<q.x2&&q.z1<=z&&z<q.z2&&q.b<=y+.02&&y<q.b+q.h);
 assert(move(x,z),s.name+' blocked');
 if(s.name.startsWith('Sala dydaktyczna'))assert.equal(id('where').textContent,s.name);
 assert(Math.abs(y-s.y)<.001,s.name+' height');
 if(inPalace(x,z))assert(place,s.name+' outside zone');
}
// The leaves must hinge on the drawn jamb and open to the correct side.
for(const [level,doors] of [[F,firstDoors],[attic.level,atticDoors]]){
 const leaves=entries.filter(d=>d.b===level&&d.directions);
 assert.equal(leaves.length,doors.length);
 for(const {side,pos,center,width=.90,open,hinge} of doors){
  x=side?pos:center;z=side?center:pos;y=level;
  const leaf=leaves.find(d=>d.u===x&&d.v===z);
  assert(leaf&&palaceDoors.some(d=>d.level===level&&d.side===side&&
    d.pos===pos&&d.center===center&&d.w===width),'leaf does not match opening');
  swingSides(1);
  const pivot=leaf.wings[0];
  const edge=pivot.localToWorld(V(-hinge*(width-.062),1,0));
  const outward=side?x-edge.x:edge.z-z;
  assert(outward*hinge*open>.8,'wrong swing at '+[x,z]);
 }
}
const atticLeaves=entries.filter(d=>d.b===attic.level);
assert.equal(atticLeaves.length,5,'shortage of attic door leaves');
jump(38);
for(const door of atticLeaves){
 const near=Math.hypot(x-door.u,z-door.v)<1.12;
 assert.equal(door.angle,near?1.545:0, 'door opening distance');
}
function walk(points){
 for(const [a,b] of points){
  const u=x,v=z,n=Math.ceil(Math.hypot(a-x,b-z)/.035);
  for(let i=1;i<=n;i++)assert(move(u+(a-u)*i/n,v+(b-v)*i/n),'Blocked at '+[x,y,z]+' to '+[a,b]);
 }
}
function roundTrip(i,points,level){
 jump(i);
 const path=[[x,z],...points];
 walk(path);
 assert(Math.abs(y-level)<.01,'wrong floor');
 walk(path.reverse());
 assert(Math.abs(y-stops[i].y)<.01,'wrong return floor');
}
// A reachable destination can still have a blocked second door.
for(const {level,side,pos,center} of palaceDoors){
 const point=t=>side?[pos+t,center]:[center,pos+t];
 const reach=.62;
 [x,z]=point(-reach);y=level;
 walk([point(reach),point(-reach)]);
}
console.log(palaceDoors.length+' openings crossed both ways');
roundTrip(towerGroundStop,[[14.0,towerGround.door],[10.13,towerGround.door],[10.13,-1.34],[7.05,-1.34]],0);
roundTrip(towerFirstStop,[[14.10,towerFirst.door],[9.85,towerFirst.door],[9.85,-1.8],[7.12,-1.8]],F);
roundTrip(gardenStop,[[gardenDoor.x,-3.8],[-3.77,2],[-4.32,3.64],[-4.32,10]],0);
roundTrip(24,[[-20.31,21.85],[-20.31,20.76],[-17,20.76]],0);
roundTrip(0,[[-4.32,25],[-4.32,3.64],[-11.78,3.44]],0);
roundTrip(1,[[-3.77,2],[-3.77,-2.15],[-.97,-2.15]],0);
roundTrip(1,[[-4.34,2],[-1.32,2],[-1.32,6.6],...Array.from({length:36},(_,i)=>[-1.32*cos((i+1)*PI/36),6.6+1.32*sin((i+1)*PI/36)]),[1.32,2],[1.32,-6.18]],F);
const leftTurn=Array.from({length:24},(_,i)=>{
 const angle=(i+1)*PI/48;
 return [leftLower.inner-.68*cos(angle),leftLower.turn-.68*sin(angle)];
});
const left=[[-16,20.76],[-24.03,20.76],[-24.03,18.82],...leftTurn,[-20.31,18.14]];
roundTrip(25,[...left,[-20.31,16.3]],F);
roundTrip(25,[...left,[-20.24,21],[-20.24,23.2]],F);
const toSideRoom=[...left,[-20.31,21.05],[-26.05,21.05]];
roundTrip(25,[...toSideRoom,[-27.96,21.05],[-27.96,23]],F);
roundTrip(25,[...toSideRoom,[-26.05,19.65]],F);
roundTrip(25,[[-16,20.76],[-24.03,21.05],[-27.96,21.05],[-27.96,23]],0);
assert(entries.some(d=>d.u===-19&&d.v===eastHall.entry&&d.b===0),'misplaced courtyard door');
assert(heightAt(-24.03,20.10,0)===0);
assert(abs(heightAt(-21.14,18.14,F)-F)<.00001);
assert.equal(heightAt(-22.5,20.55,F),F,'old stairwell still open');
const rightTurn=Array.from({length:24},(_,i)=>{
 const angle=(i+1)*PI/48;
 return [rightLower.inner+.58*cos(angle),rightLower.turn+.58*sin(angle)];
});
const right=[[13,19.65],[14.93,18.29],[16.49,18.29],[16.49,rightLower.turn],
 ...rightTurn,[13.12,21.60]];
const upperTurn=Array.from({length:24},(_,i)=>{
 const angle=(i+1)*PI/48;
 return [atticStair.innerX+.65*cos(angle),atticStair.turn-.65*sin(angle)];
});
const upperRight=[[13.12,19.65],[15.4,18.19],[18.3,18.19],[18.98,21.32],
 [20.76,21.32],[20.76,atticStair.turn],...upperTurn,[16.65,17.71],[14.52,17.71]];
assert(abs(atticStair.outerX-atticStair.innerX-1.30)<.00001);
assert(abs(atticStair.turn-atticStair.north-1.30)<.00001);
assert(abs(atticStair.bottom-atticStair.turn-1.60)<.00001);
assert(abs(atticStair.innerX-atticStair.topX-1.90)<.00001);
let lastTurnHeight=F+6*.1684;
for(const [a,b] of upperTurn){
 const h=atticStairHeight(a,b,lastTurnHeight);
 assert(h>lastTurnHeight&&h-lastTurnHeight<.04,'non-continuous upper turn');
 lastTurnHeight=h;
}
assert(abs(lastTurnHeight-F-11*.1684)<.00001);
roundTrip(26,[[8,19.65],...right,[13.35,21.60],[13.35,22.91]],F);
const firstCorridor=[[13.12,18.06],[12.88,18.06],[12.88,16.46],[12.55,16.46]];
roundTrip(26,[[8,19.65],...right,...firstCorridor,[12.55,14.0],[14.48,14.0]],F);
roundTrip(26,[[8,19.65],...right,...firstCorridor,[12.55,8.04],[14.48,8.04]],F);
roundTrip(26,[[8,19.65],...right,...upperRight,[14.52,15.96]],attic.level);
assert(abs(attic.level-F-3.1996)<.00001);
assert(abs(attic.southWall-attic.northWall-5.385)<.00001);
roundTrip(26,[[8,19.65],...right,...upperRight,[14.52,22.95]],attic.level);
roundTrip(27,[[14.52,22.95],[14.52,23.14],[attic.centre,23.14]],attic.level);
for(const center of [19.60,21.69]){
 roundTrip(27,[[14.5,center],[17.6,center]],attic.level);
}
assert.equal(heightAt(20,17.7,F),null,'walking under a low tread');
assert(!blockedByBox(16.565,17.68,attic.level));
assert(blockedByBox(16.565,18.16,attic.level));
assert(!blockedByBox(15.93,17.68,attic.level));
if(renderer.software){
 // Sample the mesh independently of collision boxes. Measure from the top of
 // each wooden tread rather than the interpolated walking ramp.
 const leftSamples=[
  ...Array.from({length:5},(_,i)=>[-24.03,20.10-(i+.5)*1.28/5]),
  ...leftTurn.filter((_,i)=>[1,6,11,16,21].includes(i)),
  ...Array.from({length:9},(_,i)=>[-23.35+(i+.5)*2.21/9,18.14])
 ];
 const lowerWestSamples=[
  ...Array.from({length:8},(_,i)=>[16.49,18.72+(i+.5)*2.30/8]),
  ...rightTurn.filter((_,i)=>[3,11,19].includes(i)),
  ...Array.from({length:7},(_,i)=>[15.91-(i+.5)*2.07/7,21.60])
 ];
 const stairSamples=[
  ...Array.from({length:6},(_,i)=>[20.76,19.96-(i+.5)*1.6/6]),
  ...upperTurn.filter((_,i)=>[1,6,11,16,21].includes(i)),
  ...Array.from({length:8},(_,i)=>[20.11-(i+.5)*1.90/8,17.71])
 ];
 for(const [samples,base,rise,wing] of [[leftSamples,0,F/19,'east'],[lowerWestSamples,0,3.34/18,'west'],[stairSamples,F,.1684,'west attic']]){
 let minimum=Infinity;
 for(const [i,[a,b]] of samples.entries()){
  const top=base+(i+1)*rise;
  const ray=new T.Raycaster(V(a,top+.19,b),V(0,-1,0),0,.40);
  const tread=ray.intersectObjects(sc.children,true)[0];
  assert(tread&&abs(tread.point.y-top)<.001,'wrong tread height '+(i+1));
  ray.set(V(a,top+.01,b),V(0,1,0));
  ray.far=2*F;
  const above=ray.intersectObjects(sc.children,true)[0];
  assert(above&&above.point.y-top>1.82,'low ceiling on tread '+(i+1));
  minimum=Math.min(minimum,above.point.y-top);
 }
 console.log('Clearance over '+wing+' treads at sampled points: '+minimum.toFixed(2)+' m minimum')
 }
}
roundTrip(28,[[12.5,9.5],[8,9.5]],0);
roundTrip(34,[[26.5,50.715],[21.6,50.715],...Array.from({length:36},(_,i)=>[21.6-.73*sin((i+1)*PI/36),49.985+.73*cos((i+1)*PI/36)]),[26.5,49.255]],villaFloor);
assert.equal(cornerSolids.length,6);
for(const {polygon} of cornerSolids){
 for(const [a,b] of polygon)assert(cornerCollision(a,b));
}
assert(cornerCollision(-.36,-7.04));
assert(!cornerCollision(bayX,-6.59));
assert(!cornerCollision(9.92,19.65));
roundTrip(45,[[1.3,-6.84]],F);
roundTrip(53,[[138,-104],[184,-104]],0);
roundTrip(54,[[-64.4,-130],[-64.4,-15],[-65,41.6],[-67.5,104.7],[-68.6,127],[-76,127]],0);
for(let floor=1;floor<=3;floor++){
 showView(floor);
 const links=[...id('scheme').innerHTML.matchAll(/data-jump="([0-9]+)"/g)];
 assert(links.length>0);
 for(const [,index] of links){
  const s=stops[index];
  assert.equal(s.y,floor===3?attic.level:(floor-1)*F,s.name);
  assert(s.desc.includes(approximate),s.name);
 }
}
showView(4);
assert(!id('scheme').hidden&&id('legend').hidden);
assert(!id('scheme').innerHTML.includes('data-jump'));
assert(id('planNote').textContent.startsWith('Poziom techniczny'));
assert(id('scheme').innerHTML.includes('Okno szczytowe'));
assert.equal(layoutWalls.filter(([level,side,z,a,b,win])=>level===attic.level&&!side&&z===attic.far&&win).length,2);
assert(blockedByBox(attic.centre+2.34,attic.far,attic.level));
showView(3);
assert(!id('scheme').hidden&&!id('legend').hidden);
assert.equal(heightAt(16.565,10,attic.level),attic.level);
assert.equal(heightAt(16.565,1.9,attic.level),null);
assert.equal(heightAt(20.2,12,attic.level),null);
assert.equal(heightAt(-8,3,attic.level),null);
for(const b of [0,F]){
 const axes=[...new Set(layoutWalls.filter(([level,side,p,f,t])=>level===b&&side&&f<=11&&t>=11).map(w=>w[2]))];
 for(const p of [-29.84,-19,11.48,21.65])assert(axes.includes(p),'Missing wing wall '+p);
}
// Flood each storey from the courtyard. Keep the two stacked flights separate.
const cells=new Map();
for(const c of colliders){
 const [a,b,w,d]=c;
 if(a+w< -31||a-w>23||b+d< -9||b-d>37)continue;
 for(let i=Math.floor(a-w);i<=a+w;i++)for(let j=Math.floor(b-d);j<=b+d;j++){
  const k=i*100+j;
  if(!cells.has(k))cells.set(k,[]);
  cells.get(k).push(c)
 }
}
const queue=[[-40,100,0]],seen=new Set(),near=new Set();
for(let pos=0;pos<queue.length;pos++){
 const [u,v,h]=queue[pos];
 for(let [i,j] of [[u-1,v],[u+1,v],[u,v-1],[u,v+1]]){
  if(i< -155||i>115||j< -45||j>180)continue;
  const a=i/5,b=j/5,t=heightAt(a,b,h);
  if(cornerCollision(a,b)||t===null||abs(t-h)>.26)continue;
  const k=i*1000+j+Math.round(t*10)*1e6;
  if(seen.has(k))continue;
  seen.add(k);
  if(cells.get(Math.floor(a)*100+Math.floor(b))?.some(([X,Z,w,d,B,H])=>t+1.82>B&&t+.16<H&&abs(a-X)<w&&abs(b-Z)<d))continue;
  queue.push([i,j,t]);
  near.add(i*1000+j+palaceFloor(t)*1e6)
 }
}
for(const s of stops.filter(s=>inPalace(s.x,s.z))){
 const k=Math.round(s.x*5)*1000+Math.round(s.z*5)+palaceFloor(s.y)*1e6;
 assert([0,1,-1,1000,-1000].some(offset=>near.has(k+offset)),s.name+' unreachable')
}
Object.assign(model,{layoutWalls,F,profileEdges,palaceDoors,leftLower,rightLower});
console.log(stops.length+' stops and round trips OK');
`,env);
if(process.argv.includes('--overlay')){
 const {layoutWalls,F,profileEdges,palaceDoors,leftLower,rightLower}=env.model;
 const layers=[[20,'parter',2121,1757,1261,697,29.7,0,-.55],[22,'pietro',2034,1758,1169,710,29.1,F,.87]];
 let html='<meta charset="utf-8"><title>Kontrola obrysu pałacu</title><style>body{font:18px system-ui;margin:auto;max-width:1120px}svg{width:100%;display:block;max-height:85vh}button,label{font:inherit;padding:.45em;margin:.2em;cursor:pointer}button[aria-pressed=true]{background:#134a42;color:white}section{border-top:1px solid #ccc;padding-bottom:1em}</style><h1>Porównanie z inwentaryzacją 1983</h1><p>Turkus oznacza osie prostych ścian i zewnętrzne lica występów, pomarańcz oznacza okna, a fiolet modelowane przejścia. Punkt odniesienia to środek ryzalitu klatki głównej na linii fasady. Północ jest na dole.</p>';
 for(const [page,name,w,h,x,y,scale,b,angle] of layers){
  const jpg='dokumentacja/nid/palac-161512/strona-'+page+'.jpg';
  assert(fs.existsSync(__dirname+'/../'+jpg),jpg);
  const views={
   'Cały rzut':[0,0,w,h],
   'Wykusz':[page===20?1180:1100,page===20?250:265,220,145],
   'Schody główne':[x-145,y-85,290,240],
   'Schody wschodnie':[x-31*scale,y+9*scale,13*scale,9*scale],
   'Wejście boczne':[x+210,y+scale*13.2-135,280,270]
  };
  html+='<section><h2>NID s. '+page+' • '+scale+' px/m</h2>';
  for(const [label,rect] of Object.entries(views))
   html+='<button aria-pressed="'+(label==='Cały rzut')+'" data-view="'+rect.join(' ')+'">'+label+'</button>';
  html+='<label><input type="checkbox" checked> Obrys modelu</label><svg viewBox="0 0 '+w+' '+h+'"><image width="'+w+'" height="'+h+'" href="'+jpg+'"/><g transform="translate('+x+' '+y+') rotate('+angle+') scale('+scale+') translate(0 -6.45)" fill="none" stroke-width=".15">';
  for(const [level,side,p,f,t,win] of layoutWalls){
   if(level!==b||t<=f)continue;
   html+='<path stroke="'+(win?'#fa7110':'#00bca3')+'" d="M'+(side?p:f)+' '+(side?f:p)+'L'+(side?p:t)+' '+(side?t:p)+'"/>';
  }
  for(const {level,side,pos,center,w} of palaceDoors){
   if(level!==b)continue;
   const a=center-w/2,c=center+w/2;
   html+='<path stroke="#9534bf" stroke-dasharray=".15 .08" d="M'+(side?pos:a)+' '+(side?a:pos)+'L'+(side?pos:c)+' '+(side?c:pos)+'"/>';
  }
  for(const {start,turn,end,inner,outer,top} of [leftLower,rightLower])
   html+='<path stroke="#007b58" d="M'+inner+' '+start+'H'+outer+'V'+end+'H'+top+'V'+turn+'H'+inner+'Z"/>';
  for(const edge of profileEdges)html+='<polyline stroke="#00bca3" points="'+edge.join(' ')+'"/>';
  html+='<rect stroke="#00bca3" x="10.885" y="-5.665" width="5.13" height="5.21"/></g></svg></section>';
 }
 html+=`<script>
 for(const section of document.querySelectorAll('section')){
  const svg=section.querySelector('svg'),buttons=section.querySelectorAll('button');
  for(const button of buttons)button.onclick=()=>{
   svg.setAttribute('viewBox',button.dataset.view);
   for(const other of buttons)other.setAttribute('aria-pressed',String(other===button))
  };
  section.querySelector('input').onchange=e=>svg.querySelector('g').style.display=e.target.checked?'':'none'
 }
 </script>`;
 fs.writeFileSync(__dirname+'/../porownanie-lokalne.html',html);
}
