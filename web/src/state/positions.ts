// Whether bound encoders and faders show where their control is at the device and the travel left until pickup:
// `positions` of the state (par `Panelhardwarepositions` of the host), the same on every page. No state yet: no controls.
import { computed } from 'vue'
import { snapshot } from './panel'

export const positions = computed(() => snapshot.value?.positions ?? false)
