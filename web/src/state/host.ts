// The host of the panel, through the transport of the mounted panel (`transport.ts`). Only this module sends to the
// host. Messages: `spec/protocol.json`.
import type { ToHost } from '../protocol'
import type { Transport } from '../transport'

let transport: Transport | null = null

export function send(message: ToHost): void {
  transport?.send(message)
}

// The transport of the mounted panel; null once it is unmounted.
export function attach(next: Transport | null): void {
  transport = next
}
