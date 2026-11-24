// A host for checks in the browser without TouchDesigner: `npm run dev`, then `/fixture.html` (`?editdrive=0`: no
// drive in `edit`). It stands in for the socket of `state/host.ts`: it sends `bindings` and `state`, applies the messages of the
// page (`mapper.ts`) and logs each one; the presets travel in `state`. `device(control, position)` in the console is
// device input (`device.ts`). Not part of the build, which takes `panel.html` only.
import type { ToHost, ToPage } from '../protocol'
import { answerCurve } from './curves'
import { move, placed } from './device'
import { answer, bindingsOf, snapshotOf } from './mapper'

class FixtureSocket extends EventTarget {
  static readonly OPEN = 1
  readonly readyState = 1

  constructor() {
    super()
    Object.assign(globalThis, { device: (control: string, position: number) => this.device(control, position) })
    setTimeout(() => {
      this.receive(bindingsOf())
      this.receive(placed(snapshotOf()))
    })
  }

  send(text: string): void {
    const message: ToHost = JSON.parse(text)
    console.debug('to host', message)
    answer(message)
    answerCurve(message, snapshotOf().selected)
    this.receive(bindingsOf())
    this.receive(placed(snapshotOf()))
  }

  // A control moved at the device: the host sends `state`.
  private device(control: string, position: number): void {
    move(control, position)
    this.receive(placed(snapshotOf()))
  }

  private receive(message: ToPage): void {
    this.dispatchEvent(new MessageEvent('message', { data: JSON.stringify(message) }))
  }
}

globalThis.WebSocket = FixtureSocket as unknown as typeof WebSocket
await import('../main')
