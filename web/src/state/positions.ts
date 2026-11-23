// Whether bound encoders and faders show where their control is at the device and the travel left until pickup:
// `positions` of the state (par `Showhardwarepositions` of the host), the same on every page. No state yet: no controls.
import { computed } from 'vue'
import { snapshot } from './map'

export const positions = computed(() => snapshot.value?.positions ?? false)
