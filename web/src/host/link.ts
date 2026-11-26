// The transport of the panel to the browser host (`../transport.ts`): in the page, to the worker through the client
// (`client.ts`). The worker answers a connect with `bindings` and `state`. The element of the panel takes drops of
// targets dragged from the rows of the page (`zone.ts`).
import type { ToHost, ToPage } from '../protocol.ts'
import type { Transport, TransportEvents } from '../transport.ts'
import type { ToWorker } from './messages.ts'
import { DropZone, type Drops } from './zone.ts'

export class WorkerTransport implements Transport {
  private readonly post: (message: ToWorker) => void
  private readonly drops: Drops
  private events: TransportEvents | null = null

  constructor(post: (message: ToWorker) => void, drops: Drops) {
    this.post = post
    this.drops = drops
  }

  connect(events: TransportEvents): void {
    this.events = events
    this.post({ kind: 'connect' })
  }

  send(message: ToHost): void {
    if (this.events) this.post({ kind: 'panel', message })
  }

  disconnect(): void {
    this.events = null
  }

  mount(element: HTMLElement): () => void {
    const zone = new DropZone(element, this.drops)
    return () => zone.destroy()
  }

  // A message of the host for the panel.
  receive(message: ToPage): void {
    this.events?.receive(message)
  }

  // The host is gone: the panel shows `reason`.
  close(reason: string): void {
    this.events?.closed(reason)
  }
}
