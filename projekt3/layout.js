// Plan of this reconstruction, generated from the same openings as the 3D walls.
function showView(which){
 const technical=which===4;
 const viewButtons=id('views').querySelectorAll('button');
 viewButtons.forEach((v,i)=>{v.classList.toggle('active',i===which);v.setAttribute('aria-pressed',String(i===which))});
 guide.scrollTop=0;
 id('viewTitle').textContent=which?'Plan pałacu w modelu':'Wybierz miejsce';
 id('planbox').hidden=!which;id('allStops').hidden=!!which;
 if(!which)return;
 if(survey)return measuredMap(survey,which-1);
 id('scheme').hidden=false;
 id('legend').hidden=technical;
 const upper=which===3,b=technical?atticTechnical.level:upper?attic.level:(which-1)*F;
 const viewBox=upper||technical?'8 6 17 25':'-32 -9 56 41';
 let svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="'+viewBox+'" role="group" aria-label="Rzut pomieszczeń w modelu">';
 function rect(a,z,w,d,c,r=0){svg+='<rect x="'+a+'" y="'+z+'" width="'+w+'" height="'+d+'" fill="'+c+'" rx="'+r+'"/>'}
 function label(x,z,rows,w,kind='',h=.965){
 let names=rows.split('|');
 for(let [i,line] of names.entries()){
 let sz=h;
 let len=Math.min(w,line.length*sz*.51);
 svg+='<text x="'+x+'" y="'+(z+(i-(names.length-1)/2)*sz*1.17)+'" class="'+kind+'" textLength="'+len+'" lengthAdjust="spacingAndGlyphs" style="font-size:'+sz+'px">'+line+'</text>'
 }
 }
 function region(a,z,c,d,title,stopIndex=-1,offset=0){
 let w=c-a,h=d-z,active=stopIndex>=0;
 if(active)svg+='<g class="spot" data-jump="'+stopIndex+'" tabindex="0" role="button" aria-label="Przejdź do miejsca '+stops[stopIndex].name+'"><title>'+stops[stopIndex].name+' • '+approximate+'</title>';
 rect(a+.11,z+.11,w-.22,h-.22,active?'#b1d6c6':'#e0d9c9',.154);
 label(a+w/2+offset,z+h/2,title,w-.62);
 if(active)svg+='</g>'
 }
 function drawAtticStairs(){
  const {topX,innerX,outerX,north,turn,bottom,lowerTreads,winders,upperTreads}=atticStair;
  if(upper)svg+='<clipPath id="atticWell"><rect x="'+topX+'" y="'+north+'" width="'+(attic.centre+attic.knee-topX)+'" height="'+(bottom-north)+'"/></clipPath>';
  svg+='<g class="spot" data-jump="'+(upper?39:atticApproachStop)+'" tabindex="0" role="button" aria-label="Schody na poddasze"'+(upper?' clip-path="url(#atticWell)"':'')+'>';
  svg+='<path d="M'+topX+' '+north+'H'+outerX+'V'+bottom+'H'+innerX+'V'+turn+'H'+topX+'Z" fill="#b1d6c6"/>';
  function line(a,c,f,t){
   svg+='<path d="M'+a+' '+c+'L'+f+' '+t+'" fill="none" stroke="#527c70" stroke-width=".035"/>';
  }
  for(const [a,c] of winderPolygons(innerX,outerX,turn,north,winders))
   line(...a,...c);
  for(let i=0;i<upperTreads;i++){
   const x=topX+(innerX-topX)*i/upperTreads;
   line(x,north,x,turn)
  }
  for(let i=0;i<lowerTreads;i++){
   const z=bottom-(bottom-turn)*i/lowerTreads;
   line(innerX,z,outerX,z)
  }
  svg+='</g>'
 }
 const paper='#fbfaf4';
 if(technical){
  const {x1,x2,z1,z2}=atticTechnical,{x,z,width,length}=atticHatch;
  rect(x1,z1,x2-x1,z2-z1,'#e0d9c9');
  svg+='<path d="M'+x1+' '+z1+'H'+x2+'V'+z2+'H'+x1+'Z" fill="none" stroke="#796b57" stroke-width=".08" stroke-dasharray=".22 .18"/>';
  label((x1+x2)/2,13,'Podłoga|techniczna',x2-x1-.48);
  rect(x-width/2,z-length/2,width,length,'#817052',.06);
  label(x2-.2,z,'Właz',2.3,'cap',.76);
  const topEye=westEyes.find(o=>eave+o.dy>atticTechnical.level);
  if(topEye){
   rect(attic.centre+topEye.dx-topEye.rx,29,2*topEye.rx,.16,'#739da9');
   label(attic.centre,29.89,'Okno szczytowe',9,'cap',.68);
  }
  id('scheme').innerHTML=svg+'</svg>';
  id('planNote').textContent='Poziom techniczny nad II piętrem. Specyfikacja z 2018 r. podaje podłogę nad jętkami i właz z korytarza. Górne okno widać na zdjęciu NID. Obrys, wysokość względem okna i położenie włazu są przybliżone. Przestrzeń jest poza trasą spaceru.';
  return;
 }
 if(!upper){
 rect(-29.84,-5.35,40.84,11.8,paper);rect(-29.84,6.45,10.84,22.85,paper);rect(11,1.8,.48,4.65,paper);rect(11.48,1.8,10.17,27.2,paper);
 for(const outline of [bayOutline,stairOutline,portalOutline])
  svg+='<polygon points="'+outline.join(' ')+'" fill="'+paper+'"/>';
 svg+='<clipPath id="bayClip"><polygon points="'+bayOutline.join(' ')+'"/></clipPath>';
 svg+='<clipPath id="stairsClip"><polygon points="'+stairOutline.concat([[2.64,3],[-2.64,3]]).join(' ')+'"/></clipPath>';
 svg+='<g clip-path="url(#bayClip)">';
 region(-.88,-7.6,3.48,-5.35,'Wykusz',b?45:21);
 svg+='</g>';
 {
  const {back,front,inner,outer,door,width}=b?towerFirst:towerGround;
  rect(11,-5.665,5.015,5.21,'#b3aa99');
  rect(11,door-width/2,inner-11,width,paper);
  region(inner,back,outer,front,b?'Klatka|wieży':'Sala|wieży',b?towerFirstStop:towerGroundStop);
 }

 if(!b){
 region(-29.84,-5.35,-19,-.45,'Czytelnia',46);
 region(-19,-5.35,-11.25,-.45,'Biblioteka',6);
 region(-11.25,-5.35,-5.18,1,'Hol przy|bibliotece',30);
 region(-5.18,-5.35,-2.03,1,'Flizy',3);
 region(-2.03,-5.35,4.81,1,'Sekretariat',21);
 region(4.81,-5.35,11,1,'Gabinet|dyrekcji');
 region(-29.84,-.45,-19,11.35,'Sala|z kominkiem',47);
 region(-19,-.45,-11.25,6.45,'Błękitna|Laguna',2);
 region(-11.25,1,-6.3,6.45,'Przed-|sionek');
 region(-6.3,1,-2.56,6.45,'Hol',1);
 region(4.81,1,11,6.45,'Pokój|nauczycielski');
 region(-29.84,11.35,-24.78,17.29,'Pracownia');
 region(-29.84,22.3,-23.29,29.3,'Sala pod|sklepieniem');
 region(-23.29,22.3,-19,29.3,'Pedagog|nr 1',24);
 region(13.68,1.8,21.65,6.51,'Bunkier',41);
 region(13.68,6.51,21.65,11.97,'Bunkier',28);
 region(13.68,11.97,19.12,17.36,'Przedmioty|zawodowe');
 region(19.12,11.97,21.65,17.36,'WC');
 region(11.48,23.41,21.65,29,'Zajęcia praktyczne');
 label(-5.96,8.5,'↑ Wejście E2',5.56,'cap',.71);
 region(gardenDoor.x-1.95,-7.48,gardenDoor.x+1.95,-5.58,'Ogród E1 ↓',gardenStop);
 }else{
 region(-29.84,-5.35,-19,-.45,'Pracownia krajobrazu',52);
 region(-19,-5.35,-11.25,-.45,'Laboratorium',50);
 region(-11.25,-5.35,-5.18,1,'Biologia',29);

 region(-5.18,-5.35,7.6,1,'Sala historyczna',5);
 region(7.6,-5.35,11,1,'Przy|wieży');
 region(-29.84,-.45,-19,6.56,'Język polski',51);
 region(-19,-.45,-11.25,6.45,'Chemia',7);
 region(-11.25,1,-2.58,6.45,'Hol',23);region(2.58,1,11,6.45,'Hol',23);
 region(-29.84,6.56,-24.78,11.38,'Przedmioty|zawodowe');
 region(-29.84,11.38,-24.78,17.29,'Pracownia');
 region(-29.84,17.29,eastHall.partition,eastWC.pos,'WC',eastWCStop);
 region(-29.84,22.3,-23.29,29.3,'Matematyka',35);
 region(-23.29,22.3,-19,29.3,'Gabinet|pielęgniarki',36);
 for(const {bounds:[a,c,z1,z2],name,type,use,stop} of Object.values(westRooms))
  region(a,z1,c,z2,type==='school'?'Sala przy|łączniku':name+'|'+use,stop);
 region(11.48,6.51,rightFirst.corridor,rightFirst.north,'Korytarz',firstCorridorStop);

 }
 svg+='<g clip-path="url(#stairsClip)">';
 region(-2.54,3,2.54,10.27,'Schody|z lwem',b?23:4);
 svg+='</g>';
 for(const edge of profileEdges)svg+='<polyline points="'+edge.join(' ')+'" stroke="#43504b" stroke-width=".187" fill="none" pointer-events="none"/>';
 for(const [stair,stopIndex] of [[leftLower,b?43:42],[rightLower,b?44:26]]){
  const {start,turn,end,inner,outer,top}=stair;
  const title=stops[stopIndex].name+' • '+approximate;
  svg+='<g class="spot" data-jump="'+stopIndex+'" tabindex="0" role="button" aria-label="'+title+'"><title>'+title+'</title>';
  svg+='<path d="M'+inner+' '+start+'H'+outer+'V'+end+'H'+top+'V'+turn+'H'+inner+'Z" fill="#b1d6c6"/>';
  label((top+outer)/2,(turn+end)/2,'Schody',Math.abs(outer-top)-.2,'',.61);
  svg+='</g>';
 }
 if(b){
  drawAtticStairs();
  label(18.64,20.72,'Na poddasze',3.3,'cap',.62);
 }
 label(-4.11,18.32,'DZIEDZINIEC',13.5,'cap',1.09);
 label(-4.11,20.36,'Północ ↓  •  prześwit 30,20 m',21.6,'cap',.77);
 label(-24.5,30.77,'LEWE SKRZYDŁO',12,'cap');label(16.565,30.77,'PRAWE SKRZYDŁO',12,'cap');
 }else{
 const {centre,knee,near,far,walkingHalfWidth,northWall,southWall,
  servicesX,serviceNorth,serviceSplit}=attic;
 const {innerX,topX}=atticStair;
 const left=centre-knee,right=centre+knee;
 rect(left,near,2*knee,far-near,paper);
 region(left,near,right,northWall,'Sala|poz. 14',37);
 region(left,southWall,right,far,'Sala|poz. 18',38);
 region(left,northWall,servicesX,southWall,'Korytarz',27);
 svg+='<g class="spot" data-jump="27" tabindex="0" role="button" aria-label="Korytarz poddasza">';
 rect(servicesX-.13,northWall+.11,centre-servicesX+.02,serviceNorth-northWall-.22,'#b1d6c6');
 svg+='</g>';
 region(centre,northWall,topX,serviceNorth,'20',39);
 region(servicesX,serviceNorth,innerX,serviceSplit,'Gosp. 17',atticUtilityStops);
 region(servicesX,serviceSplit,innerX,southWall,'Gosp. 16',atticUtilityStops+1);
 rect(atticHatch.x-.14,atticHatch.z-.14,.28,.28,'#817052',.04);
 drawAtticStairs();
 svg+='<path d="M'+right+' '+atticStair.north+'V'+atticStair.bottom+'" stroke="#796b57" stroke-width=".08" stroke-dasharray=".22 .18" pointer-events="none"/>';
 for(const x of [centre-walkingHalfWidth,centre+walkingHalfWidth]){
  svg+='<path d="M'+x+' '+near+'V'+far+'" stroke="#796b57" stroke-width=".08" stroke-dasharray=".22 .18" pointer-events="none"/>';
 }
 label(16.565,29.3,'PRAWE SKRZYDŁO',12,'cap')
 }
 for(let [height,side,p,f,t,isWindow] of layoutWalls){
 if(height!==b||t<=f)continue;
 let a=side?p:f,c=side?f:p,u=side?p:t,v=side?t:p;
 svg+='<path d="M'+a+' '+c+'L'+u+' '+v+'" stroke="'+(isWindow?'#8aaba4':'#43504b')+'" stroke-width="'+(isWindow?.105:.187)+'" fill="none" pointer-events="none"/>'
 }

 // Show the swing arcs of the actual leaves, including the recessed stair door.
 if(upper||b===F)for(const {side,pos,center,hinge,open,width=.90} of upper?atticDoors:firstDoors){
  const u=side?pos:center,v=side?center:pos,r=width-.044;
  svg+='<g transform="translate('+u+' '+v+') rotate('+(side?90:0)+') translate('+hinge*r/2+' 0) scale('+(-hinge)+' '+hinge*open+')" fill="none" stroke="#735638" pointer-events="none">';
  svg+='<path d="M0 0V'+r+'" stroke-width=".054"/><path d="M'+r+' 0A'+r+' '+r+' 0 0 1 0 '+r+'" stroke-width=".028"/></g>';
 }
 if(upper)for(const window of atticWindows){
  const x=attic.centre+window.side*attic.knee,w=atticGlazing.width;
  svg+='<path d="M'+x+' '+(window.z-w/2)+'v'+w+'" stroke="#739da9" stroke-width=".28"/>';
 }
 if(!air&&palaceFloor(y)===which-1&&x>-29.84&&x<21.65&&z>=-7.9&&z<31){
 svg+='<g pointer-events="none" transform="translate('+x+' '+z+') rotate('+(-yaw*180/PI)+')"><path d="M-.62 -.43 L0 -1.72 L.62 -.43Z" fill="#df552d"/><circle fill="#df552d" stroke="#fff" stroke-width=".15" r=".5"/></g>'
 }
 id('scheme').innerHTML=svg+'</svg>';
 for(let a of id('scheme').querySelectorAll('g[data-jump]')){
 a.onclick=()=>jump(Number(a.dataset.jump));
 a.onkeydown=e=>{if(e.key=='Enter'||e.key==' '){e.preventDefault();e.stopPropagation();a.onclick()}}
 }
 id('planNote').textContent='Sale i przejścia • '+approximate+'. '+[
 'PZS wskazuje gabinet nr 1 na parterze lewego skrzydła. Konkretne drzwi są niepewne. Film pokazuje drogę do Laguny przez przedsionek. Do biblioteki brakuje ciągłego ujęcia. Powiat wymienia salę 18 z zapleczem na parterze. Plan lekcji z 2026 r. wymienia też salę 23 przy przepisach ruchu drogowego. Przypisanie numerów do drzwi pozostaje niepewne.',
 'Powiat wymienia korytarz przy salach 12–14 w budynku głównym i wejście na wieżę przez salę 16. Przypisanie numerów do drzwi wymaga sprawdzenia. W prawym skrzydle sala 21 to pracownia informatyczna, a 22 i 22A służą do nauki angielskiego. Układ stanowisk jest przykładowy.',
 'Układ według projektu prawego poddasza z przetargu ZP/3/2018. Numery pochodzą z rysunku. Szkoła w odpowiedzi do przetargu określiła pomieszczenia 16 i 17 jako gospodarcze. Stan powykonawczy wymaga potwierdzenia.'
 ][which-1]
}
id('views').querySelectorAll('button').forEach((el,i)=>el.onclick=()=>showView(i));
