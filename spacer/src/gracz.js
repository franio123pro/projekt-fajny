import * as THREE from 'three'
const OKO = 1.65, R = .17, KROK = .34, G = 9.81, SUFIT = 150
/** Spacer pierwszoosobowy: podłoże z promieni w dół, ściany z odsunięcia okręgu na trzech wysokościach. */
export class Gracz {
  constructor(kam, bvh, drzwi, el) { Object.assign(this, { kam, bvh, drzwi, el, poz: new THREE.Vector3(), yaw: 0, pitch: 0, vy: 0, k: {}, dotyk: matchMedia('(pointer:coarse)').matches, d: {}, oko: 0, lot: false, tempo: 8, pr: new THREE.Vector3(), start: null }); this.ray = new THREE.Ray(); this.sfera = new THREE.Sphere(); this.box = new THREE.Box3(); kam.rotation.order = 'YXZ'; this.wejscie() }
  ustaw(u, v, z, yaw, pitch = 0) { this.poz.set(u, z + .02, -v); this.oko = this.poz.y; this.yaw = yaw; this.pitch = pitch; this.vy = 0; this.krok(0) }
  wejscie() {
    addEventListener('keydown', e => { if (this.lot && e.code === 'Space') e.preventDefault(); if (e.repeat) return; this.k[e.code] = 1; if (e.code === 'KeyE') this.uzyj() }); addEventListener('keyup', e => { this.k[e.code] = 0 }); addEventListener('blur', () => { this.k = {} })
    const el = this.el; let ost = null
    el.addEventListener('wheel', e => { if (this.lot) { e.preventDefault(); this.tempo = Math.max(1.5, Math.min(40, this.tempo * (e.deltaY < 0 ? 1.2 : 1 / 1.2))) } }, { passive: false })
    el.addEventListener('pointerdown', e => { if (e.pointerType !== 'touch') { if (document.pointerLockElement === el) this.uzyj(); else { el.requestPointerLock?.()?.catch?.(() => {}); ost = [e.clientX, e.clientY] } return } this.dotyk = true; this.d[e.pointerId] = { x0: e.clientX, y0: e.clientY, x: e.clientX, y: e.clientY, l: e.clientX < innerWidth * .45, t: performance.now() }; el.setPointerCapture(e.pointerId) })
    addEventListener('pointermove', e => { const p = this.d[e.pointerId]; if (p) { if (!p.l) this.obrot((e.clientX - p.x) * 1.6, (e.clientY - p.y) * 1.6); p.x = e.clientX; p.y = e.clientY } else if (document.pointerLockElement === el) this.obrot(e.movementX, e.movementY); else if (ost && e.buttons & 1) { this.obrot(e.clientX - ost[0], e.clientY - ost[1]); ost = [e.clientX, e.clientY] } })
    const kon = e => { const p = this.d[e.pointerId]; if (p && performance.now() - p.t < 260 && Math.hypot(p.x - p.x0, p.y - p.y0) < 12) this.uzyj(); delete this.d[e.pointerId]; ost = null }; addEventListener('pointerup', kon); addEventListener('pointercancel', kon)
  }
  obrot(x, y) { this.yaw -= x * .0022; this.pitch = Math.max(-1.45, Math.min(1.45, this.pitch - y * .0022)) }
  podloga(x, y, z, gora = KROK) { this.ray.origin.set(x, y + gora, z); this.ray.direction.set(0, -1, 0); const h = this.bvh.raycastFirst(this.ray, THREE.DoubleSide); return h ? h.point.y : null }
  wypchnij(p) {
    const c = new THREE.Vector3(), n = new THREE.Vector3(), o = this.sfera.center, H = [KROK + .12, .85, 1.62], B = this.box, T = []
    B.min.set(p.x - R - .15, p.y + H[0] - R, p.z - R - .15); B.max.set(p.x + R + .15, p.y + H[2] + R, p.z + R + .15)
    this.bvh.shapecast({ intersectsBounds: b => B.intersectsBox(b), intersectsTriangle: t => { if (Math.max(t.a.y, t.b.y, t.c.y) >= B.min.y && Math.min(t.a.y, t.b.y, t.c.y) <= B.max.y) { const q = new THREE.Triangle(t.a.clone(), t.b.clone(), t.c.clone()); T.push(q) } } })
    for (let it = 0; it < 4; it++) { let naj = 0, dx = 0, dz = 0
      for (const h of H) { o.set(p.x, p.y + h, p.z); for (const t of T) { t.closestPointToPoint(o, c); n.subVectors(o, c); const l = Math.hypot(n.x, n.z); if (Math.abs(n.y) < .11 && l < R && l > 1e-5) { const g = R - l; if (g > naj) { naj = g; dx = n.x / l * g; dz = n.z / l * g } } } }
      for (const d of this.drzwi) { if (d.kat && Math.abs(d.kat) > .3) continue; if (p.y > d.p.y + d.wys || p.y + 1.7 < d.p.y) continue; const s = -d.zaw * d.szer, ax = d.os, co = Math.cos(d.obr || 0), si = Math.sin(d.obr || 0), U = p.x - d.p.x, V = d.p.z - p.z, X = U * co + V * si, Y = V * co - U * si, a = ax ? Y : X, b = ax ? X : Y, q = Math.max(Math.min(0, s), Math.min(Math.max(0, s), a)), l = Math.hypot(a - q, b), gr = R + .03; if (l < gr && gr - l > naj) { naj = gr - l; const da = (a - q) / (l || 1) * naj, db = (l ? b / l : 1) * naj, ex = ax ? db : da, ey = ax ? da : db; dx = ex * co - ey * si; dz = -(ex * si + ey * co) } }
      if (naj < 1e-4) break; p.x += dx; p.z += dz } }
  krok(dt) {
    const k = this.k; let f = (k.KeyW || k.ArrowUp ? 1 : 0) - (k.KeyS || k.ArrowDown ? 1 : 0), b = (k.KeyD ? 1 : 0) - (k.KeyA ? 1 : 0); if (k.ArrowLeft) this.yaw += dt * 1.7; if (k.ArrowRight) this.yaw -= dt * 1.7
    for (const i in this.d) { const p = this.d[i]; if (p.l) { f = Math.max(-1, Math.min(1, (p.y0 - p.y) / 60)); b = Math.max(-1, Math.min(1, (p.x - p.x0) / 60)) } }
    const l = Math.hypot(f, b); if (l > 1) { f /= l; b /= l } if (this.lot) return this.lec(f, b, (k.Space || k.PageUp ? 1 : 0) - (k.KeyC || k.PageDown ? 1 : 0), dt); const v = (k.ShiftLeft || k.ShiftRight ? 4.2 : 1.9) * dt, s = Math.sin(this.yaw), c = Math.cos(this.yaw); this.idz((-s * f + c * b) * v, (-c * f - s * b) * v, dt)
    this.oko += (this.poz.y - this.oko) * (dt ? 1 - Math.exp(-dt * 14) : 1); this.kam.position.set(this.poz.x, this.oko + OKO, this.poz.z); this.kam.rotation.set(this.pitch, this.yaw, 0)
  }
  /** swobodny lot: tam, gdzie patrzy kamera, bez ścian i ciążenia; zatrzymuje go tylko grunt i skraj terenu */
  lec(f, b, g, dt) {
    const p = this.poz, s = Math.sin(this.yaw), c = Math.cos(this.yaw), cp = Math.cos(this.pitch), v = this.tempo * (this.k.ShiftLeft || this.k.ShiftRight ? 3 : 1), w = this.pr, a = 1 - Math.exp(-dt * 7)
    w.x += ((-s * cp * f + c * b) * v - w.x) * a; w.y += ((Math.sin(this.pitch) * f + g) * v - w.y) * a; w.z += ((-c * cp * f - s * b) * v - w.z) * a
    const x = p.x + w.x * dt, y = Math.min(SUFIT, p.y + w.y * dt), z = p.z + w.z * dt; let h = this.podloga(x, y, z, OKO - .3)
    this.zasieg ??= this.bvh.getBoundingBox(new THREE.Box3()); const Z = this.zasieg
    if (x < Z.min.x + 2 || x > Z.max.x - 2 || z < Z.min.z + 2 || z > Z.max.z - 2) w.set(0, 0, 0); else if (h !== null) p.set(x, y, z); else if ((h = this.podloga(x, y, z, 7.5)) !== null) p.set(x, h - OKO + .35, z); else p.set(x, Math.max(-2, y), z) // pusto pod spodem bywa tylko w grubości murów
    this.oko = p.y; this.kam.position.set(p.x, p.y + OKO, p.z); this.kam.rotation.set(this.pitch, this.yaw, 0)
  }
  /** Włącza lot albo ląduje. moznaStac(u, v, z) mówi, czy z tego miejsca da się iść dalej; jeśli nie, wraca tam, skąd wystartowano. Zwraca false przy takim powrocie. */
  przelaczLot(moznaStac) {
    const p = this.poz; this.vy = 0; this.pr.set(0, 0, 0); this.lot = !this.lot; if (this.lot) { this.start = p.clone(); return true }
    const h = this.podloga(p.x, p.y, p.z, OKO - .3), dobrze = h !== null && moznaStac(p.x, -p.z, h); if (dobrze) p.y = h; else p.copy(this.start); this.oko = p.y; this.idz(0, 0, 0); return dobrze
  }
  /** ruch poziomy podzielony na odcinki, potem podłoże */
  idz(dx, dz, dt = .016) {
    const p = this.poz, n = Math.max(1, Math.ceil(Math.hypot(dx, dz) / .1))
    for (let i = 0; i < n; i++) { const x = p.x, z = p.z; p.x += dx / n; p.z += dz / n; this.wypchnij(p); const h = this.podloga(p.x, p.y, p.z); if (h === null) { p.x = x; p.z = z; continue } if (h >= p.y - KROK) { p.y = h; this.vy = 0 } }
    const h = this.podloga(p.x, p.y, p.z); if (h !== null && h < p.y - .001) { this.vy += G * dt; p.y = Math.max(h, p.y - this.vy * dt) } else this.vy = 0
  }
  celDrzwi() { const f = new THREE.Vector3(0, 0, -1).applyEuler(this.kam.rotation), o = this.kam.position; let naj = null, q = 1e9; for (const d of this.drzwi) { if (Math.abs(d.p.y + d.wys / 2 - this.poz.y - 1) > 1.4) continue; const s = -d.zaw * d.szer / 2, kx = d.os ? 0 : 1, a = d.g.rotation.y + (d.obr || 0), dx = kx ? s : 0, dz = kx ? 0 : -s, cx = d.p.x + dx * Math.cos(a) + dz * Math.sin(a) - o.x, cz = d.p.z - dx * Math.sin(a) + dz * Math.cos(a) - o.z, l = Math.hypot(cx, cz); if (l > 2.3) continue; const c = (cx * f.x + cz * f.z) / (l * Math.hypot(f.x, f.z) + 1e-6); if (c < .72 && l > .6) continue; const w = l * (2 - c); if (w < q) { q = w; naj = d } } return naj }
  uzyj() { const d = this.celDrzwi(); if (d) this.przestaw(d, !d.cel) }
  przestaw(d, otw) { for (const e of this.drzwi) if (e.otwor === d.otwor) { const s = -e.zaw, sg = e.os ? 1 : -1; e.cel = otw ? sg * s * e.kier * 1.5 * -1 * (e.os ? 1 : 1) : 0 } }
}
