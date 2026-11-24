// A host for checks in the browser without TouchDesigner: `npm run dev`, then `/fixture.html` (`?editdrive=0`: no
// drive in `edit`). It stands in for the socket of `state/host.ts`: it welcomes the hello of the link, sends `bindings`
// and `state`, applies the messages of the page (`mapper.ts`) and logs each one; the presets travel in `state`.
// `device(control, position)` in the console is device input (`device.ts`). Not part of the build, which takes
// `panel.html` only.
import type { ToHost, ToPage } from '../protocol'
import { answerCurve } from './curves'
import { move, placed } from './device'
import { answer, bindingsOf, snapshotOf } from './mapper'

class FixtureSocket extends EventTarget {
  static readonly OPEN = 1
  readyState = 0

  constructor() {
    super()
    Object.assign(globalThis, { device: (control: string, position: number) => this.device(control, position) })
    setTimeout(() => {
      this.readyState = FixtureSocket.OPEN
      this.dispatchEvent(new Event('open'))
    })
  }

  send(text: string): void {
    const message: ToHost | { type: `link.${string}` } = JSON.parse(text)
    if (message.type === 'link.hello') this.receive({ type: 'link.welcome', version: 1 })
    else if (message.type.startsWith('link.')) return
    else this.apply(message as ToHost)
    console.debug('to host', message)
    this.receive(bindingsOf())
    this.receive(placed(snapshotOf()))
  }

  private apply(message: ToHost): void {
    answer(message)
    answerCurve(message, snapshotOf().selected)
  }

  // A control moved at the device: the host sends `state`.
  private device(control: string, position: number): void {
    move(control, position)
    this.receive(placed(snapshotOf()))
  }

  private receive(message: ToPage | { type: 'link.welcome'; version: number }): void {
    this.dispatchEvent(new MessageEvent('message', { data: JSON.stringify(message) }))
  }
}

globalThis.WebSocket = FixtureSocket as unknown as typeof WebSocket
await import('../main')
