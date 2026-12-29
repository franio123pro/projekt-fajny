import * as THREE from 'three'
export const U = { t: { value: 0 } }
let dane, ren, baza, cache = {}, tx = {}, lm = {}, envT, roz
const TL = new THREE.TextureLoader()
function tex(n, kol) { const k = n + kol; if (tx[k]) return tx[k]; const t = tx[k] = TL.load(import.meta.env.BASE_URL + 'tex/' + n + '.webp'); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (kol) t.colorSpace = THREE.SRGBColorSpace; return t }
export function ustaw(d, r, D) { dane = d; ren = r; baza = D; for (const a in d.atlas) if (d.atlas[a]) { const t = lm[a] = TL.load(D + 'lm_' + a + '.webp'); t.flipY = false; t.channel = 1; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter } }
const BEZ_N = new Set(['flizy_pas', 'ksiazki', 'podstopnica', 'liscie', 'igly', 'krata', 'sztandar'])
const SWAY = 'vec3 pI=(instanceMatrix*vec4(position,1.)).xyz;transformed+=normal*.035*sin(uT*1.3+pI.x*.7+pI.y*.9)+vec3(.04,0.,.03)*sin(uT*.8+pI.z*.4)*smoothstep(2.,10.,position.y);'
/** Światło rozproszone pochodzi z wypalenia (atlas albo wierzchołki), słońce z mapy cieni, odbicia z nieba przygaszone jasnością miejsca. */
export function material(n, a) {
  const k = n + '|' + a; if (cache[k]) return cache[k]
  const d = dane.mat[n] || { k: [1, 0, 1] }, o = { color: new THREE.Color(...d.k), roughness: d.t ? (d.r ?? 1) : (d.r ?? .6), metalness: d.m || 0 }
  if (d.t) { o.map = tex(d.t + '_c', true); if (!BEZ_N.has(d.t)) { o.normalMap = tex(d.t + '_n', false); o.normalScale = new THREE.Vector2(1, 1) } else o.roughness = d.r ?? .7 }
  const f = d.f; if (f === 'szklo') Object.assign(o, { transparent: true, opacity: .16, depthWrite: false, color: new THREE.Color(.5, .56, .58), roughness: .03, side: 2 })
  if (f === 'witraz') Object.assign(o, { emissive: new THREE.Color(...d.k), emissiveIntensity: .9 }); if (f === 'swieci') Object.assign(o, { emissive: new THREE.Color(1, .93, .8), emissiveIntensity: 2.6 }); if (f === 'ekran') Object.assign(o, { emissive: new THREE.Color(.08, .14, .24), emissiveIntensity: .6 }); if (f === 'znak') Object.assign(o, { emissive: new THREE.Color(.0, .2, .08), emissiveIntensity: .4 })
  if (f === 'alfa' || (f === 'lisc' && d.t)) Object.assign(o, { alphaTest: .42, side: 2 }); if (n === 'liscie' || n === 'igly') { o.roughness = .75 }
  const m = cache[k] = new THREE.MeshStandardMaterial(o); m.name = n; const atl = a && a !== 'drzewo' ? a : null, tryb = atl ? 'A' : a === 'drzewo' ? 'D' : 'V', teren = n === 'teren', lisc = f === 'lisc', nz = !!o.normalMap
  m.envMap = envT; m.envMapIntensity = 1
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uT: U.t, uMx: { value: atl ? (dane.atlas[atl] || .7) : dane.mxV } }); if (atl) s.uniforms.uLm = { value: lm[atl] || null }
    if (teren) Object.assign(s.uniforms, { sA: { value: splat('splat_a.png') }, sB: { value: splat('splat_b.png') } }, Object.fromEntries(['bruk', 'ziemia', 'asfalt', 'sciolka'].flatMap(q => [['c_' + q, { value: tex(q + '_c', true) }], ['n_' + q, { value: tex(q + '_n', false) }]])))
    let v = s.vertexShader, g = s.fragmentShader
    v = v.replace('#include <common>', `#include <common>\nvarying vec3 vSw;varying vec3 vPz;uniform float uT;${tryb === 'A' ? 'attribute vec2 uv1;varying vec2 vLm;' : ''}${tryb === 'V' ? 'attribute vec4 color;' : ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n${lisc && tryb === 'D' ? SWAY : ''}`)
      .replace('#include <project_vertex>', `#include <project_vertex>\nvec4 pz=vec4(transformed,1.);\n#ifdef USE_INSTANCING\npz=instanceMatrix*pz;\n#endif\nvPz=(modelMatrix*pz).xyz;${tryb === 'A' ? 'vLm=uv1;' : ''}${tryb === 'V' ? 'vSw=color.rgb;' : tryb === 'D' ? 'vSw=vec3(clamp(.35+position.y*.05,0.,1.));' : ''}`)
    g = g.replace('#include <common>', `#include <common>\nvarying vec3 vSw;varying vec3 vPz;uniform float uMx;vec3 gSw;${tryb === 'A' ? 'varying vec2 vLm;uniform sampler2D uLm;' : ''}${teren ? 'uniform sampler2D sA,sB,c_bruk,c_ziemia,c_asfalt,c_sciolka,n_bruk,n_ziemia,n_asfalt,n_sciolka;vec4 wT;vec3 nT;' : ''}`)
    if (teren) g = g.replace('#include <map_fragment>', TEREN).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(.95,nT.b,.8);').replace('#include <normal_fragment_maps>', 'vec3 mN=vec3((nT.xy*2.-1.)*1.1,1.);normal=normalize((viewMatrix*vec4(normalize(vec3(mN.x,1.,-mN.y)),0.)).xyz);')
    else if (nz) g = g.replace('#include <roughnessmap_fragment>', 'vec4 nTex=texture2D(normalMap,vNormalMapUv);float roughnessFactor=clamp(roughness*nTex.b,.03,1.);').replace('#include <normal_fragment_maps>', 'vec3 mapN=vec3(nTex.xy*2.-1.,0.);mapN.z=sqrt(max(.05,1.-dot(mapN.xy,mapN.xy)));normal=normalize(tbn*mapN);')
    if (lisc) g = g.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal=normalize(vNormal);')
    g = g.replace('#include <lights_fragment_maps>', `${tryb === 'A' ? (dane.atlas[atl] ? 'gSw=texture2D(uLm,vLm).rgb;' : 'gSw=vec3(.75+.25*geometryNormal.x);') : 'gSw=vSw;'}
${tryb === 'D' ? 'vec3 eI=vec3(2.0,2.4,2.3)*gSw*(.62+.38*inverseTransformDirection(normal,viewMatrix).y);' : 'vec3 eI=gSw*gSw*uMx*PI;'}
irradiance=eI;float jas=dot(eI,vec3(.3,.6,.1));
${tryb === 'D' ? 'radiance=eI/PI*.6;' : 'radiance=eI/PI;if(material.roughness<.62){radiance=getIBLRadiance(geometryViewDir,geometryNormal,material.roughness)*clamp(jas/2.2,0.,1.);vec3 rW=inverseTransformDirection(reflect(-geometryViewDir,geometryNormal),viewMatrix);radiance=mix(radiance,mix(eI/PI,radiance,smoothstep(-.1,.3,rW.y)),1.-smoothstep(1.2,2.4,jas));radiance=mix(radiance,eI/PI,smoothstep(.5,.62,material.roughness));}'}`)
    if (lisc) g = g.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n#if NUM_DIR_LIGHTS>0\n{vec3 lD=directionalLights[0].direction;float tr=max(0.,dot(-normal,lD))*.55+pow(max(0.,dot(-geometryViewDir,lD)),6.)*.35;reflectedLight.directDiffuse+=directionalLights[0].color*tr*gCien*diffuseColor.rgb*vec3(1.,1.15,.5)*RECIPROCAL_PI;}\n#endif').replace('#include <lights_fragment_begin>', '#include <lights_fragment_begin>\nfloat gCien=1.;\n#if defined(USE_SHADOWMAP)&&NUM_DIR_LIGHT_SHADOWS>0\n{DirectionalLightShadow dS=directionalLightShadows[0];gCien=getShadow(directionalShadowMap[0],dS.shadowMapSize,dS.shadowIntensity,dS.shadowBias,dS.shadowRadius,vDirectionalShadowCoord[0]);}\n#endif')
    s.vertexShader = v; s.fragmentShader = g
  }
  m.customProgramCacheKey = () => [tryb, atl ? !!dane.atlas[atl] : 0, teren, lisc, nz, f, d.t ? 1 : 0].join('_')
  m.shadowSide = 2
  return m
}
const TEREN = `vec2 uS=(vec2(vPz.x,-vPz.z)-vec2(24.,18.))/256.+.5;vec4 a_=texture2D(sA,uS),b_=texture2D(sB,uS);if(uS.x<0.||uS.x>1.||uS.y<0.||uS.y>1.){a_=vec4(0.);b_=vec4(0.);}
vec2 p_=vec2(vPz.x,-vPz.z);vec3 cG=texture2D(map,p_/2.3).rgb*mix(vec3(.82,.9,.75),vec3(1.12,1.05,.9),texture2D(map,p_/31.).g*2.2);vec3 nG=texture2D(normalMap,p_/2.3).rgb;
#define WAR(w,c,n,k) if(w>.004){cG=mix(cG,texture2D(c,p_/k).rgb,w);nG=mix(nG,texture2D(n,p_/k).rgb,w);}
WAR(b_.r,c_sciolka,n_sciolka,2.1) WAR(b_.g,c_ziemia,n_ziemia,3.7) WAR(a_.g,c_ziemia,n_ziemia,2.7) WAR(a_.b*0.+a_.r*0.,c_ziemia,n_ziemia,1.) WAR(a_.b,c_asfalt,n_asfalt,3.) WAR(a_.r,c_bruk,n_bruk,1.6)
nT=nG;diffuseColor.rgb*=cG;`
function splat(n) { const t = TL.load(baza + n); t.flipY = true; t.anisotropy = 8; return t }
/** niebo z chmurami: tło, odbicia i mgła */
export function niebo(sc, r, SD) {
  const m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { sd: { value: SD } }, vertexShader: 'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}', fragmentShader: `varying vec3 d;uniform vec3 sd;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<6;i++){s+=a*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
void main(){vec3 v=normalize(d);float y=max(v.y,0.);vec3 c=mix(vec3(.80,.88,.97),vec3(.42,.60,.90),smoothstep(0.,.35,y));c=mix(c,vec3(.16,.32,.70),smoothstep(.25,1.,y));float s=max(0.,dot(v,sd));c+=vec3(1.,.85,.6)*(pow(s,8.)*.18+pow(s,90.)*.5)+vec3(1.,.95,.85)*smoothstep(.99955,.9998,s)*30.;
if(v.y>.015){vec2 p=v.xz/(v.y+.12)*1.25;float w=fb(p+fb(p*1.9)*.55);float k=smoothstep(.46,.78,w)*smoothstep(.015,.16,v.y);float g=fb(p+sd.xz*.14+fb(p*1.9)*.55);vec3 ch=mix(vec3(1.35,1.32,1.26),vec3(.62,.67,.76),clamp((g-.42)*2.3,0.,1.));c=mix(c,ch,k*.92);}
if(v.y<0.)c=mix(vec3(.80,.88,.97),vec3(.10,.115,.07),smoothstep(0.,-.12,v.y));gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` })
  const k = new THREE.Mesh(new THREE.SphereGeometry(400, 48, 32), m); k.frustumCulled = false; k.renderOrder = -1; k.name = 'niebo'
  const s2 = new THREE.Scene(); m.toneMapped = false; s2.add(k); const p = new THREE.PMREMGenerator(r); envT = p.fromScene(s2, 0, .1, 500).texture; m.toneMapped = true; m.needsUpdate = true; sc.add(k); sc.fog = new THREE.FogExp2(new THREE.Color(.74, .82, .90), .0016)
}
