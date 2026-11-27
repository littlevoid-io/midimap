// The dev server of the shots, run as a process of its own by `server.ts`: `vite.config.ts` with the host and port
// given, `--strictPort`, no file watcher and no HMR, so edits of the sources during a run reload no page.
// Usage: `node scripts/screenshots/serve.ts <host> <port>`.
import { createServer } from 'vite'
import { WEB } from '../../build/paths.ts'

const [host, port] = process.argv.slice(2)
const server = await createServer({
  root: WEB,
  clearScreen: false,
  server: { host, port: Number(port), strictPort: true, hmr: false, watch: null },
})
await server.listen()
