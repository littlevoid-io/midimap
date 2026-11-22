// Whether bound encoders and faders show where their control is at the device and the travel left until pickup. The
// header toggles it.
import { ref } from 'vue'

export const positions = ref(true)

export function togglePositions(): void {
  positions.value = !positions.value
}
