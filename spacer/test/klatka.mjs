// kontrola jednej klatki: node test/klatka.mjs u0 v0 u1 v1 start_u start_v start_z
import * as THREE from 'three'
import { MeshBVH } from 'three-mesh-bvh'
import { readFileSync } from 'node:fs'
globalThis.addEventListener = () => {}; globalThis.matchMedia = () => ({ matches: false }); globalThis.document = {}
const { Gracz } = await import('../src/gracz.js'); const D = new URL('../public/dane/', import.meta.url), b = readFileSync(new URL('kolizje.bin', D)), [u0, v0, u1, v1, su, sv, sz] = process.argv.slice(2).map(Number)
const a = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)), t = []; for (let i = 0; i < a.length; i += 9) { const x = [a[i], a[i + 3], a[i + 6]], z = [-a[i + 2], -a[i + 5], -a[i + 8]]; if (Math.max(...x) > u0 - 1 && Math.min(...x) < u1 + 1 && Math.max(...z) > v0 - 1 && Math.min(...z) < v1 + 1) for (let j = 0; j < 9; j++) t.push(a[i + j]) }
const kg = new THREE.BufferGeometry(); kg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(t), 3)); const g = new Gracz(new THREE.PerspectiveCamera(), new MeshBVH(kg), [], { addEventListener() {} })
const K = .15, S = new Map(), Q = [], key = p => `${Math.round(p.x / K)},${Math.round(p.z / K)},${Math.round(p.y / .12)}`; const d = p => { const k = key(p); if (!S.has(k)) { S.set(k, p.clone()); Q.push(k) } }; g.ustaw(su, sv, sz, 0); d(g.poz); const t0 = performance.now()
while (Q.length && performance.now() - t0 < 50000) { const s = S.get(Q.shift()); for (let i = 0; i < 4; i++) { g.poz.copy(s); g.vy = 0; g.idz([K, -K, 0, 0][i] * 1.02, [0, 0, K, -K][i] * 1.02, .05); g.idz(0, 0, .5); const p = g.poz; if (p.x > u0 && p.x < u1 && -p.z > v0 && -p.z < v1) d(p) } }
const P = [...S.values()].sort((a, b) => b.y - a.y); console.log('komórek', P.length, 'kolejka', Q.length, 'z', P.at(-1).y.toFixed(2), '..', P[0].y.toFixed(2)); console.log('najwyżej:', P.slice(0, 5).map(p => [p.x, -p.z, p.y].map(q => q.toFixed(2)).join('/')).join('  '))
