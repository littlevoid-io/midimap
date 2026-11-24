// A host for checks in the browser without TouchDesigner: `npm run dev`, then `/fixture.html` (`?editdrive=0`: no
// drive in `edit`). It stands in for the socket of `state/host.ts`: it sends `bindings` and `state`, applies the messages of the
// page (`mapper.ts`) and logs each one; the presets travel in `state`. Not part of the build, which takes `panel.html` only.
import type { ToHost, ToPage } from '../protocol'
import { answerCurve } from './curves'
import { answer, bindingsOf, snapshotOf } from './mapper'

class FixtureSocket extends EventTarget {
  static readonly OPEN = 1
  readonly readyState = 1

  constructor() {
    super()
    setTimeout(() => {
      this.receive(bindingsOf())
      this.receive(snapshotOf())
    })
  }

  send(text: string): void {
    const message: ToHost = JSON.parse(text)
    console.debug('to host', message)
    answer(message)
    answerCurve(message, snapshotOf().selected)
    this.receive(bindingsOf())
    this.receive(snapshotOf())
  }

  private receive(message: ToPage): void {
    this.dispatchEvent(new MessageEvent('message', { data: JSON.stringify(message) }))
  }
}

globalThis.WebSocket = FixtureSocket as unknown as typeof WebSocket
await import('../main')
