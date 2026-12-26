// Depth-based contact shadows. P switches to the direct renderer on older hardware.
let effects=true;
const post=new T.Scene(),eye=new T.OrthographicCamera(-1,1,1,-1,0,1);
const rt=new T.WebGLRenderTarget(1,1,{depthTexture:new T.DepthTexture(1,1,T.UnsignedIntType),samples:2});
const paint=new T.ShaderMaterial({
 uniforms:{raw:{value:rt.texture},depthMap:{value:rt.depthTexture},inv:{value:cam.projectionMatrixInverse},size:{value:new T.Vector2()},inside:{value:0}},
 vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
 fragmentShader:`
 uniform sampler2D raw;
 uniform highp sampler2D depthMap;
 uniform mat4 inv;
 uniform vec2 size;
 uniform float inside;
 varying vec2 v;
 vec3 unproject(vec2 uv){
   float d=texture2D(depthMap,uv).r;
   vec4 p=inv*vec4(uv*2.-1.,d*2.-1.,1.);
   return p.xyz/p.w;
 }
 void main(){
   vec3 color=texture2D(raw,v).rgb;
   vec3 p=unproject(v);
   vec3 N=normalize(cross(dFdx(p),dFdy(p)));
   float shade=0.;
   if(-p.z<90.){
    float angle=6.283*fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
    vec2 dir=vec2(cos(angle),sin(angle));
    float radius=clamp(.65*size.y/(-p.z),6.,size.y*.13);
    for(int j=0;j<20;j++){
     float index=(float(j)+.8)/20.;
     vec3 ray=unproject(v+dir*(1.3+radius*index*index)/size)-p;
     float l=length(ray);
     shade+=max(0.,dot(N,ray)/(l+.0001)-.087)*max(0.,1.-l*.86);
     dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
    }
    shade=clamp(shade*.167,0.,.61);
   }
   color*=1.-shade;
   color*=mix(vec3(1.055,1.055,1.055),vec3(1.25,1.218,1.18),inside);
   color*=1.08-.32*dot(v-.5,v-.5);
   color=pow(max(color,vec3(0.)),vec3(1.047));
   gl_FragColor=vec4(color,1.);
   #include <colorspace_fragment>
 }`
});
post.add(new T.Mesh(new T.PlaneGeometry(2,2),paint));
function draw(){
 if(renderer.software)return renderer.render(sc,cam);
 if(effects){
 renderer.getDrawingBufferSize(paint.uniforms.size.value);let {x:w,y:h}=paint.uniforms.size.value;
 if(rt.width!=w||rt.height!=h)rt.setSize(w,h)
 paint.uniforms.inside.value=!air&&zones.some(s=>s.x1<x&&s.x2>x&&s.z1<z&&s.z2>z&&!s.area.startsWith('Okolice')&&s.name!='Plac jeździecki'&&s.name!='Boisko wielofunkcyjne')?1:0;
 renderer.setRenderTarget(rt);renderer.render(sc,cam);renderer.setRenderTarget(null);renderer.render(post,eye)
 }else renderer.render(sc,cam)
}
