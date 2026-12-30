import * as THREE from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'
import { MeshBVH } from 'three-mesh-bvh'
import { material, ustaw, niebo, U } from './materialy.js'
import { Gracz } from './gracz.js'
import { Plan, KOL } from './plan.js'
const $ = s => document.querySelector(s), D = import.meta.env.BASE_URL + 'dane/'
const q = new URLSearchParams(location.search)
const r = new THREE.WebGLRenderer({ canvas: $('#c'), antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: q.has('foto') })
r.toneMapping = THREE.AgXToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.shadowMap.autoUpdate = false; r.info.autoReset = true
const sc = new THREE.Scene(), kam = new THREE.PerspectiveCamera(68, 1, .06, 900)
const st = (t, p) => { $('#stan').textContent = t; if (p != null) $('#post div').style.width = p * 100 + '%' }
// słońce: ten sam kierunek co przy wypalaniu (azymut 235°, wysokość 48°)
const az = (235 - 10.074) * Math.PI / 180, el = 48 * Math.PI / 180, SD = new THREE.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el))
const sl = new THREE.DirectionalLight(new THREE.Color(1, .93, .82), 5.2); sl.castShadow = true
const sh = sl.shadow; sh.mapSize.set(4096, 4096); Object.assign(sh.camera, { left: -58, right: 58, top: 50, bottom: -50, near: 20, far: 290 }); sh.bias = -.0004; sh.normalBias = .025; sc.add(sl, sl.target)
/** cień obejmuje okolicę budynku, przy którym stoi widz: pałac, willa albo pawilon */
let obszar = null; const PAL = { c: [27, 18] }
function cien(u, v) { let n = PAL, m = Math.hypot(u - 27, v - 18) - 12 - (obszar === PAL ? 4 : 0); for (const o of Object.values(dane?.obszary || {})) { const l = Math.hypot(u - o.c[0], v - o.c[1]) - (obszar === o ? 4 : 0); if (l < m) { m = l; n = o } } if (n === obszar) return; obszar = n; sl.target.position.set(n.c[0], 0, -n.c[1]); sl.position.copy(SD).multiplyScalar(150).add(sl.target.position); sl.updateMatrixWorld(); sl.target.updateMatrixWorld(); r.shadowMap.needsUpdate = true }
THREE.DefaultLoadingManager.onLoad = () => { r.shadowMap.needsUpdate = true }
let nakl, dane, plan, gracz, drzwi = [], kawalki = {}, jakosc = +(q.get('j') ?? localStorage.j ?? 1), pewn = false
async function pobierz(u, od, ile) { const o = await fetch(u); if (!o.ok) throw Error(u + ' ' + o.status); const n = +o.headers.get('content-length') || 0; if (!n || !o.body) return o.arrayBuffer(); const c = o.body.getReader(), b = []; let s = 0; for (;;) { const { done, value } = await c.read(); if (done) break; b.push(value); s += value.length; st('Wczytywanie modelu…', od + ile * Math.min(1, s / n)) } return new Blob(b).arrayBuffer() }
/** dzieli siatkę na pola w rzucie, żeby karta pomijała części poza kadrem i drobiazgi daleko od widza */
function podziel(g, pole) {
  const I = g.index.array, P = g.attributes.position.array; if (I.length < 4500) return [g]; const K = new Map(); for (let i = 0; i < I.length; i += 3) { const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3, k = Math.floor((P[a] + P[b] + P[c]) / 3 / pole) * 4096 + Math.floor((P[a + 2] + P[b + 2] + P[c + 2]) / 3 / pole); let s = K.get(k); if (!s) K.set(k, s = []); s.push(I[i], I[i + 1], I[i + 2]) }
  if (K.size < 2) return [g]; const W = []; for (const s of K.values()) { const e = new THREE.BufferGeometry(); for (const n in g.attributes) e.setAttribute(n, g.attributes[n]); e.setIndex(new THREE.BufferAttribute(new Uint32Array(s), 1)); const B = new THREE.Box3(), v = new THREE.Vector3(); for (const i of s) B.expandByPoint(v.fromArray(P, i * 3)); e.boundingBox = B; e.boundingSphere = B.getBoundingSphere(new THREE.Sphere()); W.push(e) } return W
}
const drobne = [], lody = []
async function start() {
  dane = await (await fetch(D + 'dane.json')).json(); ustaw(dane, r, D)
  sc.background = null; niebo(sc, r, SD)
  const L = new GLTFLoader(), g = await L.parseAsync(await pobierz(D + 'palac.glb', 0, .7), ''); st('Układanie sceny…', .72)
  const dr = {}, gr = {}
  for (const o of [...g.scene.children]) {
    const nm = o.userData.name || o.name, [ty, k, m, a] = nm.split('|'); o.geometry.computeBoundingSphere()
    if (k.startsWith('D~')) { (dr[k] ??= []).push([o.geometry, m]); continue }
    (gr[k] ??= []).push([o.geometry, m, a, ty])
  }
  for (const k in gr) { const G = kawalki[k] = new THREE.Group(); G.name = k; for (const [cala, m, a, ty] of gr[k]) for (const geo of k === 'teren' ? [cala] : podziel(cala, 16)) { const me = new THREE.Mesh(geo, material(m, ty === 'L' ? a : null)), f = dane.mat[m]?.f; me.castShadow = !['szklo', 'witraz'].includes(f) && k !== 'teren'; me.receiveShadow = true; if (f === 'szklo') me.renderOrder = 2; me.matrixAutoUpdate = false; me.name = m; G.add(me); if (ty !== 'L' && /^[pw]\d/.test(k)) drobne.push([me, geo.boundingSphere ?? (geo.computeBoundingSphere(), geo.boundingSphere), +k[1]]) } sc.add(G) }
  for (const d of dane.drzwi) { const k = d.n.replaceAll('|', '~'), p = new THREE.Vector3(d.piwot[0], d.piwot[2], -d.piwot[1]), G = new THREE.Group(); G.position.copy(p); for (const [geo, m] of dr[k] || []) { geo.translate(-p.x, -p.y, -p.z); const me = new THREE.Mesh(geo, material(m, null)); me.castShadow = dane.mat[m]?.f !== 'szklo'; me.receiveShadow = true; me.userData.drzwi = d; G.add(me) } d.g = G; d.kat = 0; d.cel = 0; d.p = p; sc.add(G); drzwi.push(d) }
  // podgląd pewności: posadzki w kolorach z rejestru
  nakl = new THREE.Group(); nakl.visible = false; for (const s of dane.sale) { const g = new THREE.ShapeGeometry(new THREE.Shape(s.p.map(p => new THREE.Vector2(...p)))); g.rotateX(-Math.PI / 2); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: KOL[s.pewnosc] || KOL.nieustalone, transparent: true, opacity: .62, toneMapped: false, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); m.position.y = s.z0 + .012; m.renderOrder = 1; nakl.add(m) } sc.add(nakl)
  st('Sadzenie drzew…', .8); await drzewa(L)
  st('Kolizje…', .92); const kb = new Float32Array(await (await fetch(D + 'kolizje.bin')).arrayBuffer()), kg = new THREE.BufferGeometry(); kg.setAttribute('position', new THREE.BufferAttribute(kb, 3))
  gracz = new Gracz(kam, new MeshBVH(kg), drzwi, $('#c')); plan = new Plan(dane, gracz)
  const s = q.get('p')?.split(',').map(Number); if (s) gracz.ustaw(s[0], s[1], s[2], (s[3] ?? 0) * Math.PI / 180, (s[4] ?? 0) * Math.PI / 180); else gracz.ustaw(33.5, 30.5, 0, 118 * Math.PI / 180, .06)
  rozmiar(); r.shadowMap.needsUpdate = true; st('Gotowe', 1); $('#wejdz').disabled = false; if (q.has('auto') || s) $('#start').hidden = true
  Object.assign(window, { SZK: { THREE, sc, kam, r, gracz, dane, drzwi, kawalki, U, sl, klatka, info: r.info } }); requestAnimationFrame(petla)
}
async function drzewa(L) {
  const g = await L.parseAsync(await pobierz(D + 'drzewa.glb', .8, .1), ''), W = {}; for (const o of [...g.scene.children]) { const [w, m] = (o.userData.name || o.name).split('|'); (W[w] ??= []).push([o.geometry, m]) }
  const T = {}; for (const d of dane.drzewa) { const od = Math.hypot(d.u - 27, d.v - 20), bl = od < 62, w = d.typ === 'lisc' ? (bl ? (d.obr > 3 ? 'lisc_a' : 'lisc_b') : 'lisc_d') : (bl ? 'swierk' : 'swierk_d'); (T[w] ??= []).push(d) }
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), c = new THREE.Color()
  // drzewa w polach: poza kadrem są pomijane, a dalej od widza dostają prostszą koronę
  const DAL = { lisc_a: 'lisc_d', lisc_b: 'lisc_d', swierk: 'swierk_d' }
  for (const w in T) { const pola = {}, bok = DAL[w] ? 12 : 35; for (const d of T[w]) (pola[Math.floor(d.u / bok) + '_' + Math.floor(d.v / bok)] ??= []).push(d)
    for (const k in pola) { const E = pola[k], para = [w, DAL[w]].filter(Boolean).map(x => W[x].map(([geo, m]) => {
      const I = new THREE.InstancedMesh(geo, material(m, 'drzewo'), E.length); E.forEach((d, i) => { M.compose(new THREE.Vector3(d.u, d.z, -d.v), Q.setFromAxisAngle(Y, d.obr), new THREE.Vector3(d.r / 4.5, d.h / 15, d.r / 4.5)); I.setMatrixAt(i, M); const x = Math.sin(d.u * 12.9 + d.v * 78.2) * .5 + .5; m === 'kora' ? c.setRGB(1, 1, 1) : d.czerw ? c.setRGB(1.0, .42, .42) : d.typ === 'tuja' ? c.setRGB(.9, 1.25, .8) : c.setRGB(.8 + .35 * x, .88 + .22 * (1 - x), .75 + .2 * x); I.setColorAt(i, c) }); I.castShadow = x === w && !w.endsWith('_d'); I.receiveShadow = true; I.name = x; I.computeBoundingSphere(); sc.add(I); (kawalki.drzewa ??= []).push(I); return I }))
      if (para[1]) lody.push({ para, s: para[0][0].boundingSphere }) } }
}
let skala = .85
function rozmiar() { const w = innerWidth, h = innerHeight; r.setPixelRatio(q.has('foto') ? 1 : Math.min(devicePixelRatio, 1.5) * [.6, skala, 1][jakosc]); r.setSize(w, h, false); kam.aspect = w / h; kam.fov = w < h ? 82 : 68; kam.updateProjectionMatrix() }
addEventListener('resize', rozmiar)
// jasność dopasowuje się jak oko: wnętrza ciemniejsze niż dwór
let eks = .95, sala = null; const EKS = { zewn: .95, wn: 2.5 }
function gdzie() { const p = gracz.poz, u = p.x, v = -p.z, z = p.y + .3; sala = plan.sala(u, v, z); return sala }
/** co dalej, to prościej: meble i detale wnętrz znikają za dalekimi oknami, drzewa zmieniają koronę */
function szczegoly(w, f, wsz = false) {
  const o = kam.position, lim = w ? 26 : 20; for (const [me, s, pf] of drobne) me.visible = wsz || (o.distanceTo(s.center) - s.radius < (w && pf !== f ? 9 : lim))
  const g = w ? 16 : [16, 24, 45][jakosc]; for (const { para, s } of lody) { const bl = wsz || r.shadowMap.needsUpdate || o.distanceTo(s.center) - s.radius < g; for (const I of para[0]) I.visible = bl; for (const I of para[1]) I.visible = !bl }
}
let t0 = performance.now(), licz = 0, tk = t0; const kl = []
function klatka(dt) {
  gracz.krok(dt); const s = gdzie(); let c = EKS.zewn; cien(gracz.poz.x, -gracz.poz.z); if (s && !s.niebo) c = EKS.wn * ({ 'HALL-0': 1.35, 'GAB-DYR': 1.35, 'GAB-W0': 1.35, 'SCHODY-G': 1.7 }[s.id] || 1); eks += (c - eks) * (1 - Math.exp(-dt * 2.5)); r.toneMappingExposure = eks
  let ruch = false; for (const d of drzwi) if (Math.abs(d.kat - d.cel) > .002) { d.kat += (d.cel - d.kat) * (1 - Math.exp(-dt * 6)); if (Math.abs(d.kat - d.cel) <= .002) { d.kat = d.cel; ruch = true } d.g.rotation.y = d.kat } if (ruch) r.shadowMap.needsUpdate = true
  // widoczność: wnętrza pięter tylko, gdy mogą być widoczne
  const w = !!s && !s.niebo, f = s?.f, pal = w && !s.b; for (const k in kawalki) { const G = kawalki[k]; if (/^p\d/.test(k)) { const pf = +k[1]; G.visible = pal ? Math.abs(pf - f) <= 1 : gracz.lot || pf < 2 || gracz.poz.y < 3; } }
  szczegoly(w, f); U.t.value += dt; r.render(sc, kam)
}
function petla(t) {
  requestAnimationFrame(petla); const dt = Math.min(.05, (t - t0) / 1000); t0 = t; klatka(dt); licz++; if (t - tk > 500) { const fps = licz * 1000 / (t - tk); tk = t; licz = 0; window.SZK.fps = fps; dopasuj(fps) }
  const c = gracz.celDrzwi(); $('#podp').style.opacity = c ? 1 : 0; if (c) $('#podp').textContent = (gracz.dotyk ? 'Dotknij' : 'E') + ': ' + (c.cel ? 'zamknij' : 'otwórz')
  if (sala !== petla.s) { petla.s = sala; $('#sala b').textContent = sala ? sala.nazwa : ''; $('#sala span').textContent = sala ? `${sala.pewnosc}${sala.foto ? '' : ', wykończenie i wyposażenie nieustalone'}. Źródło: ${sala.zrodlo}` : '' }
  plan.krok()
}
/** jakość automatyczna: rozdzielczość schodzi, gdy obraz zwalnia poniżej 24 kl./s, i wraca, gdy jest zapas */
function dopasuj(fps) { if (jakosc !== 1 || document.hidden || fps < 3 || q.has('foto')) return; const n = fps < 24 ? Math.max(.45, skala * .88) : fps > 40 ? Math.min(1, skala * 1.06) : skala; if (Math.abs(n - skala) > .01) { skala = n; rozmiar() } }
let tKom; function komunikat(t) { const e = $('#kom'); e.textContent = t; e.style.opacity = 1; clearTimeout(tKom); tKom = setTimeout(() => { e.style.opacity = 0 }, 5000) }
/** lot i spacer na zmianę; na dachu nie ma dokąd iść, więc lądowanie tam wraca do miejsca startu */
function lot() {
  const ok = gracz.przelaczLot((u, v, z) => !!plan.sala(u, v, z + .3) || z < 3), L = gracz.lot; $('[data-a=lot]').classList.toggle('wl', L); $('[data-a=lot]').textContent = L ? 'Spacer' : 'Lot'
  komunikat(L ? (gracz.dotyk ? 'Lot: lewy kciuk leci w stronę patrzenia' : 'Lot: W leci tam, gdzie patrzysz, spacja w górę, C w dół, Shift szybciej, kółko zmienia prędkość, F kończy') : ok ? 'Spacer' : 'Tu nie da się stanąć, więc wracasz do miejsca startu')
}
const akcje = { lot, plan: () => plan.przelacz(), pomoc: () => { $('#start').hidden = false; document.exitPointerLock?.() }, pewnosc: () => { pewn = !pewn; nakl.visible = pewn; $('[data-a=pewnosc]').classList.toggle('wl', pewn) }, swiatlo: () => { jakosc = (jakosc + 1) % 3; localStorage.j = jakosc; rozmiar(); $('[data-a=swiatlo]').textContent = 'Jakość: ' + ['niska', 'automatyczna', 'wysoka'][jakosc] } }
document.querySelectorAll('[data-a]').forEach(b => b.onclick = () => { b.blur(); if (gracz) akcje[b.dataset.a]() })
addEventListener('keydown', e => { const k = { KeyM: 'plan', KeyP: 'pewnosc', KeyH: 'pomoc', KeyJ: 'swiatlo', KeyF: 'lot' }[e.code]; if (k && !e.repeat && !e.ctrlKey && !e.metaKey && dane && gracz) akcje[k]() })
$('#wejdz').onclick = () => { $('#start').hidden = true; if (!matchMedia('(pointer:coarse)').matches) $('#c').requestPointerLock?.() }
start().catch(e => { console.error(e); st('Nie udało się wczytać modelu: ' + e.message) })
// zrzut kontrolny: SZK.foto(nazwa, [u, v, z oka, azymut °, pochylenie °, fov], szer, wys)
export async function foto(n, [u, v, z, a, p = 0, fov = 68], W = 960, H = 640) {
  const S = window.SZK; r.setPixelRatio(1); r.setSize(W, H, false); kam.aspect = W / H; kam.fov = fov; kam.updateProjectionMatrix(); kam.position.set(u, z, -v); kam.rotation.set(p * Math.PI / 180, a * Math.PI / 180, 0); kam.updateMatrixWorld()
  cien(u, v); const s = [plan.sala(u, v, z - 1.3)].filter(s => s && !s.niebo)[0]; for (const k in kawalki) if (/^p\d/.test(k)) kawalki[k].visible = true; szczegoly(!!s, s?.f, true); r.toneMappingExposure = s ? EKS.wn * (s.id === 'SCHODY-G' ? 1.7 : 1) : EKS.zewn; r.render(sc, kam); const d = r.domElement.toDataURL('image/jpeg', .9); return (await fetch('/zrzut?n=' + n + '.jpg', { method: 'POST', body: d })).text()
}
window.SZKfoto = foto
// widok z najdalszego narożnika każdego pomieszczenia
window.SZKsala = (id, nr = 0) => { const s = dane.sale.find(s => s.id === id), P = s.p, A = P.reduce((a, p, i) => { const q = P[(i + 1) % P.length], c = p[0] * q[1] - q[0] * p[1]; return [a[0] + c, a[1] + (p[0] + q[0]) * c, a[2] + (p[1] + q[1]) * c] }, [0, 0, 0]), c = [A[1] / 3 / A[0], A[2] / 3 / A[0]], K = P.map(p => [p, Math.hypot(p[0] - c[0], p[1] - c[1])]).sort((a, b) => b[1] - a[1])[nr % P.length][0], l = Math.hypot(c[0] - K[0], c[1] - K[1]), t = Math.min(.55, l * .3), u = K[0] + (c[0] - K[0]) / l * t, v = K[1] + (c[1] - K[1]) / l * t; return [u, v, s.z0 + 1.65, Math.atan2(-(c[0] - u), c[1] - v) * 180 / Math.PI, -4, 78] }
