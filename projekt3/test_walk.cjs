// Run with node projekt3/test_walk.cjs. Build actual collision geometry without a GPU.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const THREE={...require('./three.min.js')};
const noop=()=>{};
const ctx=new Proxy({measureText:()=>({width:30})},{get:(obj,key)=>obj[key]||(()=>ctx)});
const element={append:noop,close:noop,querySelectorAll:()=>[],getContext:()=>ctx};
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
const code=['engine','detail','palace','rooms','estate','park','ornament','inside','street','notes'].map(read).join('\n');
vm.runInNewContext(code+'\nshape=finish=()=>{};\n'+read('tour').split('function menu(')[0]+'\n'+read('layout')+ `
for(let [i,s] of stops.entries()){
 jump(i);
 const place=zones.find(q=>q.x1<=x&&x<q.x2&&q.z1<=z&&z<q.z2&&q.b<=y+.02&&y<q.b+q.h);
 assert(move(x,z),s.name+' blocked');
 assert(Math.abs(y-s.y)<.001,s.name+' height');
 if(inPalace(x,z))assert(place,s.name+' outside zone');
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
 const reach=level===2*F&&pos===23.15?.41:.62;
 [x,z]=point(-reach);y=level;
 walk([point(reach),point(-reach)]);
}
console.log(palaceDoors.length+' openings crossed both ways');
roundTrip(24,[[-20.31,21.85],[-20.31,19],[-17,19]],0);
roundTrip(0,[[-4.32,25],[-4.32,3.64],[-11.78,3.44]],0);
roundTrip(1,[[-3.77,2],[-3.77,-2.15],[-.97,-2.15]],0);
roundTrip(1,[[-4.34,2],[-1.32,2],[-1.32,6.6],...Array.from({length:36},(_,i)=>[-1.32*cos((i+1)*PI/36),6.6+1.32*sin((i+1)*PI/36)]),[1.32,2],[1.32,-6.18]],F);
roundTrip(25,[[-16,19],[-21.45,18.89],[-25.25,18.89],[-25.25,20.55],[-21,20.55]],F);
const right=[[16.035,17.8],[16.035,21.88],[17.705,21.88],[17.705,17.8]];
roundTrip(26,[[8,19.65],[13,19.65],[14.5,17.8],...right,...right,[15.13,17.8],[15.13,7.59]],2*F);
roundTrip(28,[[12.5,9.5],[8,9.5]],0);
roundTrip(34,[[26.5,50.715],[21.6,50.715],...Array.from({length:36},(_,i)=>[21.6-.73*sin((i+1)*PI/36),49.985+.73*cos((i+1)*PI/36)]),[26.5,49.255]],villaFloor);
for(let floor=1;floor<=3;floor++){
 showView(floor);
 const links=[...id('scheme').innerHTML.matchAll(/data-jump="([0-9]+)"/g)];
 assert(links.length>0);
 for(const [,index] of links){
  const s=stops[index];
  assert.equal(s.y,(floor-1)*F,s.name);
  assert(s.desc.includes(approximate),s.name);
 }
}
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
  if(t===null||abs(t-h)>.26)continue;
  const k=i*1000+j+Math.round(t*10)*1e6;
  if(seen.has(k))continue;
  seen.add(k);
  if(cells.get(Math.floor(a)*100+Math.floor(b))?.some(([X,Z,w,d,B,H])=>t+1.82>B&&t+.16<H&&abs(a-X)<w&&abs(b-Z)<d))continue;
  queue.push([i,j,t]);
  near.add(i*1000+j+Math.round(t/F)*1e6)
 }
}
for(const s of stops.filter(s=>inPalace(s.x,s.z))){
 const k=Math.round(s.x*5)*1000+Math.round(s.z*5)+Math.round(s.y/F)*1e6;
 assert([0,1,-1,1000,-1000].some(offset=>near.has(k+offset)),s.name+' unreachable')
}
Object.assign(model,{layoutWalls,F});
console.log(stops.length+' stops and round trips OK');
`,env);
if(process.argv.includes('--overlay')){
 const {layoutWalls,F}=env.model;
 const layers=[[20,'parter',2121,1757,1262,697,29.7,0],[22,'pietro',2034,1758,1173,710,29.1,F]];
 let html='<meta charset="utf-8"><title>Kontrola obrysu pałacu</title><style>body{font:18px system-ui;margin:auto;max-width:1120px}svg{width:100%}</style><h1>Porównanie z inwentaryzacją 1983</h1><p>Turkus oznacza osie ścian, pomarańcz oznacza okna. Punkt odniesienia to środek ryzalitu klatki głównej na linii fasady. Północ jest na dole.</p>';
 for(const [page,name,w,h,x,y,scale,b] of layers){
  const jpg='dokumentacja/rzuty/'+page+'-'+name+'-1983.jpg';
  html+='<h2>NID s. '+page+' • '+scale+' px/m</h2><svg viewBox="0 0 '+w+' '+h+'"><image width="'+w+'" height="'+h+'" href="'+jpg+'"/><g transform="translate('+x+' '+y+') scale('+scale+') translate(0 -6.45)" fill="none" stroke-width=".15">';
  for(const [level,side,p,f,t,win] of layoutWalls){
   if(level!==b||t<=f)continue;
   html+='<path stroke="'+(win?'#fa7110':'#00bca3')+'" d="M'+(side?p:f)+' '+(side?f:p)+'L'+(side?p:t)+' '+(side?t:p)+'"/>';
  }
  html+='<rect stroke="#00bca3" x="10.885" y="-5.665" width="5.13" height="5.21"/></g></svg>';
 }
 fs.writeFileSync(__dirname+'/../porownanie-lokalne.html',html);
}
