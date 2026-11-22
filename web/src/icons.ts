// The icons a profile can print on a control (`icon` column): Lucide names. Only these are bundled.
import { ChevronDown, ChevronLeft, ChevronRight, ChevronUp, Circle, Play, Square } from '@lucide/vue'

export const ICONS = {
  'chevron-up': ChevronUp,
  'chevron-down': ChevronDown,
  'chevron-left': ChevronLeft,
  'chevron-right': ChevronRight,
  circle: Circle,
  play: Play,
  square: Square,
}

export function isIcon(name: string): name is keyof typeof ICONS {
  return name in ICONS
}
