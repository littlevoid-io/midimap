// The mode of the mapper: the host holds it, every page shows the same. `edit` changes the mapping; `perform` turns
// selection, drags, the tab bar, Delete and page add and remove off, and the cells drive their controls.
import { computed } from 'vue'
import type { Switch } from '../protocol'
import { send } from './host'
import { snapshot } from './panel'

export const mode = computed(() => snapshot.value?.mode ?? 'edit')
export const performing = computed(() => mode.value === 'perform')
// In `edit` the hit areas of the bound cells drive too (`editDrive`, par `Paneldriveinedit` of the host).
export const drivesInEdit = computed(() => snapshot.value?.editDrive ?? false)

export function switchMode(next: Switch['mode']): void {
  send({ type: 'switch', mode: next })
}
