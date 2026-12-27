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
const env={model:{},THREE,assert,console,document:{body:element,createElement:()=>element,getElementById:byId},
 maps:Object.fromEntries(fs.readdirSync(__dirname+"/materialy").map(f=>[f.split(".")[0],""])),onresize:null,onkeydown:null,onkeyup:null,onblur:null,onmousemove:null,innerWidth:800,innerHeight:600,devicePixelRatio:1};
THREE.TextureLoader=class{load(){return {image:true}}};
env.setTimeout=noop;
const read=name=>fs.readFileSync(__dirname+'/'+name+'.js','utf8');
if(process.argv.includes('--cpu')){
 THREE.WebGLRenderer=class{constructor(){throw Error('WebGL disabled for test')}};
 env.console={...console,warn:noop};
 element.style={};
 ctx.createImageData=(w,h)=>({data:new Uint8ClampedArray(w*h*4)});
 ctx.putImageData=frame=>{env.pixels=frame.data};
}
const code=['software','engine','effects','detail','palace','rooms','estate','park','ornament','inside','street','notes'].map(read).join('\n');
vm.runInNewContext(code+(process.argv.includes('--cpu')?'\n':'\nshape=finish=()=>{};\n')+read('tour').split('function menu(')[0]+'\n'+read('layout')+ `
if(renderer.software){
 for(const i of [0,2]){
  jump(i);
  cam.position.set(x,y+1.67,z);cam.rotation.set(pitch,yaw,0,'YXZ');
  draw();
  const middle=4*Math.floor(innerHeight/2)*innerWidth;
  const row=pixels.slice(middle,middle+4*innerWidth);
  assert(new Set(row.filter((_,i)=>i%4===0)).size>8,'empty scene '+i)
 }
 sc.updateMatrixWorld(true);
 for(const window of atticWindows){
  const y=attic.level+atticGlazing.sill+atticGlazing.height/2;
  const ray=new T.Raycaster(V(attic.centre,y,window.z+.18),V(window.side,0,0),0,5.6);
  const hits=ray.intersectObjects(sc.children,true);
  assert.equal(hits[0]?.object.userData.surface,'glass','blocked attic window at '+window.z);
 }
 console.log('CPU fallback and four attic window openings OK')
}
for(let [i,s] of stops.entries()){
 jump(i);
 const place=zones.find(q=>q.x1<=x&&x<q.x2&&q.z1<=z&&z<q.z2&&q.b<=y+.02&&y<q.b+q.h);
 assert(move(x,z),s.name+' blocked');
 if(s.name.startsWith('Sala dydaktyczna'))assert.equal(id('where').textContent,s.name);
 assert(Math.abs(y-s.y)<.001,s.name+' height');
 if(inPalace(x,z))assert(place,s.name+' outside zone');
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
roundTrip(24,[[-20.31,21.85],[-20.31,19],[-17,19]],0);
roundTrip(0,[[-4.32,25],[-4.32,3.64],[-11.78,3.44]],0);
roundTrip(1,[[-3.77,2],[-3.77,-2.15],[-.97,-2.15]],0);
roundTrip(1,[[-4.34,2],[-1.32,2],[-1.32,6.6],...Array.from({length:36},(_,i)=>[-1.32*cos((i+1)*PI/36),6.6+1.32*sin((i+1)*PI/36)]),[1.32,2],[1.32,-6.18]],F);
roundTrip(25,[[-16,19],[-21.45,18.89],[-25.25,18.89],[-25.25,20.55],[-21,20.55]],F);
const rightTurn=Array.from({length:24},(_,i)=>{
 const angle=(i+1)*PI/48;
 return [rightLower.inner+.58*cos(angle),rightLower.turn+.58*sin(angle)];
});
const right=[[13,19.65],[14.93,18.29],[16.49,18.29],[16.49,rightLower.turn],
 ...rightTurn,[13.12,21.60]];
const upperRight=[[13.12,18.06],[18.98,18.06],[18.98,21.32],
 [20.08,21.32],[20.08,17.64],[16.65,17.64],[14.52,17.64]];
roundTrip(26,[[8,19.65],...right,[13.35,21.60],[13.35,22.91]],F);
const firstCorridor=[[13.12,18.06],[12.88,18.06],[12.88,16.46],[12.55,16.46]];
roundTrip(26,[[8,19.65],...right,...firstCorridor,[12.55,14.0],[14.48,14.0]],F);
roundTrip(26,[[8,19.65],...right,...firstCorridor,[12.55,8.04],[14.48,8.04]],F);
roundTrip(26,[[8,19.65],...right,...upperRight,[14.52,15.96]],attic.level);
assert(abs(attic.level-F-3.1996)<.00001);
assert(abs(attic.southWall-attic.northWall-5.385)<.00001);
roundTrip(26,[[8,19.65],...right,...upperRight,[14.52,22.95]],attic.level);
roundTrip(27,[[14.52,22.95]],attic.level);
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
Object.assign(model,{layoutWalls,F,profileEdges,palaceDoors});
console.log(stops.length+' stops and round trips OK');
`,env);
if(process.argv.includes('--overlay')){
 const {layoutWalls,F,profileEdges,palaceDoors}=env.model;
 const layers=[[20,'parter',2121,1757,1261,697,29.7,0,-.55],[22,'pietro',2034,1758,1169,710,29.1,F,.87]];
 let html='<meta charset="utf-8"><title>Kontrola obrysu pałacu</title><style>body{font:18px system-ui;margin:auto;max-width:1120px}svg{width:100%;display:block;max-height:85vh}button,label{font:inherit;padding:.45em;margin:.2em;cursor:pointer}button[aria-pressed=true]{background:#134a42;color:white}section{border-top:1px solid #ccc;padding-bottom:1em}</style><h1>Porównanie z inwentaryzacją 1983</h1><p>Turkus oznacza osie prostych ścian i zewnętrzne lica występów, pomarańcz oznacza okna, a fiolet modelowane przejścia. Punkt odniesienia to środek ryzalitu klatki głównej na linii fasady. Północ jest na dole.</p>';
 for(const [page,name,w,h,x,y,scale,b,angle] of layers){
  const jpg='dokumentacja/rzuty/'+page+'-'+name+'-1983.jpg';
  const views={
   'Cały rzut':[0,0,w,h],
   'Wykusz':[page===20?1180:1100,page===20?250:265,220,145],
   'Schody główne':[x-145,y-85,290,240],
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
