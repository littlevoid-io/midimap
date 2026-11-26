// Hands each message of the host to the state it changes.
import type { Bindings, ToPage } from '../protocol'
import { hover, leave, locate } from './drag'
import { told } from './keys'
import { landed } from './lasso'
import { building, clear, controls, update } from './panel'
import { bind } from './pages'
import { pointed } from './pointer'
import { answered, settled } from './preview'
import { touch } from './touch'

const UNBOUND: Bindings = { type: 'bindings', bindings: [], unsorted: [], restorable: [], unpinnable: [] }

export function receive(message: ToPage): void {
  if (message.type === 'changes') answered(message)
  else if (message.type === 'bindings') bind(message)
  else if (message.type === 'hover') hover(message)
  else if (message.type === 'leave') leave()
  else if (message.type === 'locate') locate(message)
  else if (message.type === 'keys') told(message)
  else if (message.type === 'pointer') pointed(message)
  else if (message.type === 'building') building.value = message.running
  if (message.type !== 'state') return
  settled(message)
  touch(controls.value, message.controls)
  update(message)
  landed()
}

// The panel is unmounted: a later mount shows nothing of this host until its own host sends.
export function forget(): void {
  clear()
  bind(UNBOUND)
}
