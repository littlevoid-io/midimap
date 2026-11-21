// Hands each message of the host to the state it changes. `bindings` (every page) has no consumer yet.
import type { ToPage } from '../protocol'
import { hover, leave, locate } from './drag'
import { update } from './map'
import { answered, settled } from './preview'

export function receive(message: ToPage): void {
  if (message.type === 'changes') answered(message)
  else if (message.type === 'hover') hover(message)
  else if (message.type === 'leave') leave()
  else if (message.type === 'locate') locate(message)
  if (message.type !== 'state') return
  settled(message)
  update(message)
}
