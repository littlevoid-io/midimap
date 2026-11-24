// Layers of the map (`docs/layers.md`), numbered from 1 like pages: the layer shown, the layers to show, and the
// cells whose binding falls through from layer 1, the base.
import type { ControlState, Snapshot } from './protocol'

type Layered = Pick<Snapshot, 'layer' | 'held' | 'layers'>

// The layer shown: the one held at the device, else the one picked.
export function shownOf(snapshot: Layered | null): number {
  return snapshot ? snapshot.held || snapshot.layer : 1
}

// The layers to show, from 1: every layer with rows, and the one shown when it is past them (a new layer, or a hold
// of a layer without rows).
export function layersOf(snapshot: Layered | null): number[] {
  const count = snapshot ? Math.max(snapshot.layers, shownOf(snapshot)) : 1
  return Array.from({ length: count }, (_, index) => index + 1)
}

// True when `control` shows a binding of layer 1 while another layer is shown: a drop there makes a row of the layer
// shown, and edits of the cell change nothing.
export function fallsThrough(control: Pick<ControlState, 'target' | 'layer'>, shown: number): boolean {
  return shown > 1 && Boolean(control.target) && control.layer !== shown
}
