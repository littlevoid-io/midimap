// The mapper in a Web Worker: the page posts device input and a flush per animation frame (`messages.ts`).
import type { FromThread, ToThread } from './messages.ts'
import { startMapper } from './runtime.ts'
import { Thread } from './thread.ts'

const scope = self as DedicatedWorkerGlobalScope
let thread: Thread | null = null

function post(message: FromThread): void {
  scope.postMessage(message)
}

async function start(base: string): Promise<void> {
  const { mapper, steps } = await startMapper(base)
  thread = new Thread(mapper)
  post({ kind: 'ready', steps, start: mapper.start() })
}

async function handle(message: ToThread): Promise<void> {
  if (message.kind === 'start') return start(message.base)
  if (thread === null) throw new Error(`${message.kind} before start`)
  if (message.kind === 'receive') thread.receive(message.message)
  else if (message.kind === 'flush') post({ kind: 'frame', frame: thread.flush() })
  else if (message.kind === 'forget') thread.forget()
  else post({ kind: 'report', report: await thread.bench(message.seconds, message.rate) })
}

// A worker's rejected promise does not reach the page: the error goes back as a message.
scope.onmessage = (event: MessageEvent<ToThread>) =>
  void handle(event.data).catch((error: unknown) => post({ kind: 'error', message: String(error) }))
