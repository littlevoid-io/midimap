// Whether the panel shows the names of the controls (`k1`, `pageup`) and the help line. `?` or the footer toggles it.
import { ref } from 'vue'

export const names = ref(false)

export function toggleNames(): void {
  names.value = !names.value
}
