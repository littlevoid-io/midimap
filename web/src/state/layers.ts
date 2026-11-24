// The layers of the map: the one shown, the one held at the device, the named ones, and the pick (`Layer` of the
// host). The host holds them, so every page shows the same.
import { computed } from 'vue'
import { shownOf } from '../layers'
import { send } from './host'
import { snapshot } from './panel'

export const shown = computed(() => shownOf(snapshot.value))
export const held = computed(() => snapshot.value?.held ?? '')
export const layers = computed(() => snapshot.value?.layers ?? [])

// Shows and edits the layer `name`, on the device too; empty: the base layer.
export function pickLayer(name: string): void {
  send({ type: 'layer', name })
}
