// The Vite dev server of the shots (`serve.ts`): a node process of its own on `PORT` (strict port), stopped by its
// PID; the port must be free before the start and after the stop.
import { spawn, type ChildProcess } from 'node:child_process'
import { once } from 'node:events'
import { createServer } from 'node:net'
import { resolve } from 'node:path'
import { setTimeout as delay } from 'node:timers/promises'
import { WEB } from '../../build/paths.ts'

const HOST = '127.0.0.1'
const PORT = 5191
export const ORIGIN = `http://${HOST}:${PORT}`
const SERVE = resolve(WEB, 'scripts/screenshots/serve.ts')
const START_MS = 60_000

// `once` rejects on an `error` event: EADDRINUSE while the port is taken.
async function checkFree(): Promise<void> {
  const probe = createServer()
  try {
    probe.listen(PORT, HOST)
    await once(probe, 'listening')
  } catch {
    throw new Error(`port ${PORT} is taken`)
  }
  probe.close()
  await once(probe, 'close')
}

function running(server: ChildProcess): boolean {
  return server.exitCode === null && server.signalCode === null
}

// Waits until the server answers, or fails when it exits or takes longer than START_MS.
async function answering(server: ChildProcess, page: string): Promise<void> {
  const deadline = performance.now() + START_MS
  while (performance.now() < deadline) {
    if (!running(server)) throw new Error(`vite exited with code ${server.exitCode}`)
    const ok = await fetch(`${ORIGIN}${page}`).then(
      (response) => response.ok,
      () => false,
    )
    if (ok) return
    await delay(100)
  }
  throw new Error(`vite did not answer on ${ORIGIN} within ${START_MS} ms`)
}

// Starts the server; it answers for `page` once it resolves.
export async function startServer(page: string): Promise<ChildProcess> {
  await checkFree()
  const server = spawn(process.execPath, [SERVE, HOST, String(PORT)], {
    cwd: WEB,
    stdio: ['ignore', 'ignore', 'inherit'],
  })
  await answering(server, page)
  return server
}

export async function stopServer(server: ChildProcess): Promise<void> {
  if (running(server) && server.pid) {
    const exited = once(server, 'exit')
    process.kill(server.pid)
    await exited
  }
  await checkFree()
}
