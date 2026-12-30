// Adaptation drawings tendered in 2018. Coordinates are aligned to the
// existing courtyard risalit. The attic IDs are drawing identifiers.
// The span of the flat ceiling is estimated to clear the broken roof slopes.
const attic = {
 level:F+19*.1684, centre:16.565, knee:4.085, flat:2.14, low:.80, high:2.88,
 near:8.35, far:27.88, walkingHalfWidth:3.15,
 northWall:17, southWall:22.385, passageX:14.52, servicesX:15.93,
 serviceSplit:20.89, serviceNorth:18.36
};
// Four bowed openings shared by the adaptation plan and the roof-framing
// drawing. Their longitudinal axes are read against the stair risalit.
const atticWindows=[
 {side:-1,z:14.18},{side:1,z:14.93},
 {side:-1,z:25.04},{side:1,z:24.27}
];
const atticGlazing={width:.90,height:.45,sill:1.70,hoodWidth:2.38};
function atticLiningHeight(x){
 return attic.level+attic.high-(attic.high-attic.low)*
  Math.max(0,abs(x-attic.centre)-attic.flat)/(attic.knee-attic.flat);
}
// The tender specifies boarding over the collar ties and a ceiling hatch
// from the corridor. The deck footprint, elevation and hatch size are estimates.
const atticHatch={x:14.94,z:19.2,width:.66,length:.82};
const atticTechnical={
 x1:attic.centre-attic.flat,x2:attic.centre+attic.flat,
 z1:attic.near,z2:attic.far,level:attic.level+attic.high+.06
};
const atticDoors=[
 {side:0,pos:attic.northWall,center:attic.passageX,hinge:-1,open:-1},
 {side:0,pos:attic.southWall,center:attic.passageX,hinge:-1,open:1},
 {side:1,pos:attic.centre,center:17.68,hinge:-1,open:-1},
 {side:1,pos:attic.servicesX,center:19.60,hinge:-1,open:-1},
 {side:1,pos:attic.servicesX,center:21.69,hinge:-1,open:-1}
];
const rightFirst={cross:10.76,corridor:13.83,north:17.03,south:22.27,southDoor:13.24};
// Keys are first-floor polygon IDs in plany/palace_first_corrected.json.
// sale.csv and USTALENIA §5 relate them to today's rooms. North is +z.
const westRooms={
 '20':{name:'Sala przy łączniku',use:'Funkcja nieustalona',type:'school',bounds:[13.68,21.65,1.8,6.51]},
 '21':{name:'Sala 22A',use:'Język angielski',type:'lang',bounds:[rightFirst.corridor,21.65,6.51,rightFirst.cross]},
 '22':{name:'Sala 22',use:'Język angielski',type:'lang',bounds:[rightFirst.corridor,21.65,rightFirst.cross,rightFirst.north]},
 '22a':{name:'Sala 21',use:'Informatyka',type:'pc',bounds:[11.48,21.65,rightFirst.south,29]}
};
const westCorridor='Korytarz przy salach 22 i 22A';
// East wing. County report confirms the storey and wing only. The WC
// partition and door within the room next to the stairs are provisional.
const eastHall={entry:20.76,partition:-24.88,sideDoor:21.05};
const eastWC={side:0,pos:20.32,center:-26.05,width:1,hinge:1,open:-1};
const westDoors=[
 {side:1,pos:rightFirst.corridor,center:8.04,hinge:-1,open:1},
 {side:1,pos:rightFirst.corridor,center:14,hinge:1,open:1},
 {side:0,pos:rightFirst.south,center:rightFirst.southDoor,hinge:1,open:1,width:.94,height:1.93}
];
const firstDoors=[...westDoors,eastWC];
// NID pp. 20 and 22 and the 2018 adaptation plan. Both flights turn
// towards the courtyard, but their approaches run in opposite directions.
// East stair measured from the adjoining walls on both NID plans.
// The count of treads and riser heights remain estimates.
const leftLower={
 start:20.10, turn:18.82, end:17.47, inner:-23.35, outer:-24.71, top:-21.14,
 runs:[5,5,9]
};
const rightLower={
 start:18.72, turn:21.02, end:22.14, inner:15.91, outer:17.13, top:13.84,
 runs:[8,3,7]
};
const atticStair={
 // Outside face 21.79 less the 38 cm masonry dimension, not the knee wall.
 topX:18.21, innerX:20.11, outerX:21.41, north:attic.serviceNorth-1.30,
 turn:attic.serviceNorth, bottom:attic.serviceNorth+1.60,
 lowerTreads:6, winders:5, upperTreads:8
};
function insideAttic(x,z){
 return abs(x-attic.centre)<=attic.walkingHalfWidth&&z>=attic.near&&z<=attic.far;
}
function atticStairHeight(x,z,h){
 if(h<F-.02)return undefined;
 const {topX,innerX,outerX,north,turn,bottom,lowerTreads,winders,upperTreads}=atticStair;
 const riser=(attic.level-F)/(lowerTreads+winders+upperTreads);
 if(x>=innerX&&x<=outerX&&z>=north&&z<=bottom){
  if(z>=turn)return F+lowerTreads*riser*(bottom-z)/(bottom-turn);
  return F+riser*(lowerTreads+winders*Math.atan2(turn-z,x-innerX)/(PI/2))
 }
 if(x>=topX&&x<innerX&&z>=north&&z<=turn){
  return F+riser*(lowerTreads+winders+upperTreads*(innerX-x)/(innerX-topX))
 }
 return undefined;
}
function lowerStairHeight(x,z,{start,turn,end,inner,outer,top,runs}){
 const [lower,winders,upper]=runs,rise=F/(lower+winders+upper);
 const u=(x-inner)/(outer-inner),v=(z-turn)/(end-turn);
 if(u>=0&&u<=1){
  const approach=(z-start)/(turn-start);
  if(approach>=0&&approach<1)return rise*lower*approach;
  if(v>=0&&v<=1)return rise*(lower+winders*Math.atan2(abs(z-turn),abs(x-inner))/(PI/2));
 }
 if(v>=0&&v<=1&&u<0&&(x-inner)/(top-inner)<=1)
  return rise*(lower+winders+upper*(x-inner)/(top-inner));
}
function winderPolygons(inner,outer,turn,end,winders){
 // Intersect each radial line from the turn's inner corner with its rectangular footprint.
 const corner=Math.atan2(abs(end-turn),abs(outer-inner));
 function turnEdge(angle){
  const length=Math.min(abs(outer-inner)/Math.cos(angle),abs(end-turn)/Math.sin(angle));
  return [inner+Math.sign(outer-inner)*length*Math.cos(angle),turn+Math.sign(end-turn)*length*Math.sin(angle)];
 }
 return Array.from({length:winders},(_,i)=>{
  const a=i*PI/2/winders,b=(i+1)*PI/2/winders;
  const outline=[[inner,turn],turnEdge(a)];
  if(a<corner&&b>corner)outline.push([outer,end]);
  outline.push(turnEdge(b));
  return outline;
 });
}
function buildLowerStair(stair){
 const {start,turn,end,inner,outer,top,runs}=stair;
 const east=stair===leftLower,dir=Math.sign(outer-inner);
 const [lower,winders,upper]=runs,rise=F/(lower+winders+upper);
 const firstGoing=(turn-start)/lower,lastGoing=(inner-top)/upper;
 const timber=east?0x94562c:0x9c6137,thickness=east?rise:.16;
 function tread(x,y,z,w,d,alongZ){
  box(x,y-thickness/2,z,w,thickness,d,timber,'wood');
  if(!east)return;
  // Ornament on the risers, retained from the film-based reconstruction.
  const a=alongZ?x:x-w/2,b=alongZ?z+d/2:z;
  box(a,y-.015,b,alongZ?w:.032,.032,alongZ?.032:d,0xd4b586,'wood');
  for(let i=-3;i<=3;i++){
   const u=a+(alongZ?i*.17:0),v=b+(alongZ?0:i*.17);
   for(const [size,color] of [[.073,ivory],[.038,burg]])
    ball(u,y-rise*.55,v,alongZ?size:.02,size,alongZ?.02:size,color);
  }
 }
 for(let i=0;i<lower;i++)
  tread((inner+outer)/2,(i+1)*rise,start+(i+.5)*firstGoing,
        abs(outer-inner),abs(firstGoing)+.007,true);
 winderPolygons(inner,outer,turn,end,winders).forEach((outline,i)=>
  prism(outline,(lower+i+1)*rise-thickness,thickness,timber,'wood'));
 for(let i=0;i<upper;i++)
  tread(inner-(i+.5)*lastGoing,(lower+winders+i+1)*rise,(turn+end)/2,
        abs(lastGoing)+.007,abs(end-turn),false);
 // Guard all edges of the well except the exit into the first-floor hall.
 const rail=(x1,z1,x2,z2)=>{
  const w=x2-x1,d=z2-z1;
  hit((x1+x2)/2,(z1+z2)/2,Math.max(abs(w),.046),Math.max(abs(d),.046),F,1.04);
  for(let i=0,n=Math.ceil(Math.hypot(w,d)/.26);i<=n;i++)
   rod(x1+w*i/n,F+.47,z1+d*i/n,.041,.94,timber,'wood');
  beam([x1,F+.99,z1],[x2,F+.99,z2],.085,timber,'wood');
 };
 rail(top,turn,inner,turn);
 rail(inner,start,inner,turn);
 rail(inner,start,outer,start);
 if(!east){
  rail(outer,start,outer,end);
  rail(top,end,outer,end);
 }
 // Treads bear on two timber strings, continued around the turn.
 const turnLow=lower*rise,turnHigh=(lower+winders)*rise;
 for(const x of [inner+dir*.045,outer-dir*.045])
  beam([x,rise-.14,start],[x,turnLow-.14,turn],.16,timber,'wood',boxGeo,.19);
 for(const z of [turn+dir*.045,end-dir*.045])
  beam([inner,turnHigh-.14,z],[top,F-.14,z],.16,timber,'wood',boxGeo,.19);
 beam([outer-dir*.045,turnLow-.14,turn],[outer-dir*.045,turnHigh-.14,end],.15,timber,'wood',boxGeo,.18);
 beam([outer-dir*.045,turnHigh-.14,end],[inner,turnHigh-.14,end],.15,timber,'wood',boxGeo,.18);
 if(east){
  // The outside follows the wall. The two open edges meet at a newel.
  const railX=inner-.064,railZ=turn-.064;
  solid(railX,(turnHigh+1)/2,railZ,.119,turnHigh+1,.119,timber,'wood');
  // Return the skirt around the winders at the wall.
  box(outer+.024,turnHigh/2,(turn+end)/2,.048,turnHigh,turn-end,timber,'wood');
  box((outer+inner)/2,turnHigh/2,end+.024,inner-outer,turnHigh,.048,timber,'wood');
  function baluster(x,z,h){
   rod(x,h+.48,z,.041,.96,timber,'wood');
   for(const y of [.22,.64,.78])ball(x,h+y,z,.08,.12,.08,timber,'wood');
  }
  for(let i=0;i<lower;i++)baluster(railX,start+i*firstGoing,i*rise);
  for(let i=1;i<=upper;i++)baluster(inner-i*lastGoing,railZ,turnHigh+i*rise);
  beam([railX,.96,start],[railX,turnLow+.96,railZ],.078,timber,'wood');
  beam([railX,turnHigh+.96,railZ],[top,F+.96,railZ],.078,timber,'wood');
  hit(railX,(start+turn)/2,.05,abs(start-turn),0,turnLow+1);
 }else{
  beam([outer,.96,start],[outer,lower*rise+.96,turn],.071,timber,'wood');
  beam([inner,(lower+winders)*rise+.96,end],[top,F+.96,end],.071,timber,'wood');
  for(let i=0;i<=lower;i++)rod(outer,.46+i*rise,start+i*firstGoing,.036,.92,timber,'wood');
 }
}
function landingSlabs({start,turn,end,inner,outer,top},x1,x2,z1,z2){
 // Coordinates run from the courtyard edge across the wing, in the
 // direction of ascent. The same void cuts both faces of the slab.
 const slabs=[[x1,x2,z1,start],[x1,inner,start,turn],
  [outer,x2,start,end],[x1,top,turn,end],[x1,x2,end,z2]];
 for(const [a,b,c,d] of slabs){
  ceiling((a+b)/2,(c+d)/2,abs(b-a),abs(d-c),F-.24,false);
  floor(Math.min(a,b),Math.max(a,b),Math.min(c,d),Math.max(c,d),F,white,'stone')
 }
}
function wingHeight(x,z,h){
 const upper=atticStairHeight(x,z,h);
 if(upper!==undefined){
  if(x>=atticStair.innerX||h>F+.26)return upper;
  // Below the upper run the visitor must fit underneath the tread.
  if(upper-.18<F+1.82)return null;
 }
 if(h>(F+attic.level)/2)return insideAttic(x,z)?attic.level:null;
 return lowerStairHeight(x,z,leftLower)??lowerStairHeight(x,z,rightLower)??Math.round(h/F)*F
}
function buildAtticStairs(){
 const {topX,innerX,outerX,north,turn,bottom,lowerTreads,winders,upperTreads}=atticStair;
 const riser=(attic.level-F)/(lowerTreads+winders+upperTreads);
 const lowerGoing=(bottom-turn)/lowerTreads;
 const upperGoing=(innerX-topX)/upperTreads;
 for(let i=0;i<lowerTreads;i++){
  const rise=(i+1)*riser;
  box((innerX+outerX)/2,F+rise-.09,bottom-(i+.5)*lowerGoing,outerX-innerX,.18,lowerGoing+.012,walnut,'wood');
 }
 winderPolygons(innerX,outerX,turn,north,winders).forEach((outline,i)=>
  prism(outline,F+(lowerTreads+i+1)*riser-.18,.18,walnut,'wood'));
 for(let i=0;i<upperTreads;i++){
  const rise=(lowerTreads+winders+i+1)*riser;
  box(innerX-(i+.5)*upperGoing,F+rise-.09,(north+turn)/2,upperGoing+.012,.18,turn-north,walnut,'wood');
 }
 // The rail and string profiles are estimates. Tie both runs together at
 // the inner newel and leave the approach at the foot of the stairs free.
 const turnLow=F+lowerTreads*riser,turnHigh=turnLow+winders*riser;
 const rail=(a,b,n)=>{
  beam(a,b,.071,walnut,'wood');
  for(let i=0;i<n;i++){
   const t=i/n;
   rod(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t-.46,a[2]+(b[2]-a[2])*t,.036,.92,walnut,'wood');
  }
 };
 rail([innerX,F+.96,bottom],[innerX,turnLow+.96,turn],lowerTreads);
 rail([innerX,turnHigh+.96,turn],[topX,attic.level+.96,turn],upperTreads);
 solid(innerX,(F+turnHigh+1)/2,turn,.105,turnHigh+1-F,.105,walnut,'wood');
 for(let i=0;i<lowerTreads;i++){
  const h=(i+1)*riser;
  hit(innerX,bottom-(i+.5)*lowerGoing,.05,lowerGoing,F,h+.96);
 }
 for(const x of [innerX+.05,outerX-.05])
  beam([x,F,bottom],[x,turnLow-.11,turn],.14,walnut,'wood',boxGeo,.19);
 for(const z of [north+.05,turn-.05])
  beam([innerX,turnHigh-.11,z],[topX,attic.level-.11,z],.14,walnut,'wood',boxGeo,.19);
 const {centre,knee,near,far,level}=attic;
 const left=centre-knee,right=centre+knee;
 // Floor pieces leave the L-shaped stairwell open.
 const ceilingY=palaceY('westCeiling')+.08; // centre of the 16 cm ceiling slab
 const slabs=[
  [left,right,near,north],[left,topX,north,turn],
  [left,innerX,turn,bottom],[left,right,bottom,far]
 ];
 for(const [a,b,c,d] of slabs){
  floor(a,b,c,d,level,0xbfb9ad,'plain');
  ceiling((a+b)/2,(c+d)/2,b-a,d-c,ceilingY,false);
 }
 for(const [a,b,c,d] of [[11.48,left,1.8,29],[right,21.65,1.8,north],
  [right,21.65,bottom,29],
  [left,right,1.8,near],[left,right,far,29]]){
  ceiling((a+b)/2,(c+d)/2,b-a,d-c,ceilingY,false);
 }
 // Part of the flight runs below the eaves. Stop the ceiling at the well,
 // return it at knee height and close its ends down to the adjacent slab.
 ceiling((right+21.65)/2,(north+bottom)/2,21.65-right,bottom-north,level+attic.low,false);
 for(const z of [north,bottom])box((right+21.65)/2,level+.29,z,21.65-right,1.02,.08,cream,'wall');
 box(21.54,level+.70,(north+bottom)/2,.11,.21,bottom-north,plaster,'wall');
}
function wingPlan(){
 for(let b of [0,F]){
 // East wing, full-width former reception room, vaulted end rooms and stair landing.
 let end=b?6.56:11.35;
 wall(0,end,-29.84,-19,b,[[-20.31,1.31]]);
 if(b)wall(0,11.38,-29.84,-21.5,b,[[-22.7,1.27]]);
 wall(0,17.29,-29.84,-19,b,[[-20.31,1.3]]);
 wall(1,-24.78,end,17.27,b,b?[[8.37],[14.12]]:[[14.4]]);
 wall(1,-21.5,end,17.27,b,b?[[8.42,1.28],[14.15,1.23]]:[[13.76]]);
 wall(0,22.3,-29.84,-19,b,[[-20.24,1.26],[-27.96,1.42]]);
 wall(1,-23.29,22.3,29.3,b,b?[]:[[25.64,1.21]]);
 wall(1,eastHall.partition,17.29,22.3,b,[[eastHall.sideDoor,1.21]]);
 if(b)wall(0,eastWC.pos,-29.84,eastHall.partition,b,[[eastWC.center,eastWC.width,'lowdoor',0,2]],plaster,F,.12);
 // The adapted part of the west wing has its own floor-to-floor height.
 const rightHeight=b?attic.level-F:F;
 wall(0,6.51,11,21.65,b,[[12.33,1.27]],plaster,rightHeight);
 if(b){
  const {corridor,cross,north,south}=rightFirst;
  // The dashed longitudinal beam in room 21 leaves 2.67 m headroom.
  // Its axis and width are estimates against the dimensioned window bays.
  const beamDepth=palaceY('westCeiling')-F-2.67;
  box(17.59,F+2.67+beamDepth/2,(south+29)/2,.29,beamDepth,29-south,cream,'wall');
  const openings=westDoors.map(({center,width=.90,height=2})=>[[center,width,'lowdoor',0,height]]);
  wall(1,13.68,1.8,6.51,b,[[4]],plaster,rightHeight);
  wall(1,corridor,6.51,cross,b,openings[0],plaster,rightHeight,.12);
  wall(0,cross,11.48,21.65,b,[[12.43,1.10]],plaster,rightHeight);
  wall(1,corridor,cross,north,b,openings[1],plaster,rightHeight,.12);
  wall(0,north,11.48,21.65,b,[[12.88,.96]],plaster,rightHeight);
  wall(0,south,11.48,21.65,b,openings[2],plaster,rightHeight);
 }else{
  wall(1,13.68,1.8,11.97,b,[[4],[9.42]]);
  wall(0,11.97,11.48,21.65,b,[[12.31,1.36]]);
  wall(1,13.68,11.97,17.36,b,[[14.8]]);
  wall(0,17.36,11.48,21.65,b,[[12.32,1.39],[20.33,1.25]]);
  wall(1,19.12,11.97,17.36,b);
  wall(0,23.41,11.48,21.65,b,[[12.34,1.38],[20.51,1.31]]);
 }
 }
 buildLowerStair(leftLower);
 buildLowerStair(rightLower);
 buildAttic();
}
function buildAttic(){
 buildAtticStairs();
 const {level,centre,knee,flat,low,high,near,far,northWall,southWall,
  passageX,servicesX,serviceSplit,serviceNorth}=attic;
 const {sill,height,width}=atticGlazing;
 const slope=(high-low)/(knee-flat);
 const lowOffset=knee-(sill-low)/slope,highOffset=knee-(sill+height-low)/slope;
 for(const side of [-1,1]){
  const kneeX=centre+side*knee,flatX=centre+side*flat;
  if(side<0)wall(1,kneeX,near,far,level,[],cream,low);
  else{
   wall(1,kneeX,near,atticStair.north,level,[],cream,low);
   wall(1,kneeX,atticStair.bottom,far,level,[],cream,low);
  }
  const a=centre+side*lowOffset,b=centre+side*(highOffset-.12);
  const openings=atticWindows.filter(window=>window.side===side).map(({z})=>({
   x1:Math.min(a,b),x2:Math.max(a,b),z1:z-width/2-.06,z2:z+width/2+.06
  }));
  pitchedPanels(Math.min(kneeX,flatX),Math.max(kneeX,flatX),near,far,
   atticLiningHeight,openings,.12,white,'wall');
 }
 const deck=atticTechnical,hatch=atticHatch;
 const hatchLeft=hatch.x-hatch.width/2,hatchRight=hatch.x+hatch.width/2;
 const hatchNear=hatch.z-hatch.length/2,hatchFar=hatch.z+hatch.length/2;
 // Build the ceiling and the OSB deck with a shared opening.
 for(const [a,b,c,d] of [[deck.x1,deck.x2,near,hatchNear],[deck.x1,deck.x2,hatchFar,far],
  [deck.x1,hatchLeft,hatchNear,hatchFar],[hatchRight,deck.x2,hatchNear,hatchFar]]){
  ceiling((a+b)/2,(c+d)/2,b-a,d-c,level+high,false);
  box((a+b)/2,deck.level-.011,(c+d)/2,b-a,.022,d-c,0xbb965f,'board');
 }
 box(hatch.x,level+high-.041,hatch.z,hatch.width-.02,.085,hatch.length-.02,0xf2eee3,'wall');
 for(const sign of [-1,1]){
  box(hatch.x+sign*hatch.width/2,level+high-.085,hatch.z,.035,.025,hatch.length+.035,0xaaa18d);
  box(hatch.x,level+high-.085,hatch.z+sign*hatch.length/2,hatch.width,.025,.035,0xaaa18d);
 }
 box(hatch.x,level+high-.10,hatch.z-.24,.085,.025,.018,slate);

 const roofHeight=x=>high-(high-low)*Math.max(0,abs(x-centre)-flat)/(knee-flat);
 function crossWall(z,left,right,hasDoor=false){
  const openingLeft=passageX-.45,openingRight=passageX+.45;
  // Clip each sloping masonry face at the real opening. The left jamb
  // extends into the sloped part of the ceiling.
  const breaks=[left,right,...[centre-flat,centre+flat].filter(x=>left<x&&x<right)];
  if(hasDoor)breaks.push(openingLeft,openingRight);
  breaks.sort((a,b)=>a-b);
  for(let i=1;i<breaks.length;i++){
   const a=breaks[i-1],b=breaks[i],mid=(a+b)/2;
   const lower=hasDoor&&mid>openingLeft&&mid<openingRight?2:0;
   const solidHeight=Math.min(roofHeight(a),roofHeight(b));
   if(!lower)wall(0,z,a,b,level,[],cream,solidHeight,.12);
   const from=lower||solidHeight;
   const panel=new T.Shape();
   panel.moveTo(a,from);panel.lineTo(b,from);
   panel.lineTo(b,roofHeight(b));panel.lineTo(a,roofHeight(a));
   if(Math.max(roofHeight(a),roofHeight(b))>from+.001)
    shape(new T.ExtrudeGeometry(panel,{depth:.12,bevelEnabled:false}),0,level,z-.06,1,1,1,cream,'wall')
  }
  if(hasDoor){
   palaceDoors.push({level,side:0,pos:z,center:passageX,w:.90,kind:'lowdoor'});
   for(const x of [openingLeft,openingRight])box(x,level+1,z,.045,2.0,.165,greyColor);
   box(passageX,level+2.03,z,.99,.065,.185,greyColor);
  }
 }
 for(const z of [near,northWall,southWall])
  crossWall(z,centre-knee,centre+knee,z!==near);
 // Two ovals light room 18. The third is above the ceiling, in the roof void.
 const end=new T.Shape();
 end.moveTo(-knee,0);end.lineTo(knee,0);end.lineTo(knee,low);
 end.lineTo(flat,high);end.lineTo(-flat,high);end.lineTo(-knee,low);end.closePath();
 const eyes=westEyes.filter(o=>eave+o.dy<level+high).map(o=>({...o,dy:eave+o.dy-level}));
 cutOvals(end,eyes);
 shape(new T.ExtrudeGeometry(end,{depth:.12,bevelEnabled:false}),centre,level,far-.06,1,1,1,cream,'wall');
 hit(centre,far,knee*2,.12,level,high);
 let start=centre-knee;
 for(const {dx,rx} of eyes){
  layoutWalls.push([level,0,far,start,centre+dx-rx,false],[level,0,far,centre+dx-rx,centre+dx+rx,true]);
  start=centre+dx+rx;
 }
 layoutWalls.push([level,0,far,start,centre+knee,false]);
 const serviceOuter=atticStair.innerX;
 // The fire door is recessed from the service-room fronts on the plan.
 const sideOpenings=x=>atticDoors.filter(d=>d.side&&d.pos===x).map(d=>[d.center,.90,'metaldoor',0,2]);
 wall(1,centre,northWall,serviceNorth,level,sideOpenings(centre),cream,high,.12);
 wall(1,servicesX,serviceNorth,southWall,level,sideOpenings(servicesX),cream,high,.12);
 for(const z of [serviceNorth,serviceSplit])crossWall(z,servicesX,serviceOuter);
 wall(1,serviceOuter,serviceNorth,southWall,level,[],cream,roofHeight(serviceOuter),.12);
}
function wingRooms(){
 pedagogy();librarySuite();greatHall();
 let east='Lewe skrzydło',west='Prawe skrzydło';
 for(let [x,u,z,v,b,name,type,wing] of [
 [-19,-11.25,-.45,6.46,F,'Pracownia chemiczna','lab'],
 [-11.25,-5.18,-5.35,1,F,'Biologia','bio'],
 [-19,-11.25,-5.35,-.45,F,'Laboratorium','lab'],
 [-29.84,-19,-5.35,-.45,F,'Pracownia krajobrazu','design',east],
 [-29.84,-19,-.45,6.56,F,'Język polski','school',east],
 [-29.84,-24.78,11.35,17.29,0,'Pracownia szkolna','school',east],
 [-29.84,-24.78,6.56,11.38,F,'Przedmioty zawodowe','log',east],
 [-29.84,-24.78,11.38,17.29,F,'Pracownia szkolna','school',east],
 [-29.84,-23.29,22.3,29.3,F,'Matematyka','school',east],
 [-23.29,-19,22.3,29.3,F,'Gabinet pielęgniarki','nurse',east],
 [13.68,19.12,11.97,17.36,0,'Przedmioty zawodowe','log',west],
 [11.48,21.65,23.41,29,0,'Zajęcia praktyczne','design',west],
 ...Object.values(westRooms).map(({bounds,name,type})=>[...bounds,F,name,type,west]),
 [attic.centre-attic.knee,attic.centre+attic.knee,attic.near,attic.northWall,attic.level,'Sala dydaktyczna • poz. 14','school',west],
 [attic.centre-attic.knee,attic.centre+attic.knee,attic.southWall,attic.far,attic.level,'Sala dydaktyczna • poz. 18','school',west]
 ]){
 if(type=='nurse'){
 zone(name,east+'　/　I piętro',x,u,z,v,b);table(-21.7,b,24.33);chair(-21.7,b,24.9);
 solid(-21.75,b+.59,27.7,2.16,.19,.85,0xb1d1cb);box(-22.4,b+.81,27.7,.58,.23,.69,white);
 for(const dx of [-.92,.92])for(const dz of [-.33,.33])
  rod(-21.75+dx,b+.25,27.7+dz,.052,.5,greyColor);
 box(-19.33,b+1.53,26.62,.081,.61,.61,white);for(let i of [1,-1])box(-19.39,b+1.53,26.62,.036,i>0?.48:.12,i>0?.12:.48,0xb33133)
 }else classroom(x,u,z,v,b,name,type,wing)
 }
 for(let [a,b] of [[1.8,6.51],[6.51,11.97]]){
 zone('Bunkier',west+'　/　Przedmioty zawodowe',13.68,21.65,a,b);
 vault(17.665,(a+b)/2,7.69,b-a-.24,2.18,.78,white,2);
 for(let j=0;j<3;j++){table(16+j*2.17,0,a+1.76);chair(16+j*2.17,0,a+2.28);screen(16+j*2.17,1.08,a+1.76)}
 }
 zone('Toaleta dostępna',east+'　/　I piętro • lokalizacja przybliżona',-29.84,eastHall.partition,17.29,eastWC.pos,F);
 // Illustrative equipment only, separate from the route to the classroom.
 floor(-29.69,eastHall.partition-.15,17.44,eastWC.pos-.07,F+.008,white,'stone');
 solid(-28.45,F+.45,17.61,.53,.9,.28,white);
 rod(-28.45,F+.14,17.92,.3,.28,white);
 ball(-28.45,F+.31,18,.46,.31,.72,white);
 ball(-28.45,F+.45,18.05,.47,.064,.66,ivory);
 ball(-28.45,F+.48,18.05,.34,.018,.49,greyColor);
 hit(-28.45,18,.46,.72,F,.5);
 for(const x of [-28.89,-28.01]){
  beam([x,F+.78,17.45],[x,F+.78,18.42],.047,greyColor);
  rod(x,F+.65,17.61,.044,.26,greyColor)
 }
 solid(-25.31,F+.77,18.46,.6,.17,.72,white);
 ball(-25.36,F+.85,18.46,.4,.024,.56,0xc3cece);
 box(-25.04,F+1.43,18.46,.03,.87,.7,0xb4cbd0,'glass');
 rod(-25.17,F+.92,18.46,.048,.2,greyColor);
 beam([-25.17,F+1,18.46],[-25.34,F+1,18.46],.045,greyColor);
 zone('Toalety',west+'　/　Parter',19.12,21.65,11.97,17.36);
 for(let j=0;j<3;j++){let z=12.4+j*1.54;box(20.67,1,z,1.57,2,.075,white);ball(20.9,.46,z+.76,.67,.29,.45,white);box(21.34,.8,z+.76,.21,.65,.43,white)}
 const {level,centre,knee,northWall,southWall,servicesX,serviceNorth,serviceSplit}=attic;
 zone('Korytarz poddasza',west+'　/　II piętro',centre-knee,servicesX,northWall,southWall,level);
 zone('Pomieszczenie gospodarcze • poz. 17',west+'　/　II piętro',servicesX,atticStair.innerX,serviceNorth,serviceSplit,level);
 zone('Pomieszczenie gospodarcze • poz. 16',west+'　/　II piętro',servicesX,atticStair.innerX,serviceSplit,southWall,level);
 zone('Korytarz poddasza',west+'　/　II piętro',servicesX,centre,northWall,serviceNorth,level);
 zone('Schody na poddasze',west+'　/　II piętro',centre,atticStair.outerX,northWall,serviceNorth,level);
 zone(westCorridor,west+'　/　I piętro',11.48,rightFirst.corridor,6.51,rightFirst.north,F);
 zone('Schody na poddasze',west+'　/　I piętro',atticStair.topX,21.65,rightFirst.north,rightFirst.south,F);
 zone('Spocznik prawej klatki',west+'　/　I piętro',9.7,21.65,rightFirst.north,rightFirst.south,F);
 for(let b of [0,F]){
 let title=b?'I piętro':'Parter';
 zone(west,title+'　/　Klatka schodowa',11.48,21.65,1.8,29,b);
 if(!b)for(const z of [17.521,23.249])box(16.48,b+1.42,z,5.53,.81,.029,0xbe9d79,'wall');
 if(!b)for(let j=0;j<3;j++)solid(18.84+j*.47,b+.34,17.83,.41,.69,.34,0xe6e1d7)
 zone(east,title+'　/　Klatka schodowa',-29.84,-19,17.29,22.3,b);
 zone("Korytarz",east+"　/　"+title,-24.78,-19,b?6.56:11.35,17.29,b);
 for(let a of [17.47,22.13]){
 box(-22.95,b+.76,a,3.54,1.49,.045,0xe5ca9e,'wall')
 if(b)for(let j=0;j<4;j++){
 let x=-24.22+j*.84;
 box(x,b+2.46,a,.51,.66,.08,burg);
 shape(quad,x,b+2.46,a+(a<19?.045:-.045),.44,.58,1,white,'portrait'+(j+4),0,a<19?0:PI)
 }
 }
 for(let z of [13,20,26])light(12.35,b,z,b===F?palaceY('westCeiling')-b-.05:F-.38)
 }

}
function mosaic(){
 mat('mosaic',drawTex(1024,(g,w)=>{
 g.fillStyle='#938575';g.fillRect(0,0,w,w);
 for(let i=0;i<16;i++)for(let j=0;j<16;j++){
 let t=65+rand()*14;
 g.fillStyle=i%8==4&&j%8==4?'#494038':'hsl(35 17% '+t+'%)';
 g.fillRect(i*64+1,j*64+1,62,62)
 }
 for(let i=0;i<130000;i++){g.fillStyle='rgba(87,66,54,.07)';g.fillRect(rand()*w,rand()*w,rand()*7,rand()*4)}
 }),3.41)
 mat('flagstone',drawTex(1024,(g,w)=>{
 g.fillStyle='#918678';g.fillRect(0,0,w,w);
 for(let i=-1;i<8;i++)for(let j=0;j<8;j++){
 let a=i*128+64*(j%2),b=128*j;
 let t=63+rand()*16;
 g.fillStyle='hsl(36 17% '+t+'%)';g.fillRect(a+1,b+1,126,126);
 if((i+2*j)%5==0){g.fillStyle='#504b43';g.fillRect(a+1,b+1,62,62)}
 if(i%3==0){g.fillStyle='#958576';g.fillRect(a,b+63,128,2);g.fillRect(a+63,b,2,128)}
 }
 for(let i=0;i<110000;i++){g.fillStyle='rgba(85,71,54,.055)';g.fillRect(rand()*w,rand()*w,rand()*11,rand()*4)}
 }),4.1)
}
function notice(x,y,z,w,h,ang=0){
 let k='notice'+Math.round(x*100)+'_'+Math.round(z*100);
 mat(k,drawTex(512,(g,W,H)=>{
 g.fillStyle='#e7e4da';g.fillRect(0,0,W,H);
 g.fillStyle='#34484a';g.font='600 15px sans-serif';g.fillText('POWIATOWY ZESPÓŁ SZKÓŁ NR 1',15,24);
 for(let j=0;j<3;j++)for(let i=0;i<5;i++){
 let u=12+i*99,v=37+92*j;g.fillStyle=pick(['#8593a1','#9d735b','#abc4d3','#e5d9bb','#92a9ae']);g.fillRect(u,v,91,67);
 for(let l=0;l<10;l++){g.fillStyle=pick(['#cdbca7','#e8d6b3','#844933','#869baa','#687660','#4c5051']);g.fillRect(u+rand()*77,v+11+rand()*38,12,17)}
 g.fillStyle='#65625b';g.fillRect(u,v+72,84,2);g.fillRect(u,v+77,53,2)
 }
 },320));
 let s=sin(ang),c=cos(ang);
 box(x,y,z,w+.095,h+.09,.045,walnut,'wood',0,ang);shape(quad,x+s*.027,y,z+c*.027,w,h,1,white,k,0,ang)
}
function lobby(){
 mosaic();
 zone('Schody marmurowe','Pałac　/　Ryzalit od dziedzińca',-2.56,2.56,3.06,10.27,0,7);
 zone('Schody marmurowe','Pałac　/　Wejście na schody',-2.56,-.39,2.17,3.06,0,.24);
 zone('Hol główny','Pałac　/　Parter',-6.3,4.81,1,6.6);
 zone('Przedsionek Laguny','Pałac　/　Parter',-11.25,-6.3,1,6.6);
 zone('Pomieszczenie przy wieży','Pałac　/　I piętro',7.6,11,-5.35,1,F);
 zone('Hol na piętrze','Pałac　/　I piętro',-11.25,11,1,6.61,F);
 zone('Błękitna Laguna','Pałac　/　Pokój holenderski',-19,-11.25,-.45,6.5);
 zone('Korytarz z flizami','Pałac　/　Przy sekretariacie',-5.22,-2,-5.35,1);
 zone('Sekretariat','Pałac　/　Parter',-2.03,4.81,-7.6,1);
 for(let [s,p,a,b,h] of [[0,1.187,-6.27,-4.76],[0,1.187,-2.77,4.79],[0,6.24,-6.22,-5.39],[0,6.24,-3.29,-2.62],[0,2.82,.11,2.53],[1,-6.106,1.2,2.69],[1,-6.106,4.58,6.21],[1,-2.74,3.02,6.3],[1,2.74,3.03,6.24],[1,4.62,1.15,2.45],[1,4.62,4.46,6.26],[0,6.23,2.69,4.71,.78]])panels(s,p,a,b,0,h||F-.32,0xa46e4a);
 for(let [s,p,u,w] of [[1,-6.11,3.64,1.88],[0,1.19,-3.77,2.08],[0,6.25,-4.32,2.15]]){
 let h=p>6?3.05:2.68;
 strip(s,p,u,(h+F-.32)/2,w,F-.32-h,.135,walnut,'wood');
 for(let i of [-1,1])strip(s,p,u+i*w*.49,h/2,.095,h,.19,walnut,'wood');
 for(let y of [h,h+.12])strip(s,p,u,y,w+.2,.08,.28,walnut,'wood')
 }
 for(let [x,z,w,d] of [[-4.46,3.73,3.54,5.25],[1,1.99,7.23,1.76],[3.64,4.51,1.92,3.11]]){
 box(x,F-.336,z,w,.071,d,0x966346,'wood');
 for(let i=0;i<4;i++)box(x,F-.439,z+d*(i/3-.5),w,.17,.13,walnut,'wood');
 box(x,F-.572,z,.17,.09,1.32,0xc0ad9d);box(x,F-.626,z,.112,.032,1.27,white,'glow')
 }
 // Vending machine on the left. The reception counter faces the main entrance.
 solid(-5.41,1.04,1.79,1.04,2.08,.84,0x961c21);box(-5.47,1.19,2.22,.866,1.52,.045,ink);
 for(let j=0;j<6;j++){
 for(let i=0;i<5;i++){
 let x=-5.79+i*.15,y=.61+j*.216;
 box(x,y,2.253,.115,.155,.05,pick([0x286a9d,0x943129,0xd18c2d,0xf5dfab,0x74923e]),'plain',0,0,(rand()-.5)*.24);
 box(x,y,2.287,.081,.017,.007,white)
 }
 box(-5.48,.514+j*.216,2.292,.8,.026,.076,greyColor)
 }
 box(-5.48,1.16,2.339,.808,1.375,.014,white,'glass');box(-5.48,.264,2.233,.73,.19,.076,ink);box(-4.99,1.4,2.234,.109,.33,.041,blue);
 textPanel(-5.46,1.938,2.271,.85,.132,'PRZEKĄSKI',0,'#ffffff','#972632')
 solid(.89,.636,2.31,2.13,1.26,.59,0xad6d32,'board');
 for(let u of [.113,.93,1.78])box(u,.642,2.62,.079,1.24,.042,burg);
 for(let h of [.11,.43,1.27])box(.89,h,2.31,2.26,.112,.73,0x924428,'wood')
 textPanel(.98,.912,2.655,.61,.233,'Informacja',0,'#47342a','#e4dfd1');
 // Blue and white vestibule with school notices
 floor(-11.25,-6.31,1,6.44,.016,white,'mosaic');
 for(let [s,p,a,b] of [[0,1.16,-11.09,-9.03],[0,1.16,-7.45,-6.45],[0,6.29,-11.1,-6.4],[1,-6.46,1.17,2.74],[1,-6.46,4.55,6.3],[1,-11.09,1.17,2.62],[1,-11.09,4.26,6.3]])strip(s,p,(a+b)/2,.77,b-a,1.46,.025,0xb7d7d6,'wall');
 notice(-8.67,1.94,1.0+5.23,2.46,1.08,PI);box(-8.67,1.34,6.09,2.61,.086,.32,walnut,'wood');
 notice(-11.024,1.95,5.31,1.17,.73,PI/2);textPanel(-11.06,2.97,3.44,1.25,.25,'Błękitna Laguna',PI/2,'#ede6d9','#3a625c');
 ceiling(-8.77,3.74,4.52,5.05,F-.394,false);ball(-8.74,F-.59,3.63,.43,.22,.43,white,'glow')
 // The upper lobby seen on leaving the stairs
 for(let [l,r] of [[-11.1,-8.79],[-7.16,.71],[2.58,8.29],[9.95,10.82]]){
 box((l+r)/2,F+.726,1.173,r-l,1.432,.031,0xe8c898,'wall');
 for(let u=l+.56;u<r-.51;u+=1.24)notice(u,F+2.9,1.203,1.04,.592)
 }
 for(let x of [-9,-5,-1,3.2,7.2,9.6]){
 light(x,F,2.1,F-.18);
 if(abs(x)>3)box(x,2*F-.308,3.71,.19,.36,5.31,white,'wall')
 }
 for(let x of [-5.62,-2.97,-.45,4.47,7.08]){
 for(let j=0;j<4;j++)box(x,F+.49,1.47+j*.097,2.38,.053,.088,walnut,'wood');
 for(let u of [-.9,.9])box(x+u,F+.24,1.6,.066,.49,.35,ink)
 }
 for(let x of [-1.6,4.11]){
 box(x,F+.821,1.26,1.28,.96,.08,white);
 for(let j=0;j<19;j++)box(x-.56+j*.062,F+.81,1.31,.037,.9,.026,ivory)
 }
 for(let j=0;j<3;j++){solid(-10.68+j*.445,F+.36,1.69,.418,.72,.44,white);box(-10.68+j*.445,F+.74,1.69,.41,.035,.43,[0x2d4466,0xdfb341,0x51534d][j])}
 for(let x of [1.65,-8,9.1]){
 for(let s of [-1,1]){
 let a=x+.74*s;box(a,F+1.26,.74,.088,2.52,.76,walnut,'wood');
 for(let y of [.53,1.36,2.15])box(a-s*.046,F+y,.74,.021,.63,.58,0x9b694a,'wood')
 }
 chain(t=>[x+.831*cos(t*PI),F+2.52+.39*sin(t*PI),1.205],22,.097,walnut,'wood')
 }
}
function passage(){
 for(let x of [-4.84,-2.35]){
 panels(0,-5.144,x-.22,x+.22,0,1.21);box(x,2.10,-5.148,.44,1.78,.065,white,'tile2');
 }
 // E1, OGROD-0. The moving leaves carry the grille (street.js).
 box(gardenDoor.x,F-.45,-5.148,2.096,.30,.061,white,'tile2');
 chain(t=>[-3.61+1.04*cos(t*PI),2.69+.312*sin(t*PI),-5.084],25,.093,walnut,'wood')
 for(let x of [-4.841,-2.357]){
 for(let w of [0,.16])box(x+w*(x< -4?1:-1),.027,-2.2,.079,.011,5.99,ink)
 for(let z of [-3.91,-.263]){
 let s=x<-4?1:-1;
 solid(x,1.106,z,.21,2.12,1.2,0xd3cdbf);
 box(x+s*.115,1.53,z,.025,1.21,1.085,0xbbc5c6,'glass');
 for(let j of [1.32,1.79]){
 box(x+s*.131,j,z,.143,.024,1.11,white);
 for(let d of [-.32,0,.32]){
 let v=z+d;rod(x+s*.146,j+.043,v,.115,.072,burg);rod(x+s*.146,j+.158,v,.026,.188,brass);
 ball(x+s*.146,j+.245,v,.125,.129,.125,brass);rod(x+s*.146,j+.306,v,.146,.021,brass)
 }
 }
 }
 }
 textPanel(-2.246,2.886,-2.15,1.17,.216,'Sekretariat',-PI/2);
 for(let z of [-.69,-3.34]){box(-3.6,F-.40,z,1.18,.093,.198,white);box(-3.6,F-.456,z,1.06,.034,.144,white,'glow')}
}
function laguna(){
 floor(-19,-11.25,-.45,6.45,.012,white,'flagstone');
 for(let x of [-17.32,-14.5]){
 for(let j of [-.4,0,.4])plant(x+j,.906,6.12,.31+rand()*.097);
 box(x,.492,6.05,1.51,.66,.125,white);
 for(let j=0;j<20;j++)box(x-.66+j*.069,.48,5.97,.047,.59,.041,ivory)
 }
 for(let z of [1.01,4.78])for(let x of z>3?[-16.44,-13.31]:[-15.94,-12.86]){
 table(x,0,z,1.29,1.12,white);
 for(let q of [-1,1])for(let s of [-1,1])box(x+.577*q,.391,z+.495*s,.093,.779,.093,white)
 for(let s of [-1,1]){
 let a=x+.938*s,col=x<-15||z>3?0x253650:0xfaf4e5;
 for(let u of [-1,1])for(let v of [-1,1])box(a+u*.181,.21,z+v*.214,.048,.42,.048,col==white?white:walnut,'board');
 box(a,.463,z,.523,.13,.61,col);box(a+s*.211,.737,z,.126,.495,.607,col,'plain',0,0,-s*.145);
 if(col==0x253650){
 for(let q of [-1,1])box(a,.57,z+q*.272,.474,.214,.09,col);
 for(let i=0;i<3;i++)for(let q of [-1,1])ball(a+s*.161,.618+i*.125,z+q*.11,.064,.03,.03,blue)
 }
 }
 }
 for(let [x,z] of [[-16.62,4.71],[-13.53,4.71],[-16.62,1.28],[-13.53,1.28]]){
 for(let j=0;j<2;j++)chain(t=>[x+(1.04+j*.046+.116*cos(8*t*TAU))*cos(t*TAU),F-.411,z+(.747+j*.046+.087*cos(8*t*TAU))*sin(t*TAU)],66,.038,white);
 }
 chandelier(-16.62,F-.31,4.66);chandelier(-16.62,F-.31,1.36);
 box(-17.863,2.273,.768,1.19,1.37,.103,white,'marble',0,.785);
 box(-17.81,2.273,.821,1.026,1.223,.049,0xafbdc4,'plain',0,.785);
 box(-17.791,2.273,.84,1.024,1.221,.019,white,'glass',0,.785);
 for(let j=0;j<3;j++){
 box(-15.87,1.29+j*.64,6.218,.71,.535,.072,white);
 box(-15.87,1.29+j*.64,6.17,.617,.453,.032,0x645b51,'grass')
 }
 for(let z of [1.94,4.97])box(-18.79,2.45,z,.082,.64,.59,0x8c785f,'board');
 for(let x of [-11.44,-18.77])chain(t=>[x,2.484+.292*sin(PI*t),3.45+.79*cos(PI*t)],18,.097,ivory);
}
function offices(){
 panels(0,-7.07,.15,2.45,0,.79);
 for(let x of [.63,1.89])plant(x,.94,-6.99,.32);
 for(let sign of [-1,1]){
  const edge=bayX+sign*1.63;
  panels(1,edge,-6.37,-5.36,0,.79);
  box(bayX+sign*1.39,.4,-6.72,.87,.79,.07,walnut,'wood',0,sign*-1)
 }
 let x=bayX,z=-5.45;
 hit(x,z,1.36,1.36,0,.86);
 for(let [w,h,y] of [[2.9,.026,.031],[2.8,.022,.053],[2.7,.022,.068],[1.58,.082,.812],[.21,.766,.42],[.66,.08,.113]])rod(x,y,z,w,h,y<.07?y==.053?ivory:0x8b3831:0x854125,y<.07?'plain':'wood');
 rod(x,.859,z,.829,.013,white);plant(x,.87,z,.416);
 for(let j=0;j<5;j++){
 let a=j*TAU/5,u=x+cos(a)*1.13,v=z+sin(a)*1.13;
 rod(u,.483,v,.51,.077,0xb27b39);box(u+.235*cos(a),.778,v+.235*sin(a),.069,.663,.496,walnut,'wood',0,-a);
 for(let s of [-1,1])for(let q of [-1,1])rod(u+s*.152,.241,v+q*.152,.042,.484,walnut,'wood')
 }
 zone('Gabinet dyrekcji','Pałac　/　Parter',4.81,11,-5.35,1);
 zone('Pokój nauczycielski','Pałac　/　Parter',4.81,11,1,6.47);
 for(let [a,b] of [[-5.22,-3.66],[-2.08,.88]])panels(1,5,a,b,0,F-.32);
 for(const [a,b] of [[-5.17,towerGround.door-.55],[towerGround.door+.55,.84]])panels(1,10.8,a,b,0,F-.32);
 for(let u of [5.67,7.99,10.12])box(u,F-.404,-2.16,.22,.21,6.18,walnut,'wood')
 table(7.92,0,-2.57,2.71,1.08);screen(7.80,1.05,-2.77);chair(7.92,0,-1.77);plant(5.71,0,-4.41,1.2);
 table(8,0,3.89,3.14,1.07);bookcase(9.12,0,1.45,2.95);
 for(let x of [6.9,7.93,9.12])chair(x,0,4.72)
}
function sculptLion(){
 const c=0xffffff;
 mats.chalk=new T.MeshLambertMaterial({emissive:0x5c5b59});
 let L=(x,y,z,w,h,d)=>ball(x,y,z,w,h,d,c,'chalk');
 for(let j=0;j<2;j++){
 let z=j?2.59:7.18,y=j?4.44:2.84;
 L(0,y,z,.49,.89,.34);
 for(let k=0;k<8;k++)for(let s of [-1,1])chain(t=>[s*(.22-.19*t)*cos(8*t),y+(.32-.22*t)*sin(8*t),z+(j?-.18:.18)+.009*k],20,.038,c)
 }
 L(0,4.03,5.78,.642,.74,1.44);
 L(0,4.07,6.29,.67,.91,.67);
 for(let i=0;i<22;i++){
 let t=TAU*i/22;
 L(.281*cos(t),4.365+.302*sin(t),6.393,.177,.205,.425)
 }
 L(0,4.4,6.589,.489,.496,.416);
 for(let s of [-1,1]){
 L(s*.205,4.591,6.51,.126,.157,.128);
 L(s*.098,4.369,6.783,.197,.126,.113);
 ball(s*.116,4.446,6.777,.042,.039,.037,0x746858);
 L(s*.249,3.753,6.521,.163,.55,.227);L(s*.231,3.549,6.667,.19,.171,.35);
 for(let j=0;j<3;j++)L(s*.225+j*.047-.046,3.512,6.822,.06,.098,.112);
 L(s*.221,4.069,5.393,.282,.431,.461)
 }
 ball(0,4.374,6.855,.099,.063,.055,0x917d69);ball(0,4.226,6.785,.185,.179,.088,0x65554a);L(0,4.131,6.763,.243,.088,.153);
 for(let i=0;i<32;i++){
 let t=i/31,w=.093+.315*t;
 let x=.093+.413*sin(t*1.93),z=6.9-.154*t;
 L(x,3.44+1.336*t,z,w,w*.69,w);
 if(i%2==0)rod(x,3.44+1.336*t,z,w+.021,.028,ivory,'chalk')
 }
 rod(.483,4.807,6.743,.456,.064,white,'chalk');
 for(let i=0;i<7;i++)L(.354+i*.044,4.049+.04*sin(i),6.963,.082,.082,.063);
 for(let s of [-1,1])for(let i=0;i<4;i++)chain(t=>[s*.216,1.56+i*.46+.17*t*cos(7*t),3.36+i*.86+.28*t*sin(7*t)],20,.045,c)
}
function librarySuite(){
 zone('Hol przy bibliotece','Pałac　/　Parter',-11.25,-5.18,-5.35,1);
 zone('Biblioteka','Pałac　/　Parter',-19,-11.25,-5.35,-.45);
 zone('Czytelnia','Pałac　/　Parter',-29.84,-19,-5.35,-.45);
 floor(-11.25,-5.18,-5.35,1,.019,white,'checker');
 ceiling(-8.16,-2.17,5.76,6,F-.32);
 box(-8.09,2.11,-5.121,2.64,1.99,.177,walnut,'wood');box(-8.09,2.11,-5.021,1.76,1.62,.054,0x902229);
 textPanel(-8.09,2.351,-4.981,1.65,.302,'POWIATOWY ZESPÓŁ SZKÓŁ',0,'#e3bf86','#902229');textPanel(-8.09,1.624,-4.981,1.52,.279,'W KRZYŻOWICACH',0,'#e3bf86','#902229');
 for(let s of [-1,1]){box(-8.09+s,2.11,-4.996,.21,1.62,.024,white);box(-8.09+1.09*s,2.11,-4.973,.096,1.62,.013,0xa31b27)}
 eagle(-8.09,2,-4.927,.48,0);
 for(let x of [-9.71,-6.54]){
 solid(x,.43,-4.2,1.13,.53,1,0x926b5b,'board');box(x,.82,-4.61,1.14,.696,.273,0xb7a388,'board');
 for(let s of [-1,1])box(x+s*.494,.625,-4.12,.191,.314,.896,0xbca18c,'board')
 }
 table(-8.13,-.25,-3.72,1.58,1.06,0x672c22);plant(-10.49,0,-4.57,.79);
 textPanel(-11.071,2.89,-2.91,1.11,.255,'Biblioteka',PI/2);
 ceiling(-15.11,-2.92,7.37,4.56,F-.303);
 for(let x of [-13.84,-16.93]){
 bookcase(x,0,-4.92,2.92);bookcase(x,0,-1.143,2.92);
 plant(x,2.46,-1.13,.45)
 }
 table(-13.33,0,-2.283,.919,1.91);chair(-12.61,0,-2.22,0x93af41);screen(-13.37,1.072,-2.621);
 for(let x of [-27.86,-24.29,-21.37])bookcase(x,0,-4.94,2.77);
 for(let x of [-28,-25.5,-23]){table(x,0,-2.541,1.77,.91);chair(x,0,-1.856);chair(x+.56,0,-1.85)}
}
function greatHall(){
 zone('Sala z kominkiem','Lewe skrzydło　/　Parter',-29.84,-19,-.45,11.35);
 ceiling(-24.53,5.43,10.57,11.16,F-.329);
 box(-24.5,F-.585,5.73,10.77,.245,.21,ivory,'wall');solid(-24.57,1.38,5.73,.454,2.76,.454,white,'stone');
 box(-24.52,1.49,-.067,2.17,2.98,.49,ivory,'marble');box(-24.52,.69,.189,1.49,1.33,.047,ink);
 for(let y of [.13,1.52,1.67,2.975])box(-24.52,y,-.015,2.5,.1,.79,white,'marble');
 for(let x of [-27.8,-21.3])for(let z of [2.4,5.39,8.38]){table(x,0,z,1.99,.91);chair(x,0,z+.674);chair(x+.66,0,z+.674)}
}
function pedagogy(){
 for(let [x,w] of [[-26.65,6.49],[-21.16,4.15]])vault(x,25.79,w,6.79,2.1,.87,white,2);
 zone('Gabinet pedagoga nr 1','Lewe skrzydło　/　Parter',-23.29,-19,22.3,29.3);
 zone('Sala pod sklepieniem','Lewe skrzydło　/　Parter',-29.84,-23.29,22.3,29.3);
 for(let x of [-21.14,-26.66])for(let z of [24,27.28]){
 rod(x,2.65,z,.025,.5,brass);ball(x,2.38,z,.362,.294,.366,white,'glow');
 table(x-.64,0,z+.26,1.74,.84);chair(x-.61,0,z+.87,ink);screen(x-.36,1.074,z+.146);
 for(let j=0;j<6;j++)box(x-.887,.829+j*.021,z+.166,.31,.019,.24,j%2?white:cream,'plain',0,j*.06)
 }
 for(let z of [24.32,26.06,27.8]){
 solid(-19.47,1.05,z,.5,2.082,1.64,0xe1b477,'board');
 box(-19.742,1.393,z,.062,1.063,1.54,0x7b715a);
 for(let i=0;i<12;i++)box(-19.798,1.182,z-.685+i*.124,.047,.565,.11,pick([0x4c655b,0x5d2739,0xefe7de,0xd4a23f]))
 box(-19.84,1.35,z,.017,1.01,1.51,white,'glass')
 }
 notice(-23.103,1.695,27.224,1.262,.895,PI/2)
}
