// The edits a drag inside the page asks for.
import type { GroupAction, Move } from './protocol'
import type { Zone } from './zones'

// What is dragged: the binding of a control, or a group by its tab.
export type Origin = { source: string } | { group: Pick<GroupAction, 'key' | 'auto'> }

// The edit of a drag from `origin` to `zone`; null when it lands on no control, or on the control it started at.
export function dragEdit(origin: Origin, zone: Zone): Move | GroupAction | null {
  if (!zone.control) return null
  if ('group' in origin) return { type: 'group', ...origin.group, action: 'move', control: zone.control }
  return zone.control === origin.source ? null : { type: 'move', source: origin.source, ...zone }
}
