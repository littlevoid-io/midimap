// The one link of the panel to its host: TouchDesigner over a socket (`socket.ts`), the fixture host (`dev/fixture.ts`)
// or a host in a worker. Messages are those of `spec/protocol.json`, plain JSON data: they survive `structuredClone`,
// so `postMessage` carries them as they are. Both directions are asynchronous: the panel waits for no answer.
import type { ToHost, ToPage } from './protocol'

export interface TransportEvents {
  // Each message of the host.
  receive(message: ToPage): void
  // The host is gone; `reason` shows in the status line until the host sends a state again.
  closed(reason: string): void
}

export interface Transport {
  // Starts the link: from now on `events` gets the messages of the host. A transport that reconnects does so on its
  // own; the host sends `bindings` and `state` on each connect.
  connect(events: TransportEvents): void
  // A message to the host; dropped while not connected.
  send(message: ToHost): void
  // Ends the link: no more events.
  disconnect(): void
  // The panel fills `element` now; the returned function undoes what this did. The browser host takes drops of page
  // rows there (`host/zone.ts`).
  mount?(element: HTMLElement): () => void
}
