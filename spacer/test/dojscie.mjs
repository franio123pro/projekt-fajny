// Czy da się dojść do każdego pomieszczenia i wrócić, tym samym ruchem co gracz. Drzwi otwarte.
// node test/dojscie.mjs [willa|pawilon]; bez argumentu: pałac od dziedzińca
import * as THREE from 'three'
import { MeshBVH } from 'three-mesh-bvh'
import { readFileSync } from 'node:fs'
globalThis.addEventListener = () => {}; globalThis.matchMedia = () => ({ matches: false }); globalThis.document = {}
const { Gracz } = await import('../src/gracz.js')
const D = new URL('../public/dane/', import.meta.url), d = JSON.parse(readFileSync(new URL('dane.json', D))), b = readFileSync(new URL('kolizje.bin', D))
const kg = new THREE.BufferGeometry(); kg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)), 3))
for (const x of d.drzwi) { x.p = new THREE.Vector3(x.piwot[0], x.piwot[2], -x.piwot[1]); x.kat = 1.5; x.cel = 1.5 }
const g = new Gracz(new THREE.PerspectiveCamera(), new MeshBVH(kg), d.drzwi, { addEventListener() {} })
const K = .35, key = p => `${Math.round(p.x / K)},${Math.round(p.z / K)},${Math.round(p.y / .15)}`, S = new Map(), Q = []
const dod = (p, od) => { const k = key(p); if (!S.has(k)) { S.set(k, { p: p.clone(), od: [] }); Q.push(k) } if (od) S.get(k).od.push(od); }
const BUD = process.argv[2], OB = BUD && d.obszary[BUD], [U0, V0, U1, V1] = OB ? OB.r : [-3, -4, 54, 38], wSr = OB ? () => true : (u, v) => u > 0 && u < 51.6 && v > .2 && v < 36
d.sale = d.sale.filter(s => s.b === BUD)
const ST = (process.env.START || (OB ? OB.start.join() : '33.5,30.5,0')).split(',').map(Number); g.ustaw(ST[0], ST[1], ST[2], 0); dod(g.poz)
const t0 = performance.now(); let n = 0
const LIM = +(process.env.LIMIT_S || 180) * 1000
while (Q.length && performance.now() - t0 < LIM) { const k = Q.shift(), s = S.get(k); for (let a = 0; a < 8; a += 2) { g.poz.copy(s.p); g.vy = 0; g.idz(Math.cos(a * Math.PI / 4) * K * 1.02, Math.sin(a * Math.PI / 4) * K * 1.02, .05); for (let i = 0; i < 2; i++) g.idz(0, 0, .5); const p = g.poz; if (p.y < -5 || p.x < U0 || p.x > U1 || -p.z < V0 || -p.z > V1 || (p.y < .2 && !wSr(p.x, -p.z))) continue; dod(p, k); n++ } }
// powrót: przeszukanie wstecz od startu
const st = [...S.keys()][0], W = new Set([st]), R = [st]; while (R.length) for (const k of S.get(R.pop()).od) if (!W.has(k)) { W.add(k); R.push(k) }
const wew = (P, u, v) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > v) !== (P[j][1] > v) && u < (P[j][0] - P[i][0]) * (v - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c }
const zle = []; for (const s of d.sale) { let c = 0, w = 0; for (const [k, q] of S) if (q.p.y > s.z0 - .25 && q.p.y < s.z1 - 1 && wew(s.p, q.p.x, -q.p.z)) { c++; if (W.has(k)) w++ } if (!w) zle.push(`${s.id}(${c ? 'bez powrotu' : 'nieosiągalne'})`) }
console.log(`komórek ${S.size}, w kolejce ${Q.length}, przejść ${n}, sal ${d.sale.length}, bez powrotu komórek ${S.size - W.size}, ${Math.round(performance.now() - t0)} ms`); console.log(zle.length ? 'ŹLE: ' + zle.join(', ') : 'OK: wszystkie pomieszczenia osiągalne w obie strony'); process.exitCode = zle.length ? 1 : 0
