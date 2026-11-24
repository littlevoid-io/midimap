// The actions the tab bar offers for the selection on the layer shown (`toolsOf`).
import { computed } from 'vue'
import { toolsOf } from '../tools'
import { shown } from './layers'
import { selectedRestorable, unpinnable, unsorted } from './pages'
import { selection } from './panel'

export const tools = computed(() =>
  toolsOf(selection.value, {
    shown: shown.value,
    restorable: selectedRestorable.value,
    unsorted: unsorted.value,
    unpinnable: unpinnable.value,
  }),
)
