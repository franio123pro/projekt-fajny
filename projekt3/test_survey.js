assert.equal(stops.length,70);
assert.equal(survey.plans[1].rooms.find(r=>r.code==='22a').title,'Sala 21 • Informatyka');
assert.equal(survey.plans.flatMap(f=>f.openings).filter(o=>o.window).length,94);
for(const [i,s] of stops.entries()){
 jump(i);
 assert(move(x,z),'blocked spawn '+s.name);
 if(i)assert.equal(survey.current()?.code,s.name);
}
for(const i of [1,2]){
 showView(i);
 assert.equal(id('scheme').innerHTML.match(/data-jump=/g).length,i===1?37:32);
}
for(const o of survey.plans[0].openings.filter(o=>o.entry)){
 const [a,b]=o.center;
 let bad=false;
 for(let j=-.58;j<=.58;j+=.02){
  if(survey.height(a+(o.side?j:0),b+(o.side?0:j),0)===null)bad=true;
 }
 assert.equal(bad,['E4','E5'].includes(o.entry),o.entry);
}
function route(points,level=0){
 [x,z]=points[0];y=0;
 for(const [a,b] of points){
  const u=x,v=z,n=Math.ceil(Math.hypot(a-x,b-z)/.025);
  for(let i=1;i<=n;i++)assert(move(u+(a-u)*i/n,v+(b-v)*i/n),'blocked at '+[x,y,z]+' to '+[a,b]);
 }
 assert(abs(y-level)<.01,'wrong floor');
 for(let j=points.length-2;j>=0;j--){
  const [a,b]=points[j],u=x,v=z,n=Math.ceil(Math.hypot(a-x,b-z)/.025);
  for(let i=1;i<=n;i++)assert(move(u+(a-u)*i/n,v+(b-v)*i/n),'return at '+[x,y,z]);
 }
 assert(abs(y)<.01);
}
route([[-4.12,18],[-4.12,12.5],[-4.27,10],[-4.3,4],[-4.255,-1]]);
route([[4,13.33],[1.3,13.33],[1.3,10]]);
route([[-1,10],[-1,13.1],...Array.from({length:48},(_,i)=>[-cos((i+1)*PI/48),13.1+sin((i+1)*PI/48)]),[1,10]],F);
route([[14.65,23.60],[14.65,26.15],...Array.from({length:24},(_,i)=>[14.1+.55*cos((i+1)*PI/48),26.15+.55*sin((i+1)*PI/48)]),[11.7,26.70]],F);
route([[-24.78,26],[-24.78,24.2],...Array.from({length:24},(_,i)=>[-24.1-.68*cos((i+1)*PI/48),24.2-.68*sin((i+1)*PI/48)]),[-21.45,23.52]],F);
sc.updateMatrixWorld(true);
for(const [a,b] of [[1.24,13.33],[1.24,12.58],[1.24,11.3]]){
 const ray=new T.Raycaster(V(a,.04,b),V(0,1,0),0,4);
 const ceiling=ray.intersectObjects(sc.children,true)[0];
 assert(ceiling&&ceiling.point.y>1.82,'low passage E3 '+ceiling?.point.y);
}
for(const i of [0,5,12,56]){
 jump(i);
 render();
 if(renderer.software)assert(new Set(pixels).size>30,'empty frame '+i);
}
console.log('Six entrances, three stairs, underpass and rendered views OK');

const seen=new Set(),queue=[[-41,180,0]];
for(const [u,v,h] of queue){
 for(const [a,b] of [[u-1,v],[u+1,v],[u,v-1],[u,v+1]]){
  const key=(a+400)*1000+b+100+Math.round(h*12)*1000000;
  if(seen.has(key))continue;
  const t=survey.height(a/10,b/10,h);
  if(t===null)continue;
  seen.add(key);queue.push([a,b,t]);
 }
}
const missing=[];
for(const s of stops){
 if(!queue.some(([a,b,h])=>Math.abs(h-s.y)<.2&&Math.hypot(a/10-s.x,b/10-s.z)<.25))missing.push(s.name);
}
assert.deepEqual(missing.sort(),['WC-0A','WC-0B','WC-0C']);
console.log('69 rooms checked, 66 reachable from courtyard, three historical WCs isolated');
