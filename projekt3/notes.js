const firstVideo='https://www.tiktok.com/@pzs1.krzyzowice/video/7237773466546556187';
const notes=[
 ['Pałac','Karta NID z 2000 r. zawiera plany parteru i piętra, rysunki elewacji i opis wystroju. W modelu uproszczono ściany, część przejść i klatki boczne. Przypisania zwykłych klas są orientacyjne.', 'krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/23'],
 ['Hol główny','Od portalu widać korytarz z flizami. Po lewej stronie za automatem znajduje się przedsionek prowadzący do Błękitnej Laguny. Boazerię, ladę i układ posadzki odtworzono na podstawie filmu szkoły i fotografii NID.',firstVideo],
 ['Sekretariat','Na filmie pokazano sekretariat i gabinet dyrekcji, okrągły stół oraz boazerię w wykuszu. Rzut z 2000 roku pokazuje połączenie dawnej kancelarii z przechodem. Dzisiejszy podział pomieszczeń pozostaje orientacyjny.',firstVideo],
 ['Hol na piętrze','W filmie przy tej części pałacu wymieniono historię, biologię i chemię. Rozmieszczenie poszczególnych klas na piętrze wymaga potwierdzenia.',firstVideo],
 ['Bibliotek','Na filmie widać białe drzwi, stanowisko przy ladzie i regały. Lokalizacja biblioteki i połączenie z sąsiednimi pomieszczeniami w modelu są przybliżone.',firstVideo],
 ['Przystanek','Na filmie szkoły widać niebieską konstrukcję, znak i dwa kosze przy żółtym budynku. Położenie przy ulicy oszacowano, zestawiając kadr z ortofotomapą.',firstVideo],
 ['Brama szkoły','Niski cokół, zielona siatka, brama z ukośnych prętów i czerwone tablice nawiązują do pierwszych sekund szkolnego filmu. Przebieg ogrodzenia jest szacunkowy.',firstVideo],
 ['Wiata','Odrębny obiekt obok boiska. Z informacji od osoby znającej teren wynika jej sąsiedztwo z boiskiem. Strona boiska, konstrukcja, zadaszenie i wyposażenie są propozycją do sprawdzenia.','https://www.pzs-krzyzowice.wroc.pl/project/baza-dydaktyczne-boisko-wielofunkcyjne/'],
 ['Bunkier','W ten sposób uczniowie nazywają na filmie część z klasami zawodowymi. W modelu prowadzą tam drzwi w narożniku dziedzińca. Wystrój i połączenia pomieszczeń są przybliżone.',firstVideo],
 ['Prawe skrzydło','Film pokazuje drzwi pod ozdobnym daszkiem, drewniane schody i dwie kondygnacje nad parterem. Pracownie informatyki oraz języka angielskiego przypisano do obu pięter. Dokładne położenie każdej klasy jest szacunkowe.',firstVideo],
 ['Lewe skrzydło','Widać tu gabinet pedagogów pod sklepieniem. Piętro obejmuje m.in. matematykę, język polski, zajęcia zawodowe i gabinet pielęgniarki. Położenie pomieszczeń na każdej kondygnacji jest szacunkowe.',firstVideo],
 ['Pokój holenderski','Film przedstawia ten pokój jako Błękitną Lagunę, miejsce odpoczynku uczniów. Na zdjęciach widać narożny kominek i pasy holenderskich kafli. Karta wymienia motywy „wołowej głowy” i ćwierci rozety. Oryginały widać na ilustracjach 58–60. Model pokazuje warianty rysowane kodem.', 'krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/40'],
 ['Korytarz z flizami','Nad panelami z drewnianą boazerią biegną rzędy kafli. Dokumentacja pokazuje pejzaże i sceny rodzajowe ze znakiem „pajęczej główki”. Wzory i ich kolejność są przybliżone.', 'krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/42'],
 ['Schody marmurowe','Ryzalit mieści schody o półkolistym przebiegu, trójdzielne okno z witrażem i rzeźbionego lwa z rogiem obfitości. Model upraszcza ornamenty.', 'krzyzowice-palac/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161512/45'],
 ['Sala historyczna','Dawny salon na piętrze ma wykusz, sztukaterie i kominek. Portrety w modelu pochodzą z pocztu Matejki. Ich kolejność jest umowna.', 'https://www.pzs-krzyzowice.wroc.pl/project/baza-dydaktyczne-sala-historyczna/'],
 ['Willa','Rzuty willi przy Głównej 2b pokazują sień i klatkę schodową po przeciwnej stronie. Drewniane stopnie zawracają w zaokrąglonym ryzalicie. Współczesny układ pracowni jest przykładowy.', 'g-250129/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161514/11'],
 ['Sala gimnastyczna','Dawna ujeżdżalnia przy Głównej 2d. Sklepienie i żebra pokazuje karta zespołu. Kolory oraz sprzęt dopasowano do zdjęć z turnieju z 25 stycznia 2022 r.', 'https://archiwum.pzs-krzyzowice.wroc.pl/turniej-pilki-siatkowej/'],
 ['Internat','Zdjęcia szkoły pokazują elewację z lukarnami, stołówkę, świetlicę i pokoje. W modelu można obejrzeć przykładowe wnętrza na jednej kondygnacji. Rozkład pokoi jest umowny.', 'https://www.pzs-krzyzowice.wroc.pl/internat/'],
 ['Stajnia','Budynek dawnej obory w północnej pierzei folwarku. Inspiracją dla boksów, arkad i kolumn była ilustracja 32 oraz zdjęcie szkolne. Liczba boksów i koni jest umowna.', 'g-259669/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161508/30'],
 ['Jeździectwo','Hala i plac do nauki jazdy konnej to odrębne obiekty od dawnej ujeżdżalni. Ich usytuowanie oszacowano na podstawie ortofotomapy, a przeszkody i konie służą ilustracji.', 'https://www.pzs-krzyzowice.wroc.pl/project/baza-dydaktyczne-plac-do-nauki-jazdy-konnej/'],
 ['Sport','Boisko ma nawierzchnię tartanową. Układ linii, siatki, koszy i siłowni plenerowej przybliża zdjęcia ze szkolnej galerii.', 'https://www.pzs-krzyzowice.wroc.pl/project/baza-dydaktyczne-boisko-wielofunkcyjne/'],
 ['Park','Plan sytuacyjny identyfikuje położenie pałacu, pawilonu, willi, internatu i zabudowań folwarku. Drzewa, drogi, staw z wyspą i dalsze zabudowania są uproszczone.', 'g-259669/dokumenty/PL.1.9.ZIPOZ.NID_N_02_EN.161508/23']
];
function info(){
 let n=notes.find((s,i)=>i>0&&id('where').textContent.toLowerCase().includes(s[0].toLowerCase()))||notes.find((s,i)=>i>0&&id('area').textContent.includes(s[0]))||notes[0];
 id('infotitle').textContent=n[0];id('infotext').textContent=n[1];id('ref').href=n[2].startsWith('https:')?n[2]:'https://zabytek.pl/pl/obiekty/'+n[2];
 if(document.pointerLockElement)document.exitPointerLock();for(let key in keys)keys[key]=0;id('more').showModal()
}
