// Serves the browser host on an endpoint (the scope of the worker, or an end of a channel in a test): the first
// message, `start`, boots the bridge; the messages that arrive meanwhile wait. A failed boot goes to the page as `error`.
import type { Config, Endpoint, FromWorker, Times, ToWorker } from '../messages.ts'
import type { Bridge } from './python.ts'
import { Runtime, type Timing } from './runtime.ts'

// Builds the bridge for `config` with the files at `base`, and the times it took.
export type Boot = (
  base: string,
  config: Config,
) => Promise<{ bridge: Bridge; times: Pick<Times, 'runtime' | 'sources'> }>

export class Server {
  private readonly endpoint: Endpoint<FromWorker, ToWorker>
  private readonly boot: Boot
  private readonly timing: Timing
  private readonly waiting: ToWorker[] = []
  private runtime: Runtime | null = null

  constructor(endpoint: Endpoint<FromWorker, ToWorker>, boot: Boot, timing: Timing) {
    this.endpoint = endpoint
    this.boot = boot
    this.timing = timing
    endpoint.onmessage = (event) => this.handle(event.data)
  }

  private handle(message: ToWorker): void {
    if (message.kind === 'start') void this.start(message.base, message.config).catch((error) => this.fail(error))
    else if (this.runtime) this.runtime.handle(message)
    else this.waiting.push(message)
  }

  // Boots, loads the host (`load`: the map, the device), then takes the messages that waited.
  private async start(base: string, config: Config): Promise<void> {
    const begin = performance.now()
    const { bridge, times } = await this.boot(base, config)
    const built = performance.now()
    this.runtime = new Runtime(bridge, this.timing, (message) => this.endpoint.postMessage(message))
    this.runtime.handle({ kind: 'load' })
    const done = performance.now()
    this.endpoint.postMessage({ kind: 'ready', times: { ...times, host: done - built, total: done - begin } })
    for (const message of this.waiting.splice(0)) this.handle(message)
  }

  private fail(error: unknown): void {
    this.endpoint.postMessage({ kind: 'error', message: String(error) })
  }
}
