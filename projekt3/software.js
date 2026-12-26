// Canvas 2D fallback. Project the same meshes, including moving doors, with
// reciprocal depth so intersecting walls and near-plane cuts remain solid.
function softwareRenderer(){
 const canvas=document.createElement('canvas'),ctx=canvas.getContext('2d',{alpha:false});
 let W,H,frame,depth,focal,view,light;
 const near=.045,world=new T.Matrix4(),instance=new T.Matrix4(),mv=new T.Matrix4();
 const bounds=new T.Sphere(),frustum=new T.Frustum(),tint=new T.Color();
 const simpleBall=new T.IcosahedronGeometry(.5),simpleRod=new T.CylinderGeometry(.5,.5,1,6);
 const tones={parquet:0xbc916b,board:0xcbac8c,wood:0xcbab90,oak:0xa98260,
  grass:0x84a870,cob:0xb8b7b2,stone:0xe1dcd1,roof:0xb5bfd0,sand:0xd9cdb5};
 const colors=new Map(Object.entries(tones).map(([k,c])=>[k,new T.Color(c)]));
 function setSize(w,h){
  const scale=Math.min(1,Math.sqrt((effectsEnabled?460000:180000)/(w*h)));
  W=canvas.width=Math.max(1,Math.round(w*scale));H=canvas.height=Math.max(1,Math.round(h*scale));
  canvas.style.width=w+'px';canvas.style.height=h+'px';
  frame=ctx.createImageData(W,H);depth=new Float32Array(W*H)
 }
 let effectsEnabled=true;
 function span(y,a,b,c,d,r,g,blue){
  if(a>c){let x=a;a=c;c=x;x=b;b=d;d=x}
  const start=Math.max(0,Math.ceil(a)),end=Math.min(W,Math.ceil(c));
  if(start>=end)return;
  const step=(d-b)/(c-a),data=frame.data;
  let z=b+(start-a)*step;
  for(let i=y*W+start,last=y*W+end;i<last;i++,z+=step){
   if(z<=depth[i])continue;
   depth[i]=z;data[4*i]=r;data[4*i+1]=g;data[4*i+2]=blue
  }
 }
 function triangle(a,b,c,r,g,blue){
  if(a.y>b.y){let p=a;a=b;b=p}
  if(b.y>c.y){let p=b;b=c;c=p}
  if(a.y>b.y){let p=a;a=b;b=p}
  const start=Math.max(0,Math.ceil(a.y)),end=Math.min(H,Math.ceil(c.y));
  for(let y=start;y<end;y++){
   const u=y<b.y?a:b,v=y<b.y?b:c;
   const t=(y-a.y)/(c.y-a.y),s=(y-u.y)/(v.y-u.y);
   span(y,a.x+t*(c.x-a.x),a.z+t*(c.z-a.z),u.x+s*(v.x-u.x),u.z+s*(v.z-u.z),r,g,blue)
  }
 }
 const points=[],poly=Array.from({length:4},()=>V()),normal=V(),edge=V();
 function face(a,b,c,double){
  if(a.z<near&&b.z<near&&c.z<near)return;
  normal.subVectors(b,a).cross(edge.subVectors(c,a));
  // Camera space has been reflected so positive Z points forward.
  if(!double&&normal.dot(a)<=0)return;
  let count=0;
  function clip(p,q){
   if((p.z>=near)!=(q.z>=near))poly[count++].lerpVectors(p,q,(near-p.z)/(q.z-p.z));
   if(q.z>=near)poly[count++].copy(q)
  }
  clip(c,a);clip(a,b);clip(b,c);
  let min=W,max=0;
  for(let i=0;i<count;i++){
   const p=poly[i];p.z=1/p.z;p.x=W/2+focal*p.x*p.z-.5;p.y=H/2-focal*p.y*p.z-.5;
   min=Math.min(min,p.x);max=Math.max(max,p.x)
  }
  if(min>=W||max<=0)return;
  const shade=255*(.78+.22*normal.normalize().dot(light));
  for(let i=2;i<count;i++)triangle(poly[0],poly[i-1],poly[i],shade*tint.r,shade*tint.g,shade*tint.b)
 }
 function mesh(obj){
  if(!obj.isMesh)return;
  const k=obj.userData.surface;
  if(['shade','glass','sunlit'].includes(k))return;
  let geo=obj.geometry;
  if(geo===round||geo===leafBlob)geo=simpleBall;
  if(geo===cyl)geo=simpleRod;
  if(!geo.boundingSphere)geo.computeBoundingSphere();
  const pos=geo.attributes.position,ix=geo.index?.array;
  while(points.length<pos.count)points.push(V());
  for(let i=0,n=obj.isInstancedMesh?obj.count:1;i<n;i++){
   if(obj.isInstancedMesh){
    obj.getMatrixAt(i,instance);world.multiplyMatrices(obj.matrixWorld,instance)
   }else world.copy(obj.matrixWorld);
   bounds.copy(geo.boundingSphere).applyMatrix4(world);
   if(!frustum.intersectsSphere(bounds))continue;
   mv.multiplyMatrices(view,world);
   if(obj.instanceColor)obj.getColorAt(i,tint);else tint.copy(obj.material.color);
   if(colors.has(k))tint.multiply(colors.get(k));
   tint.convertLinearToSRGB();
   for(let j=0;j<pos.count;j++){
    const p=points[j].fromBufferAttribute(pos,j).applyMatrix4(mv);p.z=-p.z
   }
   const double=obj.material.side===T.DoubleSide;
   if(ix)for(let j=0;j<ix.length;j+=3)face(points[ix[j]],points[ix[j+1]],points[ix[j+2]],double);
   else for(let j=0;j<pos.count;j+=3)face(points[j],points[j+1],points[j+2],double)
  }
 }
 function render(scene,camera){
  camera.updateMatrixWorld();scene.updateMatrixWorld();view=camera.matrixWorldInverse;
  focal=H*.5*camera.projectionMatrix.elements[5];
  frustum.setFromProjectionMatrix(mv.multiplyMatrices(camera.projectionMatrix,view));
  light=V(-.45,.82,.39).transformDirection(view);light.z*=-1;
  depth.fill(0);
  const data=frame.data;
  for(let i=0;i<data.length;i+=4){
   const t=i/data.length;data[i]=129+110*t;data[i+1]=184+63*t;data[i+2]=221+30*t;data[i+3]=255
  }
  scene.traverseVisible(mesh);ctx.putImageData(frame,0,0)
 }
 return {software:true,domElement:canvas,shadowMap:{},setSize,render,
  setPixelRatio(){},quality(value){effectsEnabled=value;setSize(innerWidth,innerHeight)}}
}
