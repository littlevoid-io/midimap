// The layers of the fixture host (`docs/layers.md`): the current layer, Shift Layer held, and a pick that pauses the
// hold until the next hold event. The fixture has rows on layer 1 only: on another layer every binding falls through.
import actions from '../../../spec/actions.json'

const LAYERS = 2
const STEPS: Record<string, number> = actions.steps
const layers = { current: 1, held: false, paused: false }

// True while Shift Layer is held and no pick paused it: the Shift bindings are live.
export function shifted(): boolean {
  return layers.held && !layers.paused
}

export function shownLayer(): number {
  return shifted() ? Math.min(layers.current + 1, Math.max(layers.current, LAYERS + 1)) : layers.current
}

export function pickLayer(layer: number): void {
  layers.current = layer
  layers.paused = layers.held
}

export function holdLayer(held: boolean): void {
  layers.held = held
  layers.paused = false
}

// Steps the current layer for a layer step action (`target`); false for any other target.
export function stepLayer(target: string): boolean {
  if (!STEPS[target]) return false
  layers.current = Math.min(Math.max(layers.current + STEPS[target], 1), LAYERS + 1)
  return true
}

export function layerCount(): number {
  return LAYERS
}
