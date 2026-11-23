// The edits a drag inside the page asks for.
import type { Act, Target } from './protocol'
import type { Zone } from './zones'

// The edit of a drag of `target` (the binding of a control, the selected bindings, or a group by its name) to
// `zone`; null when it lands on no control, or on the control it started at. Only one binding inserts.
export function dragEdit(target: Target, zone: Zone): Act | null {
  const binding = target.kind === 'control'
  if (!zone.control || (binding && target.name === zone.control)) return null
  return { type: 'act', action: 'move', target, control: zone.control, insert: binding && zone.insert, page: 0 }
}
