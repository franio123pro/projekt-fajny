// Plan of this reconstruction, generated from the same openings as the 3D walls.
function showView(which){
 const viewButtons=id('views').querySelectorAll('button');
 viewButtons.forEach((v,i)=>{v.classList.toggle('active',i===which);v.setAttribute('aria-pressed',String(i===which))});
 guide.scrollTop=0;
 id('viewTitle').textContent=which?'Plan pałacu w modelu':'Wybierz miejsce';
 id('planbox').hidden=!which;id('allStops').hidden=!!which;
 if(!which)return;
 let b=(which-1)*F,attic=which==3;
 let svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="'+(attic?'3 -1 28 33':'-32 -9 56 41')+'" role="group" aria-label="Rzut pomieszczeń w modelu">';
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
 if(active)svg+='<g class="spot" data-jump="'+stopIndex+'" tabindex="0" role="button" aria-label="Przejdź do miejsca '+stops[stopIndex].name+'"><title>'+stops[stopIndex].name+'</title>';
 rect(a+.11,z+.11,w-.22,h-.22,active?'#b1d6c6':'#e0d9c9',.154);
 label(a+w/2+offset,z+h/2,title,w-.62);
 if(active)svg+='</g>'
 }
 const paper='#fbfaf4';
 if(!attic){
 rect(-30,-5.35,41,11.8,paper);rect(-30,6.45,11,22.85,paper);rect(11,1.8,11.2,27.2,paper);rect(-1.7,-7.85,5.5,2.5,paper);
 rect(-2.6,6.45,5.2,2.74,paper);
 if(!b){
 region(-30,-5.35,-19,-.45,'Czytelnia');
 region(-19,-5.35,-11.25,-.45,'Biblioteka',6);
 region(-11.25,-5.35,-5.18,1,'Hol przy|bibliotece',30);
 region(-5.18,-5.35,-2.03,1,'Flizy',3);
 region(-2.03,-5.35,4.81,1,'Sekretariat',21);
 region(4.81,-5.35,11,1,'Gabinet|dyrekcji');
 region(-30,-.45,-19,11.35,'Sala|z kominkiem');
 region(-19,-.45,-11.25,6.45,'Błękitna|Laguna',2);
 region(-11.25,1,-6.3,6.45,'Przed-|sionek');
 region(-6.3,1,-2.56,6.45,'Hol',1);
 region(4.81,1,11,6.45,'Pokój|nauczycielski');
 region(-30,11.35,-24.78,17.29,'Pracownia');
 region(-30,22.3,-23.29,29.3,'Sala pod|sklepieniem');
 region(-23.29,22.3,-19,29.3,'Gabinet|pedagogów',24);
 region(13.68,1.8,22.2,6.51,'Bunkier',28);
 region(13.68,6.51,22.2,11.97,'Bunkier',28);
 region(13.68,11.97,19.12,17.36,'Przedmioty|zawodowe');
 region(19.12,11.97,22.2,17.36,'WC');
 region(11,23.41,22.2,29,'Zajęcia praktyczne');
 label(-5.96,8.5,'↑ Wejście',5.56,'cap',.71);
 }else{
 region(-30,-5.35,-19,-.45,'Pracownia krajobrazu');
 region(-19,-5.35,-11.25,-.45,'Laboratorium');
 region(-11.25,-5.35,-5.18,1,'Biologia',29);
 region(-5.18,-5.35,7.6,1,'Sala historyczna',5);
 region(-30,-.45,-19,6.55,'Język polski');
 region(-19,-.45,-11.25,6.45,'Chemia',7);
 region(-11.25,1,-2.58,6.45,'Hol',23);region(2.58,1,11,6.45,'Hol',23);
 region(-30,6.55,-24.78,11.38,'Przedmioty|zawodowe');
 region(-30,11.38,-24.78,17.29,'Pracownia');
 region(-30,22.3,-23.29,29.3,'Matematyka',35);
 region(-23.29,22.3,-19,29.3,'Gabinet|pielęgniarki',36);
 region(13.68,1.8,22.2,6.51,'Pracownia|językowa');
 region(13.68,6.51,22.2,11.97,'Język angielski');
 region(13.68,11.97,19.12,17.36,'Informatyka',8);
 region(11,23.41,18.43,29,'Pracownia|komputerowa')
 }
 region(-2.54,3,2.54,9.19,'Schody|z lwem',22);
 region(-25.85,18.05,-21.55,21.39,'Schody');
 region(15.2,18.17,18.54,22.47,'Schody',b?-1:26);
 label(-4.11,18.32,'DZIEDZINIEC',13.5,'cap',1.09);
 label(-4.11,20.36,'Widok od strony wejścia',21.6,'cap',.77);
 label(-24.5,30.77,'LEWE SKRZYDŁO',12,'cap');label(16.6,30.77,'PRAWE SKRZYDŁO',12,'cap');
 }else{
 rect(12.67,2.14,7.86,26.68,paper);
 region(12.67,2.14,20.53,8.35,'Informatyka',38);
 region(12.67,8.35,20.53,16.58,'Język angielski',37);
 region(12.67,23.15,20.53,28.82,'Pracownia|językowa',39);
 region(15.2,18.17,18.54,22.47,'Schody',27);
 label(16.6,30.33,'PRAWE SKRZYDŁO',12,'cap')
 }
 for(let [height,side,p,f,t,isWindow] of layoutWalls){
 if(height!==b||t<=f)continue;
 let a=side?p:f,c=side?f:p,u=side?p:t,v=side?t:p;
 svg+='<path d="M'+a+' '+c+'L'+u+' '+v+'" stroke="'+(isWindow?'#8aaba4':'#43504b')+'" stroke-width="'+(isWindow?.105:.187)+'" fill="none" pointer-events="none"/>'
 }
 if(!air&&Math.round(y/F)*F==b&&x>-30&&x<22.2&&z>=-7.9&&z<31){
 svg+='<g pointer-events="none" transform="translate('+x+' '+z+') rotate('+(-yaw*180/PI)+')"><path d="M-.62 -.43 L0 -1.72 L.62 -.43Z" fill="#df552d"/><circle fill="#df552d" stroke="#fff" stroke-width=".15" r=".5"/></g>'
 }
 id('scheme').innerHTML=svg+'</svg>';
 for(let a of id('scheme').querySelectorAll('g[data-jump]')){
 a.onclick=()=>jump(Number(a.dataset.jump));
 a.onkeydown=e=>{if(e.key=='Enter'||e.key==' '){e.preventDefault();e.stopPropagation();a.onclick()}}
 }
 id('planNote').textContent=[
 'Rozmieszczenie pomieszczeń jest przybliżone. Film pokazuje drogę do Laguny przez przedsionek i korytarz z flizami przy sekretariacie. Położenie biblioteki i gabinetów w obrębie skrzydeł oszacowano.',
 'Film potwierdza przedmioty na piętrze w poszczególnych częściach pałacu. Poszczególne klasy przypisano do pomieszczeń orientacyjnie. Przerwy w ścianach oznaczają przejścia w modelu.',
 'Na filmie widać piętro z pracowniami informatyki i angielskiego w prawym skrzydle. Liczba, kolejność i wymiary sal na poddaszu są umowne.'
 ][which-1]
}
id('views').querySelectorAll('button').forEach((el,i)=>el.onclick=()=>showView(i));
