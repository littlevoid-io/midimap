// Hands each message of the host to the state it changes.
import type { ToPage } from '../protocol'
import { hover, leave, locate } from './drag'
import { told } from './keys'
import { building, controls, update } from './panel'
import { bind } from './pages'
import { pointed } from './pointer'
import { answered, settled } from './preview'
import { touch } from './touch'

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
}
