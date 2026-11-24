// Layers of the map (`docs/layers.md`): the layer shown, and the cells whose binding falls through from the base.
import type { ControlState, Snapshot } from './protocol'

// The layer shown: the one held at the device, else the one picked; empty: the base layer.
export function shownOf(snapshot: Pick<Snapshot, 'layer' | 'held'> | null): string {
  return snapshot ? snapshot.held || snapshot.layer : ''
}

// True when `control` shows a binding of the base layer while another layer is shown: a drop there makes a row of
// the layer shown, and edits of the cell change nothing.
export function fallsThrough(control: Pick<ControlState, 'target' | 'layer'>, shown: string): boolean {
  return Boolean(shown && control.target && control.layer !== shown)
}
