// Layers of the map (`docs/layers.md`), numbered from 1 like pages: the layer shown, the layers to show and their
// look, and the cells whose binding falls through from layer 1, the base, or from the Shift bindings.
import type { ControlState, Snapshot } from './protocol'

type Layered = Pick<Snapshot, 'layer' | 'layers'>
// How a layer toggle looks: the layer shown, the layer shown while it is past the last layer with rows (`draft`, as
// the draft page), or another layer.
export type Look = 'shown' | 'draft' | 'dimmed'

// The layer shown: the host sets it from the last layer event (a pick on the panel, a hold at the device).
export function shownOf(snapshot: Layered | null): number {
  return snapshot?.layer ?? 1
}

// The layers to show, from 1: every layer with rows, and the one shown when it is past them (a new layer, or a hold
// of a layer without rows).
export function layersOf(snapshot: Layered | null): number[] {
  const count = snapshot ? Math.max(snapshot.layers, shownOf(snapshot)) : 1
  return Array.from({ length: count }, (_, index) => index + 1)
}

export function lookOf(layer: number, snapshot: Layered | null): Look {
  if (layer !== shownOf(snapshot)) return 'dimmed'
  return layer > (snapshot?.layers ?? 1) ? 'draft' : 'shown'
}

// True when `control` shows a binding of layer 1, or a Shift binding (layer 0), while another layer is shown: a drop
// there makes a row of the layer shown, and edits of the cell change nothing.
export function fallsThrough(control: Pick<ControlState, 'target' | 'layer'>, shown: number): boolean {
  return shown > 1 && Boolean(control.target) && control.layer !== shown
}
