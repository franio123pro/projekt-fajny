palaceShell();plan();palaceRooms();villa();gym();internat();stables();court();park();ornaments();parkDetails();gates();doors();finish();
stop('Dziedziniec','Pałac • wejście główne',-8.52,0,36.4,-.139,.163)
stop('Hol główny','Pałac • parter',-4.34,0,5.86,-.135,.018)
stop('Błękitna Laguna','Pokój holenderski • parter',-11.78,0,3.21,1.56,-.014)
stop('Korytarz z flizami','Pałac • przy sekretariacie',-3.85,0,.49,-.05,-.012)
stop('Schody marmurowe','Pałac • ryzalit',-1.33,0,2.24,PI,.37)
stop('Sala historyczna','Pałac • piętro',1.52,F,.45,.26,.12)
stop('Biblioteka','Pałac • układ przybliżony',-11.85,0,-2.97,1.56,0)
stop('Pracownia chemiczna','Pałac • I piętro',-11.79,F,5.66,.94,-.08)
stop('Informatyka','Prawe skrzydło • I piętro',14.15,F,16.75,-.53,-.14)
stop('Willa pałacowa','Główna 2b • wejście',54,0,51,1.54,.18)
stop('Willa • wnętrze','Przykładowa sala hotelarska',29.14,0,47.7,-.93,-.06)
stop('Sala gimnastyczna','Główna 2d • siatkówka',-47.86,0,60.21,PI,.126)
stop('Boisko','Tartan i siłownia plenerowa',81.34,0,-8.13,-2.76,.02)
stop('Internat','Główna 2c • elewacja',26.5,0,74.55,-2.51,.19)
stop('Stołówka','Internat • parter',44.3,0,84.6,.089,-.04)
stop('Świetlica','Internat • parter',44.2,0,95.7,.34,-.03)
stop('Pokój internatu','Przykładowe wyposażenie',47.91,0,102.49,PI,-.11)
stop('Stajnia','Dawny folwark',-2,0,147.44,1.57,.026)
stop('Hala jeździecka','Kryta ujeżdżalnia',88,0,225.3,-2.96,.07)
stop('Plac jeździecki','Przeszkody treningowe',-.21,0,220.3,-3,-.03)
stop('Pawilon ogrodowy','Park na południe od pałacu',4.72,0,-22.2,.25,.13)
stop('Sekretariat','Parter • stolarka i wykusz',-.97,0,-3.23,-.619,.11)
stop('Lew z rogiem obfitości','Schody • półpiętro',-.71,F*(3.6+1.32*1.177)/(7.2+1.32*PI),8.31,-.54,.236)
stop('Hol na piętrze','Pałac • I piętro',1.31,F,2.56,1.42,.025)
stop('Gabinet pedagogów','Lewe skrzydło • parter',-20.47,0,22.94,2.92,-.074)
stop('Lewe skrzydło','Wejście z dziedzińca',-12.4,0,18.42,1.66,.17)
stop('Prawe skrzydło','Drewniane schody',11.7,0,19.65,-1.74,.015)
stop('Poddasze','Prawe skrzydło • II piętro',14.62,2*F,20.65,-.42,.014)
stop('Bunkier','Prawe skrzydło • parter',12.15,0,9.52,-1.57,.087)
stop('Biologia','Pałac • I piętro',-6.02,F,.26,.58,-.06)
stop('Hol przy bibliotece','Pałac • parter',-8.26,0,.24,0,.014)
stop('Przystanek','Ulica Główna • przy sali gimnastycznej',-61.64,0,50.33,-2.68,-.06)
stop('Brama szkoły','Widok w stronę pałacu',-58.03,0,41.59,-1.55,.069)
stop('Wiata','Park • przy boisku',102.92,0,10.22,-2.58,.086)
stop('Schody willi','Willa • drewniana klatka schodowa',27.31,0,49.67,1.719,.19)
stop('Matematyka','Lewe skrzydło • I piętro',-29.1,F,28.23,-.63,-.037)
stop('Gabinet pielęgniarki','Lewe skrzydło • I piętro',-19.85,F,23.24,2.77,-.16)
stop('Angielski na poddaszu','Prawe skrzydło • II piętro',14.76,2*F,15.72,-.34,-.086)
stop('Informatyka na poddaszu','Prawe skrzydło • II piętro',14.66,2*F,7.59,-.36,-.084)
stop('Pracownia językowa','Prawe skrzydło • II piętro',19.66,2*F,28.36,.63,-.12)
stop('Kafle z bliska','Korytarz przy sekretariacie',-3.32,0,-1.082,-1.83,.29)
const keys={},guide=id('guide');let x,y,z,yaw,pitch,air=false,back,look=false,tick=0,rendered=false,signal=true,readyFlag=false;
function locate(){
 let place=zones.find(q=>q.x1<=x&&x<q.x2&&q.z1<=z&&z<q.z2&&q.b<=y+.02&&y<q.b+q.h);
 let ground=(x< -54&&x> -73&&z<128)?'Ulica Główna':abs(x+4)<16&&z>6&&z<38?'Dziedziniec':x>-30&&x<22.5&&z>-5.5&&z<29.4?'Pałac':z>160?'Teren jeździecki':z>128?'Folwark':'Park szkolny';
 if(!air&&y<1&&x>105&&x<112&&z>10&&z<22)ground='Wiata';
 id('where').textContent=air?'Lot nad terenem':place?.name||ground;
 id('area').textContent=air?'Spacja ↑　 C ↓　 Shift • szybciej':place?.area||'Krzyżowice　/　PZS nr 1'
}
function jump(i){
 ({x,y,z,yaw,pitch}=stops[i]);air=false;signal=true;guide.close();swing(1);swingSides(1);locate()
}
jump(0);
stops.forEach((s,i)=>{let b=document.createElement('button');b.className='entry';b.innerHTML='<span>'+String(i+1).padStart(2,'0')+'</span>'+s.name+'<div>'+s.desc+'</div>';b.onclick=()=>jump(i);id('list').append(b)})
// Steps are sampled on the two straight runs and the turning flight.
function heightAt(a,b,h){
 if(a>=-2.58&&a<=2.58&&b>2.99&&b<9.21){
 if(b<6.6&&abs(a)<.39)return null;
 let t=b>=6.6?3.6+1.32*Math.atan2(b-6.6,-a):a<0?b-3:7.2+1.32*PI-(b-3);
 return F*t/(7.2+1.32*PI)
 }
 let vh=villaRise(a,b,h);
 if(vh!==undefined)return vh;
 return wingHeight(a,b,h)
}
function move(a,b){
 if(a< -91||a>144||b< -79||b>343)return false;
 let h=heightAt(a,b,y);
 if(h===null||abs(y-h)>.26)return false;
 if(colliders.some(([u,v,w,d,B,H])=>h+1.82>B&&h+.16<H&&abs(a-u)<w&&abs(b-v)<d))return false;
 x=a;y=h;z=b;return true
}
function menu(floorIndex=0){
 if(guide.open){guide.close();return}
 if(document.pointerLockElement)document.exitPointerLock();for(let k in keys)keys[k]=0;guide.showModal();showView(floorIndex)
}
id('go').onclick=()=>menu();id('close').onclick=()=>guide.close()
canvas.onclick=()=>{look=true;signal=true;canvas.requestPointerLock?.()?.catch(()=>{})}
onmousemove=e=>{
 if(!guide.open&&!id("more").open&&(document.pointerLockElement||e.buttons&1)){
 let speed=keys.KeyF ? .0008 : .002;
 yaw-=e.movementX*speed;pitch=T.MathUtils.clamp(pitch-e.movementY*speed,-1.49,1.49);signal=true
 }}
id('closeInfo').onclick=()=>id('more').close();
onkeydown=e=>{
 if(id('more').open){if(e.code=='KeyI')id('more').close();return}
 if(!guide.open&&e.code=='KeyI'&&!e.repeat){info();return}
 let k=e.code;
 if(k=='KeyM'&&!e.repeat){menu();return}
 if(k=='KeyL'&&!e.repeat){menu(1+(air?0:Math.min(2,Math.round(y/F))));return}
 if(guide.open)return
 keys[k]=1;
 if(e.repeat)return
 if(k=='KeyP'){effects=!effects;signal=true;
 renderer.shadowMap.enabled=effects;sx=-1000;renderer.setPixelRatio(effects?Math.min(1.45,devicePixelRatio):Math.min(.78,1080/innerWidth))}
 if(k=='KeyH')document.body.classList.toggle('clear')
 if(k=='KeyE'&&gateDistance()<6)manual=true;
 if(k=='KeyR')jump(0)
 if(k=='KeyV'){
 if(!air){back={x,y,z,yaw,pitch};x=-17;y=30;z=49;yaw=-.337;pitch=-.574}
 else ({x,y,z,yaw,pitch}=back);
 air=!air;signal=true
 }}
onkeyup=e=>keys[e.code]=0;onblur=()=>{for(let k in keys)keys[k]=0}
let sx=-1000,sz=-1000,fly;
function render(){
 cam.position.set(x,y+1.67,z);cam.rotation.set(pitch,yaw,0,'YXZ');
 cam.far=effects||air?580:102;
 sc.fog.density=effects||air?.0044:.014;
 cam.fov=keys.KeyF?27:65;cam.updateProjectionMatrix();
 if(Math.hypot(sx-x,sz-z)>26||fly!==air){
 sx=x;sz=z;fly=air;
 let r=air?152:60;
 Object.assign(sun.shadow.camera,{left:-r,right:r,bottom:-r,top:r,far:air?655:280});sun.shadow.camera.updateProjectionMatrix();
 sun.target.position.set(x,0,z);let k=air?3:1;
 sun.position.set(x-47*k,78*k,z+47*k);renderer.shadowMap.needsUpdate=true
 }
 draw();locate();
 id('hint').hidden=look||air||x!=stops[0].x||z!=stops[0].z;
 id('hint').textContent='Kliknij i rozejrzyj się　·　M otwiera listę miejsc';
 if(!air&&gateDistance()<6&&gateDistance()>3.37&&y<1&&gateAngle<.1){id('hint').hidden=false;id('hint').textContent='E　 Otwórz drzwi'}
 signal=false
}
function frame(t){
 const elapsed=(t-tick)/1000;let delta=Math.min(.09,elapsed);tick=t;
 if(!guide.open&&!id("more").open){
 swing(elapsed>.25?2:elapsed);swingSides(elapsed>.25?2:elapsed);
 let f=(keys.KeyW||0)-(keys.KeyS||0),r=(keys.KeyD||0)-(keys.KeyA||0),u=(keys.Space||0)-(keys.KeyC||0);
 let speed=(keys.ShiftLeft||keys.ShiftRight?air?39:7.5:air?14:3.1)*delta/Math.max(1,Math.hypot(f,r));
 let a=(r*cos(yaw)-f*sin(yaw))*speed,b=(-f*cos(yaw)-r*sin(yaw))*speed;
 let h=(keys.ArrowLeft||0)-(keys.ArrowRight||0),v=(keys.ArrowUp||0)-(keys.ArrowDown||0)
 yaw+=h*delta*1.61;pitch=T.MathUtils.clamp(pitch+delta*v*1.24,-1.5,1.5);
 if(air){x=T.MathUtils.clamp(x+a,-135,197);z=T.MathUtils.clamp(z+b,-160,366);y=T.MathUtils.clamp(y+u*speed,1,132)}
 else if(f||r){let n=Math.ceil(speed/.036);for(let i=0;i<n;i++){move(x+a/n,z);move(x,z+b/n)}}
 if(signal||f||r||h||v||u||cam.fov!=(keys.KeyF?27:65))render()
 }
 requestAnimationFrame(frame)
}
window.onresize=()=>{resize();if(!effects)renderer.setPixelRatio(Math.min(.78,1080/innerWidth));signal=true}
Promise.all(pending).then(()=>{render();id('loading').hidden=true;window.ready=true;requestAnimationFrame(frame)}).catch(e=>{console.error(e);id('loadtext').textContent='Nie udało się przygotować obrazu. Odśwież stronę.'})
