// A host for checks in the browser without TouchDesigner: `npm run dev`, then `/fixture.html` (`?folder=0`: presets
// off; `?editdrive=0`: no drive in `edit`). It stands in for the socket of `state/host.ts`: it sends `bindings` and `state`, applies the messages of the
// page (`surface.ts`) and logs each one. Not part of the build, which takes `view.html` only.
import type { ToHost, ToPage } from '../protocol'
import { answer, bindingsOf, snapshotOf } from './surface'

class FixtureSocket extends EventTarget {
  static readonly OPEN = 1
  readonly readyState = 1

  constructor() {
    super()
    setTimeout(() => this.publish(true))
  }

  send(text: string): void {
    const message: ToHost = JSON.parse(text)
    console.debug('to host', message)
    this.publish(answer(message))
  }

  private publish(listed: boolean): void {
    if (listed) this.receive(bindingsOf())
    this.receive(snapshotOf())
  }

  private receive(message: ToPage): void {
    this.dispatchEvent(new MessageEvent('message', { data: JSON.stringify(message) }))
  }
}

globalThis.WebSocket = FixtureSocket as unknown as typeof WebSocket
await import('../main')
