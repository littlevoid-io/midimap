// Hands each message of the host to the state it changes; only once the host welcomed the page in its version.
import type { Bindings, ToPage } from '../protocol'
import { hover, leave, locate } from './drag'
import { told } from './keys'
import { landed } from './lasso'
import { building, clear, controls, closed as gone, update } from './panel'
import { bind } from './pages'
import { pointed } from './pointer'
import { answered, settled } from './preview'
import { touch } from './touch'
import { spoken, understood } from './version'

const UNBOUND: Bindings = { type: 'bindings', bindings: [], unsorted: [], restorable: [], unpinnable: [] }

export function receive(message: ToPage): void {
  if (message.type === 'welcome') welcome(message.protocolVersion)
  if (!understood.value) return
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

// A host of another version: nothing of an earlier host stays on the panel.
function welcome(version: number): void {
  spoken.value = version
  if (!understood.value) wipe()
}

// The host is gone, for `reason`: the next host welcomes the page again.
export function closed(reason: string): void {
  spoken.value = null
  gone(reason)
}

// The panel is unmounted: a later mount shows nothing of this host until its own host sends.
export function forget(): void {
  spoken.value = null
  wipe()
}

function wipe(): void {
  clear()
  bind(UNBOUND)
}
