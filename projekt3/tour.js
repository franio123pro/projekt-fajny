const survey=typeof planData!=='undefined'&&planData?measuredWalk(planData):null;
if(!survey){
palaceShell();plan();palaceRooms();villa();gym();internat();stables();court();park();ornaments();parkDetails();gates();doors();finish();
}
stop('Dziedziniec','Pałac • wejście główne',-8.52,0,36.4,-.139,.163)
stop('Hol główny','Pałac • parter',-4.34,0,5.86,-.135,.018)
stop('Błękitna Laguna','Pokój holenderski • parter',-11.78,0,3.21,1.56,-.014)
stop('Korytarz z flizami','Pałac • przy sekretariacie',-3.85,0,.49,-.05,-.012)
stop('Schody marmurowe','Pałac • ryzalit',-1.33,0,2.24,PI,.37)
stop('Sala historyczna','Pałac • piętro',1.31,F,-.16,.26,.12)
stop('Biblioteka','Pałac • parter',-11.85,0,-2.97,1.56,0)
stop('Pracownia chemiczna','Pałac • I piętro',-11.79,F,5.66,.94,-.08)
function westRoomStop(code,x,z,yaw){
 const room=westRooms[code];
 room.stop=stops.length;
 stop(room.name,room.use+' • Prawe skrzydło • I piętro',x,F,z,yaw,-.08)
}
westRoomStop('22',14.48,14.01,-PI/2)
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
stop('Lew z rogiem obfitości','Schody • półpiętro',-.71,F*(mainRun+mainRadius*Math.atan2(1.71,.71))/mainSpan,8.31,-.54,.236)
stop('Hol na piętrze','Pałac • I piętro',1.31,F,2.56,1.42,.025)
stop('Gabinet pedagoga nr 1','Lewe skrzydło • parter',-20.47,0,22.94,2.92,-.074)
stop('Lewe skrzydło','Wejście z dziedzińca',-12.4,0,eastHall.entry-.58,1.66,.17)
stop('Prawe skrzydło','Drewniane schody',12.13,0,19.65,-1.74,.015)
stop('Poddasze','Prawe skrzydło • II piętro',14.50,attic.level,19.65,-.42,.014)
stop('Bunkier','Prawe skrzydło • parter',14.45,0,9.52,-1.57,.087)
stop('Biologia','Pałac • I piętro',-6.02,F,.26,.58,-.06)
stop('Hol przy bibliotece','Pałac • parter',-8.26,0,.24,0,.014)
stop('Przystanek','Ulica Główna • przy sali gimnastycznej',-61.64,0,50.33,-2.68,-.06)
stop('Brama szkoły','Widok w stronę pałacu',-58.03,0,41.59,-1.55,.069)
stop('Wiata','Park • przy boisku',102.92,0,10.22,-2.58,.086)
stop('Schody willi','Willa • drewniana klatka schodowa',27.31,0,49.67,1.719,.19)
stop('Matematyka','Lewe skrzydło • I piętro',-29.1,F,28.23,-.63,-.037)
stop('Gabinet pielęgniarki','Lewe skrzydło • I piętro',-19.85,F,23.24,2.77,-.16)
stop('Sala dydaktyczna • poz. 14','Prawe skrzydło • numeracja rysunku',14.55,attic.level,15.92,-.42,-.07)
stop('Sala dydaktyczna • poz. 18','Prawe skrzydło • numeracja rysunku',attic.centre,attic.level,23.14,PI,-.04)
stop('Schody na poddasze','Prawe skrzydło • II piętro',17.66,attic.level,17.68,-PI/2,-.58)
stop('Kafle z bliska','Korytarz przy sekretariacie',-3.32,0,-1.082,-1.83,.29)
stop('Bunkier • druga sala','Prawe skrzydło • parter',14.45,0,4,-1.57)
stop('Schody lewego skrzydła','Lewe skrzydło • parter',-23.35,0,21.79,.10,.08)
stop('Schody lewego skrzydła','Lewe skrzydło • I piętro',-20.45,F,18.14,PI/2,-.54)
stop('Schody prawego skrzydła','Prawe skrzydło • I piętro',13.08,F,21.59,-PI/2,-.38)
stop('Wykusz salonu','Pałac • I piętro',1.08,F,-6.18,PI,.03)
stop('Czytelnia','Lewe skrzydło • parter',-20.04,0,-2.8,1.57)
stop('Sala z kominkiem','Lewe skrzydło • parter',-20.2,0,3.44,1.23)
westRoomStop('20',14.21,4,-1.57)
westRoomStop('21',14.48,8.04,-PI/2)
stop('Laboratorium','Pałac • I piętro',-11.78,F,-2.9,1.57)
stop('Język polski','Lewe skrzydło • I piętro',-19.61,F,3.46,1.57)
stop('Pracownia krajobrazu','Lewe skrzydło • I piętro',-19.61,F,-2.8,1.57)
stop('Sad','Za parkiem • lokalizacja przybliżona',138,0,-103,-1.64,.08)
stop('Ogrodowa','Skrzyżowanie z Główną',-64.4,0,-186,PI,.03)
stop('Zacisze','Widok w stronę folwarku',-76,0,127,-1.69,.06)
const towerGroundStop=stops.length;
stop('Sklepiona sala wieży','Pałac • parter • układ wg NID',14.89,0,-3.56,2.02,.16)
const towerFirstStop=stops.length;
stop('Klatka wieży','Pałac • I piętro • układ wg NID',14.48,F,-3.98,2.35,.02)
westRoomStop('22a',rightFirst.southDoor,23.79,-2.14)
stop('Właz techniczny','Prawe skrzydło • sufit korytarza poddasza',14.94,attic.level,19.65,.03,1.21)
const atticApproachStop=stops.length;
stop('Schody na poddasze','Prawe skrzydło • początek na I piętrze',20.36,F,21.57,-.03,.18)
const firstCorridorStop=stops.length;
stop(westCorridor,'Prawe skrzydło • I piętro',12.46,F,16.26,-.32,-.06)
const atticUtilityStops=stops.length;
stop('Pomieszczenie gospodarcze • poz. 17','Prawe skrzydło • II piętro',17.68,attic.level,19.60,PI/2,-.08)
stop('Pomieszczenie gospodarcze • poz. 16','Prawe skrzydło • II piętro',17.68,attic.level,21.69,PI/2,-.08)
zone('Szczyt prawego skrzydła','Dziedziniec　/　Pałac',15.8,17.4,32.1,34.4,0);
stop('Szczyt prawego skrzydła','Widok z zewnątrz • owalne okna',16.565,0,33.35,0,1.10)
const eastWCStop=stops.length;
stop('Toaleta dostępna','Lewe skrzydło • I piętro',-26.11,F,19.83,.87,-.37)
const approximate='lokalizacja przybliżona';
const gardenStop=stops.length;
zone('Wejście ogrodowe E1','Pałac　/　Ogród',-5.2,-2.0,-11,-5.36);
stop('Wejście ogrodowe E1','Ogród • przejście do holu • '+approximate,gardenDoor.x,0,-9.6,PI,.10)
for(let s of stops){
 if(inPalace(s.x,s.z))s.desc+=' • '+approximate
}
function inPalace(a,b){
 return a>=-30&&a<=21.8&&b>=-8&&b<=29.5&&(b<=6.6||a<=-18.86||a>=11.34||abs(a)<2.8&&b<=10.28||a>=9.58&&abs(b-19.65)<2.30)
}
const keys={},guide=id('guide');let x,y,z,yaw,pitch,air=false,back,look=false,tick=0,rendered=false,signal=true,readyFlag=false;
function locate(){
 if(survey){
  const room=survey.current();
  id('where').textContent=air?'Widok z góry':room?room.title:'Pałac';
  id('area').textContent='Rzuty NID • '+(y>F/2?'I piętro':'Parter')+(room?' • '+room.code+' • '+room.area.toFixed(1)+' m²':'');
  return;
 }
 let place;
 for(const q of zones){
  if(q.x1<=x&&x<q.x2&&q.z1<=z&&z<q.z2&&q.b<=y+.02&&y<q.b+q.h&&(!place||q.b>place.b))place=q;
 }
 let ground=(x< -54&&x> -73&&z<128&&z> -245)?'Ulica Główna':abs(x+4)<16&&z>6&&z<38?'Dziedziniec':inPalace(x,z)?'Pałac':z>160?'Teren jeździecki':z>128?'Folwark':x< -73||x>120||z< -85?'Okolice szkoły':'Park szkolny';
 if(!air&&y<1&&x>105&&x<112&&z>10&&z<22)ground='Wiata';
 const title=air?'Lot nad terenem':place?.name||ground;
 const area=(renderer.software?'3D CPU • ':'')+(air?'Spacja ↑　 C ↓　 Shift • szybciej':place?.area||'Krzyżowice　/　PZS nr 1');
 if(title!==id('where').textContent)id('where').textContent=title;
 if(area!==id('area').textContent)id('area').textContent=area
}
function jump(i){
 ({x,y,z,yaw,pitch}=stops[i]);air=false;signal=true;guide.close();if(!survey){swing(1);swingSides(1)}locate()
}
if(survey){
 survey.build();
 id('modeLink').href='?tour';
 id('modeLink').textContent='Spacer z wyposażeniem';
 id('views').querySelectorAll('button').forEach((el,i)=>el.hidden=i>2);
 id('tourMode').textContent='Wróć do spaceru z wyposażeniem';
 id('tourMode').href='?tour';
 id('intro').textContent='Pałac • rzuty NID z 1983 r. z korektą E4 i E5. Wybierz kod pomieszczenia lub piętro. Klawisz I pokazuje ustalenia i źródła. Klawisz L otwiera plan.';
 id('about').textContent='Studium geometrii bez wyposażenia i dachu. Kody identyfikują wielokąty. Opisy odnoszą się także do późniejszych przebudów. Schody i wysokości otworów są przybliżone.';
}
jump(0);
stops.forEach((s,i)=>{let b=document.createElement('button');b.className='entry';b.innerHTML='<span>'+String(i+1).padStart(2,'0')+'</span>'+s.name+'<div>'+s.desc+'</div>';b.onclick=()=>jump(i);id('list').append(b)})
// Steps are sampled on the two straight runs and the turning flight.
function palaceFloor(y){
 return y>(F+attic.level)/2?2:Math.min(1,Math.round(y/F))
}
function heightAt(a,b,h){
 if(a>=-2.58&&a<=2.58&&b>3&&b<9.21){
 if(b<6.6&&abs(a)<.39)return null;
 let t=b>=6.6?mainRun+mainRadius*Math.atan2(b-6.6,-a):a<0?b-3:mainSpan-(b-3);
 return F*t/mainSpan
 }
 let vh=villaRise(a,b,h);
 if(vh!==undefined)return vh;
 if(a>=20&&a<=35&&b>=38&&b<=61)return Math.round(h/villaFloor)*villaFloor;
 return wingHeight(a,b,h)
}
function move(a,b){
 if(survey){
  const next=survey.height(a,b,y);
  if(next===null)return false;
  x=a;z=b;y=next;return true;
 }
 if(cornerCollision(a,b))return false;
 if(a< -176||a>260||b< -214||b>343)return false;
 let h=heightAt(a,b,y);
 if(h===null||abs(y-h)>.26)return false;
 if(blockedByBox(a,b,h))return false;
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
 if(k=='KeyL'&&!e.repeat){menu(1+(air?0:palaceFloor(y)));return}
 if(guide.open)return
 keys[k]=1;
 if(e.repeat)return
 if(k=='KeyP'){effects=!effects;signal=true;renderer.quality?.(effects);
 renderer.shadowMap.enabled=effects;sx=-1000;renderer.setPixelRatio(effects?Math.min(1.45,devicePixelRatio):Math.min(.78,1080/innerWidth))}
 if(k=='KeyH')document.body.classList.toggle('clear')
 if(k=='KeyE'&&gateDistance()<6)manual=true;
 if(k=='KeyR')jump(0)
 if(k=='KeyV'){
 if(!air){back={x,y,z,yaw,pitch};x=-21;y=38;z=59;yaw=-.32;pitch=-.514}
 else ({x,y,z,yaw,pitch}=back);
 air=!air;signal=true
 }}
onkeyup=e=>keys[e.code]=0;onblur=()=>{for(let k in keys)keys[k]=0}
let sx=-1000,sz=-1000,fly;
function render(){
 cam.position.set(x,y+1.67,z);cam.rotation.set(pitch,yaw,0,'YXZ');
 const far=effects||air?580:102,fov=keys.KeyF?27:65;
 sc.fog.density=effects||air?.0044:.014;
 if(cam.far!==far||cam.fov!==fov){
  cam.far=far;cam.fov=fov;cam.updateProjectionMatrix();
 }
 if(Math.hypot(sx-x,sz-z)>26||fly!==air){
 sx=x;sz=z;fly=air;
 let r=air?152:60;
 Object.assign(sun.shadow.camera,{left:-r,right:r,bottom:-r,top:r,far:air?655:280});sun.shadow.camera.updateProjectionMatrix();
 sun.target.position.set(x,0,z);let k=air?3:1;
 sun.position.set(x-47*k,78*k,z+47*k);renderer.shadowMap.needsUpdate=true
 }
 draw();locate();
 const distance=gateDistance();
 const gateHint=!survey&&!air&&distance<6&&distance>3.37&&y<1&&gateAngle<.1;
 const hint=id('hint'),hide=!gateHint&&(look||air||x!=stops[0].x||z!=stops[0].z);
 if(hint.hidden!==hide)hint.hidden=hide;
 if(!hide){
  const message=gateHint?'E　 Otwórz drzwi':'Kliknij i rozejrzyj się　·　M otwiera listę miejsc';
  if(hint.textContent!==message)hint.textContent=message;
 }
 signal=false
}
function frame(t){
 const elapsed=(t-tick)/1000;let delta=Math.min(.09,elapsed);tick=t;
 if(!guide.open&&!id("more").open){
 if(!survey){swing(elapsed>.25?2:elapsed);swingSides(elapsed>.25?2:elapsed)}
 let f=(keys.KeyW||0)-(keys.KeyS||0),r=(keys.KeyD||0)-(keys.KeyA||0),u=(keys.Space||0)-(keys.KeyC||0);
 let speed=(keys.ShiftLeft||keys.ShiftRight?air?39:7.5:air?14:3.1)*delta/Math.max(1,Math.hypot(f,r));
 let a=(r*cos(yaw)-f*sin(yaw))*speed,b=(-f*cos(yaw)-r*sin(yaw))*speed;
 let h=(keys.ArrowLeft||0)-(keys.ArrowRight||0),v=(keys.ArrowUp||0)-(keys.ArrowDown||0)
 yaw+=h*delta*1.61;pitch=T.MathUtils.clamp(pitch+delta*v*1.24,-1.5,1.5);
 if(air){x=T.MathUtils.clamp(x+a,-254,335);z=T.MathUtils.clamp(z+b,-240,366);y=T.MathUtils.clamp(y+u*speed,1,132)}
 else if(f||r){let n=Math.ceil(speed/.036);for(let i=0;i<n;i++){move(x+a/n,z);move(x,z+b/n)}}
 if(signal||f||r||h||v||u||cam.fov!=(keys.KeyF?27:65))render()
 }
 requestAnimationFrame(frame)
}
window.onresize=()=>{resize();if(!effects)renderer.setPixelRatio(Math.min(.78,1080/innerWidth));signal=true}
Promise.all(pending).then(()=>{render();id('loading').hidden=true;window.ready=true;requestAnimationFrame(frame)}).catch(e=>{console.error(e);id('loadtext').textContent='Nie udało się przygotować obrazu. Odśwież stronę.'})
