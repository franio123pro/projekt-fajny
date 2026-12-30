// Walkable architectural study. The furnished tour has its own scene and
// coordinates. Here every wall, window and room comes from the NID vectors.
function insideRing(a,b,poly){
 let inside=false;
 for(let i=0,j=poly.length-1;i<poly.length;j=i++){
  const [u,v]=poly[i],[w,t]=poly[j];
  if((v>b)!==(t>b)&&a<u+(w-u)*(b-v)/(t-v))inside=!inside;
 }
 return inside;
}

function measuredWalk(plans){
 const plate=[[-30.6,.5],[-1.4,.5],[-1.3,-1.35],[2.5,-1.35],[2.6,.6],
  [16,.6],[16,5.1],[13.05,5.1],[13.05,8.2],[20.15,8.2],[20.15,34.45],
  [10.5,34.45],[10.5,27.7],[9.1,27],[9.1,24.5],[10.5,24],[10.5,11.8],
  [2.4,11.8],[2.4,14],[1,15.55],[-1.2,15.55],[-2.55,14],[-2.55,13],
  [-5.6,13],[-5.6,11.5],[-20.3,11.5],[-20.3,34.55],[-30.6,34.55]];
 // Approximate straight portions and tread counts. Only the west count
 // and the shared main stair axis/radii are constrained by USTALENIA.
 const wings=[
  {inner:14.1,outer:15.23,top:12.05,start:23.85,turn:26.15,end:27.27,runs:[8,3,7]},
  {inner:-24.1,outer:-25.46,top:-21.89,start:25.48,turn:24.2,end:22.85,runs:[5,5,9]}
 ];
 const wells=wings.map(({inner,outer,top,start,turn,end})=>
  [[inner,start],[outer,start],[outer,end],[top,end],[top,turn],[inner,turn]]);
 const axis=13.1,inner=.15,outer=1.65;
 const radial=(r,i)=>[-r*cos(i*PI/12),axis+r*sin(i*PI/12)];
 const mainWell=[[-outer,12.1],...Array.from({length:13},(_,i)=>radial(outer,i)),[outer,12.1]];
 wells.push(mainWell);
 const titles={
  'HALL-0':'Hol główny','HALL-1':'Hol na piętrze','OGROD-0':'Przejście do ogrodu',
  'DELFT':'Błękitna Laguna','PORTAL':'Wejście główne','SCHODY-G':'Schody główne',
  'SCHODY-G1':'Schody główne','SCHODY-W':'Schody zachodnie','SCHODY-W1':'Schody zachodnie',
  'SCHODY-E':'Schody wschodnie','SCHODY-E1':'Schody wschodnie'
 };
 const solids=[new Map(),new Map()];
 function addSolid(level,poly){
  const xs=poly.map(p=>p[0]),zs=poly.map(p=>p[1]),grid=solids[level];
  for(let i=Math.floor(Math.min(...xs)-.2);i<=Math.max(...xs)+.2;i++)
   for(let j=Math.floor(Math.min(...zs)-.2);j<=Math.max(...zs)+.2;j++){
    const key=i*100+j;
    if(!grid.has(key))grid.set(key,[]);
    grid.get(key).push(poly);
   }
 }
 function blocked(a,b,level){
  const cell=solids[level].get(Math.floor(a)*100+Math.floor(b));
  return cell?.some(poly=>{
   if(insideRing(a,b,poly))return true;
   for(let i=0;i<poly.length;i++){
    const [u,v]=poly[i],[w,t]=poly[(i+1)%poly.length],dx=w-u,dz=t-v;
    const k=T.MathUtils.clamp(((a-u)*dx+(b-v)*dz)/(dx*dx+dz*dz||1),0,1);
    if((a-u-k*dx)**2+(b-v-k*dz)**2<.19**2)return true;
   }
   return false;
  });
 }
 const path=poly=>poly.map(([a,b])=>new T.Vector2(a,-b));
 function layer(polys,base,depth,color,material,holes=[]){
  const shapes=polys.map(poly=>new T.Shape(path(poly)));
  for(const hole of holes)shapes[0].holes.push(new T.Path(path(hole)));
  shape(new T.ExtrudeGeometry(shapes,{depth,bevelEnabled:false}),0,base,0,1,1,1,color,material,-PI/2);
 }
 function build(){
  stops.length=zones.length=0;
  floor(-100,100,-100,100,-.04,0xb7c591,'grass');
  floor(-20.45,10.6,11.5,37,-.02,white,'cob');
  layer([plate],-.18,.18,white,'stone');
  layer([plate],F-.20,.20,white,'parquet',wells);
  layer([plate],F+2.88,.18,cream,'wall');
  stop('Dziedziniec • E2','Rzuty NID • wejście główne',-4.24,0,20,0,.03);
  for(const [i,plan] of plans.entries()){
   const base=i*F,H=i?2.88:F;
   const masses=new Map();
   function masonry(poly,from,to){
    const key=from+'-'+to;
    if(!masses.has(key))masses.set(key,{from,to,polys:[]});
    masses.get(key).polys.push(poly);
   }
   for(const poly of plan.walls){
    addSolid(i,poly);
    masonry(poly,0,H);
   }
   for(const o of plan.openings){
    const [a,b]=o.center;
    masonry(o.outline,o.head,H);
    if(o.window){
     addSolid(i,o.outline);
     masonry(o.outline,0,o.sill);
     const mid=base+(o.head+o.sill)/2,h=o.head-o.sill;
     const part=(offset,y,w,height,d,c,k)=>strip(o.side,o.side?a:b,(o.side?b:a)+offset,y,w,height,d,c,k);
     part(0,mid,o.width,h,.025,0xb9d8e6,'glass');
     for(const s of [-1,0,1])part(s*o.width/2,mid,.055,h,.1,walnut,'wood');
     for(const s of [-.5,.18,.5])part(0,mid+h*s,o.width+.07,.06,.12,walnut,'wood');
    }else{
     const offset=o.side?b:a;
     for(const sign of [-1,1])strip(o.side,o.side?a:b,offset+sign*o.width/2,
      base+o.head/2,.055,o.head,.12,walnut,'wood');
     strip(o.side,o.side?a:b,offset,base+o.head-.03,o.width,.06,.12,walnut,'wood');
    }
   }
   for(const {from,to,polys} of masses.values())layer(polys,base+from,to-from,0xf1dfc2,'wall');
   for(const r of plan.rooms){
    r.index=stops.length;
    const west=i&&westRooms[r.code];
    r.title=west?west.name+' • '+west.use:titles[r.code]||'Kod '+r.code;
    const [a,b]=r.spawn;
    const main=r.code.startsWith('SCHODY-G');
    const status=r.isolated?'wejście nieustalone • tylko podgląd':r.confidence;
    stop(r.code,r.title+' • '+(i?'I piętro':'Parter')+' • '+r.area.toFixed(1)+' m² • '+status,
      main?(i?1.1:-1.1):a,main?(i?18:2)*F/20:base,main?12.6:b,main&&!i?PI:0,-.08);
    if(!r.code.startsWith('SCHODY-')){
     layer([r.outline],base+.001,.008,white,
      r.code==='HALL-0'||r.code==='OGROD-0'?'checker':r.code.includes('WC')?'stone':'parquet');
     const width=Math.min(1.2,Math.sqrt(r.area)*.28);
     box(a,base+H-(i?.045:.245),b,width,.09,.26,ivory,'glow');
    }
   }
  }
  for(const stair of wings)buildLowerStair(stair);
  for(let j=0;j<20;j++){
   const h=F*(j+1)/20;
   if(j<4||j>=16){
    const sign=j<4?-1:1;
    box(sign*.9,h-.08,12.225+.25*(j<4?j:19-j),1.5,.16,.253,white,'marble');
   }else{
    const k=j-4;
    prism([radial(inner,k),radial(outer,k),radial(outer,k+1),radial(inner,k+1)],h-.16,.16,white,'marble');
   }
  }
  rod(0,F/2+.45,axis,.30,F+.90,ivory,'marble');
  entranceDetails();
  finish();
 }
 // NID card pp. 12–13 and the school film. Keep the panelling clear of
 // the measured openings. Beam spacing and tile patterns are illustrative.
 function entranceDetails(){
  for(const z of [6.65,7.65,8.65,9.65,10.65]){
   box(-3.64,F-.30,z,6.53,.20,.16,walnut,'wood');
   box(-3.64,F-.405,z,6.53,.025,.18,0xc0955d,'oak');
  }
  for(const [a,lo,hi] of [[-6.82,6.34,7.25],[-6.82,9,10.7],[-.56,6.47,8.08],[-.56,9.49,10.87]])
   panels(1,a,lo,hi,0,1.26);
  for(const [a,lo,hi] of [[-5.62,1.15,1.52],[-5.62,2.95,5.4],[-3,1.15,1.27],[-3,2.74,5.4]]){
   panels(1,a,lo,hi,0,1.18);
   strip(1,a,(lo+hi)/2,2.08,hi-lo,1.72,.08,white,'tile2');
   strip(1,a,(lo+hi)/2,2.98,hi-lo,.08,.105,walnut,'wood');
  }
  for(const sign of [-1,1]){
   const u=-4.14+sign*1.11;
   hit(u,13.43,.53,.53,0,2.88);
   rod(u,1.44,13.43,.34,2.88,sill,'stone');
   for(const h of [.16,.34,2.59,2.77])box(u,h,13.43,.53,.15,.53,ivory,'stone');
  }
  box(-4.14,2.94,13.43,2.92,.21,.76,sill,'stone');
  chain(t=>[-4.14+.92*cos(t*PI),2.42+.37*sin(t*PI),13.29],20,.11,ivory,'stone');
  crown(-4.14,3.04,13.79,2.58);
  // Inner handrail following the ascending arc, above the E3 underpass.
  for(let i=0;i<12;i++){
   const [u,v]=radial(.25,i),[w,t]=radial(.25,i+1);
   const h=(i+5)*F/20;
   rod(u,h+.44,v,.044,.88,brass);
   beam([u,h+.88,v],[w,h+.88+F/20,t],.073,walnut,'wood');
  }
 }
 function height(a,b,h){
  if(a< -36||a>26||b< -8||b>42)return null;
  let ramp;
  if(b>=12.1&&b<=axis+outer){
   const radius=b<=axis?abs(a):Math.hypot(a,b-axis);
   if(radius<inner+.14)return null;
   if(radius<=outer){
    const step=b<=axis?(a<0?(b-12.1)*4:20-(b-12.1)*4):4+12*Math.atan2(b-axis,-a)/PI;
    ramp=step*F/20;
   }
  }
  for(const stair of wings)ramp=lowerStairHeight(a,b,stair)??ramp;
  // E3 passes under the returning flight. Resolve stacked surfaces using
  // the previous foot height, keeping a full body clear of the underside.
  if(ramp!==undefined&&h<.26&&ramp>=2.01)ramp=0;
  const level=h>F/2?1:0;
  if(ramp===undefined&&level&&(!insideRing(a,b,plate)||wells.some(w=>insideRing(a,b,w))))return null;
  const next=ramp??level*F;
  if(abs(next-h)>.26||blocked(a,b,next>F/2?1:0)||blockedByBox(a,b,next))return null;
  return next;
 }
 function current(){
  return plans[palaceFloor(y)].rooms.find(r=>insideRing(x,z,r.outline));
 }
 return {build,height,current,plans,wells};
}
function measuredMap(survey,level){
 const plan=survey.plans[level];
 id('viewTitle').textContent='Pałac • inwentaryzacja 1983';
 id('legend').hidden=true;
 id('planNote').textContent='Północ ↓   •   Kliknij pomieszczenie, aby tam przejść. I pokazuje opis i źródła. Niebieskie pola oznaczają okna, bursztynowe klatki schodowe, szare dawne WC bez potwierdzonego dojścia. Kody nie określają obecnych numerów sal.';
 const polygon=(points,fill)=>'<polygon points="'+points.join(' ')+'" fill="'+fill+'"/>';
 let svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="-32 -3 54 40" aria-label="Rzut metryczny">';
 for(const r of plan.rooms){
  const [u,v]=r.spawn;
  svg+='<g class="spot" data-jump="'+r.index+'" tabindex="0" role="button" aria-label="'+r.code+'"><title>'+r.title+' • '+r.area+' m²</title>';
  svg+=polygon(r.outline,r.isolated?'#d7c6bb':r.code.startsWith('SCHODY')?'#e7c287':'#b1d6c6');
  svg+='<text x="'+u+'" y="'+v+'" style="font-size:'+(r.area<6?.40:.59)+'px">'+r.code+'</text></g>';
 }
 for(const p of plan.walls)svg+=polygon(p,'#344643');
 for(const o of plan.openings){
  if(o.window)svg+=polygon(o.outline,'#7ab0cf');
  else if(o.entry)svg+='<text x="'+o.center[0]+'" y="'+o.center[1]+'" style="font-size:.55px">'+o.entry+'</text>';
 }
 if(!air&&palaceFloor(y)===level)svg+='<g pointer-events="none" transform="translate('+x+' '+z+') rotate('+(-yaw*180/PI)+')"><path d="M-.46 .25 L0 -1.08 L.46 .25Z" fill="#db472c" stroke="white" stroke-width=".08"/></g>';
 id('scheme').innerHTML=svg+'</svg>';
 for(const el of id('scheme').querySelectorAll('g[data-jump]')){
  el.onclick=()=>jump(Number(el.dataset.jump));
  el.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();el.onclick()}};
 }
}
