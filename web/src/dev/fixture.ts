// A host for checks in the browser without TouchDesigner (`fixture.html`, `embed.html`; `?editdrive=0`: no drive in
// `edit`; `?exposed=1`: the warning of a panel open without a key). It sends `welcome` on connect, `bindings` and
// `state` on connect and after each message of the page, applies the messages (`answers.ts`) and logs each one; the presets travel in `state`. Messages pass through `structuredClone` both ways,
// as to a worker. `device(control, position)` in the console is device input (`device.ts`). Not part of the build.
import { protocolVersion } from '../../../spec/protocol.json'
import type { ToHost, ToPage } from '../protocol'
import type { Transport, TransportEvents } from '../transport'
import { answerCurve } from './curves'
import { move, placed } from './device'
import { answer, bindingsOf, snapshotOf } from './answers'

export class FixtureTransport implements Transport {
  private events: TransportEvents | null = null

  connect(events: TransportEvents): void {
    this.events = events
    Object.assign(globalThis, { device: (control: string, position: number) => this.device(control, position) })
    this.receive({ type: 'welcome', protocolVersion })
    this.answer()
  }

  send(message: ToHost): void {
    const copy = structuredClone(message)
    console.debug('to host', copy)
    answer(copy)
    answerCurve(copy, snapshotOf().selected)
    this.answer()
  }

  disconnect(): void {
    this.events = null
  }

  // A control moved at the device: the host sends `state`.
  private device(control: string, position: number): void {
    move(control, position)
    this.receive(placed(snapshotOf()))
  }

  private answer(): void {
    this.receive(bindingsOf())
    this.receive(placed(snapshotOf()))
  }

  // Later, as from another thread.
  private receive(message: ToPage): void {
    const copy = structuredClone(message)
    setTimeout(() => this.events?.receive(copy))
  }
}
