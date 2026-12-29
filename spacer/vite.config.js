import { defineConfig } from 'vite'
import { writeFileSync, mkdirSync } from 'node:fs'
import { basename } from 'node:path'
// tylko w trybie deweloperskim: zapis zrzutów kontrolnych do katalogu z ZRZUTY (domyślnie ../model/kontrola)
const zrzut = { name: 'zrzut', apply: 'serve', configureServer(s) { s.middlewares.use('/zrzut', (q, o) => { if (q.method !== 'POST') return o.end(); const b = []; q.on('data', c => b.push(c)); q.on('end', () => { const k = process.env.ZRZUTY || '../model/kontrola', n = basename(new URL(q.url, 'http://x').searchParams.get('n') || 'zrzut.jpg'); if (!/^[\w-]+\.jpg$/.test(n)) { o.statusCode = 400; return o.end() } mkdirSync(k, { recursive: true }); writeFileSync(k + '/' + n, Buffer.from(Buffer.concat(b).toString().split(',')[1], 'base64')); o.end('ok') }) }) } }
export default defineConfig({ base: './', plugins: [zrzut], server: { host: 'localhost', watch: { ignored: ['**/public/**'] } }, build: { chunkSizeWarningLimit: 2000 } })
