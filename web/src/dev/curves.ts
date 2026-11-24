// The curves of the fixture host: an `update` with a curve sets it on the bindings of its target (a control, the
// selected controls, a group).
import type { ToHost } from '../protocol'
import { BINDINGS } from './layout'

export function answerCurve(message: ToHost, selected: string[]): void {
  if (message.type !== 'update' || !message.properties.curve) return
  const { kind, name } = message.target
  const grouped = Object.keys(BINDINGS).filter((control) => BINDINGS[control].group === name)
  const names = kind === 'control' ? [name] : kind === 'group' ? grouped : selected
  for (const control of names) if (BINDINGS[control]) BINDINGS[control].curve = message.properties.curve
}
