// Spike page: the mapper core in Pyodide, on the page or in a worker (`?thread=worker`). `?bench=<seconds>` runs the
// benchmark once the mapper is ready. Web MIDI starts only on `Connect MIDI`.
import { Sender } from './events.ts'
import { Midi } from './midi.ts'
import { PagePort, type Port, WorkerPort } from './ports.ts'
import { element, Frames, ports, show } from './view.ts'

const RATE = 1000
const query = new URLSearchParams(location.search)
const thread = query.get('thread') === 'worker' ? 'worker' : 'page'
const base = new URL('.', location.href).href
const port: Port = thread === 'worker' ? new WorkerPort(base) : new PagePort(base)
const midi = new Midi()
const frames = new Frames()

function animate(): void {
  port.frame()
  requestAnimationFrame(animate)
}

async function bench(seconds: number): Promise<void> {
  show('status', `${thread}: benchmark, ${seconds} s at ${RATE} Hz`)
  const report = await port.bench(seconds, RATE)
  show('report', { thread, ...report })
  show('status', `${thread}: benchmark done`)
}

async function connect(): Promise<void> {
  await midi.connect()
  ports('inputs', midi.inputs())
  ports('outputs', midi.outputs())
  show('midi', `${midi.inputs().length} inputs, ${midi.outputs().length} outputs; SysEx granted`)
}

async function start(): Promise<void> {
  const ready = await port.ready
  show('status', `${thread}: ready`)
  show('start', { thread, untilFirstEvent: ready.at, ...ready.steps })
  port.listen((frame) => {
    midi.send(frame.feedback)
    frames.add(frame)
  })
  requestAnimationFrame(animate)
  wire(ready.start)
  const seconds = Number(query.get('bench'))
  if (seconds > 0) await bench(seconds)
}

function wire(startBytes: number[]): void {
  element('bench').onclick = () => void bench(60)
  element('synthetic').onclick = () => void new Sender((message) => port.send(message), RATE, RATE).run()
  element('connect').onclick = () => void connect().catch((error: unknown) => show('midi', String(error)))
  const inputs = element<HTMLSelectElement>('inputs')
  inputs.onchange = () => midi.listen(inputs.value, port)
  const outputs = element<HTMLSelectElement>('outputs')
  outputs.onchange = () => {
    midi.choose(outputs.value, startBytes)
    port.forget()
  }
}

show('status', `${thread}: starting`)
start().catch((error: unknown) => show('status', `${thread}: ${String(error)}`))
