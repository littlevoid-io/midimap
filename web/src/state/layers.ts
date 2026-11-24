// The layers of the map: the one shown, the layers to show, and the pick (`Layer` of the host). The host holds them,
// so every page shows the same.
import { computed } from 'vue'
import { layersOf, lookOf, shownOf } from '../layers'
import { send } from './host'
import { snapshot } from './panel'

export const shown = computed(() => shownOf(snapshot.value))
export const layers = computed(() => layersOf(snapshot.value))
// The layer shown is past the last layer with rows: kept once it gets a binding.
export const draft = computed(() => lookOf(shown.value, snapshot.value) === 'draft')

// Shows and edits layer `layer`, on the device too, also while a layer is held there.
export function pickLayer(layer: number): void {
  send({ type: 'layer', layer })
}

// A new layer is the one after the last layer with rows: it is shown, and kept once it gets a binding.
export function addLayer(): void {
  pickLayer((snapshot.value?.layers ?? 1) + 1)
}
