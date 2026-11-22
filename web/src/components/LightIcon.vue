<script setup lang="ts">
import { computed } from 'vue'
import { ICONS, type IconName } from '../icons'
import type { IconLight } from '../lights'

// A printed icon that is the light of its button, a glyph of the symbol font (`icons.ts`): filled in the tone of an
// empty track without a binding; hollow in the lit tone at rest for a pulse, a momentary or an action; else the dim
// symbol under the lit one, which shows at the level of the light. Size and axes: `--icon-*` in `styles.css`.
const props = defineProps<{ name: IconName; light: IconLight }>()
const icon = computed(() => ICONS[props.name])
</script>

<template>
  <span
    class="icon"
    :class="[light.state, light.state === 'hollow' && icon.hollow, { 'glow-svg': light.state !== 'none' }]"
    :data-icon="name"
    aria-hidden="true"
    >{{ icon.glyph
    }}<span v-if="light.state === 'level'" class="lit" :style="{ opacity: light.level }">{{ icon.glyph }}</span></span
  >
</template>

<style scoped>
/* The box is the em square of the font, which holds the whole symbol: line height 1 sets the baseline at its bottom
   (ascender 1.1 em, descender 0.1 em). */
.icon {
  --icon-fill: 1;
  position: relative;
  display: block;
  width: 1em;
  height: 1em;
  font-family: 'Material Symbols Rounded';
  font-size: var(--icon-size);
  line-height: 1;
  white-space: nowrap;
  font-variation-settings:
    'FILL' var(--icon-fill),
    'wght' var(--icon-weight),
    'GRAD' var(--icon-grade),
    'opsz' var(--icon-optical);
}
.none {
  color: var(--color-off);
}
.hollow {
  --icon-fill: 0;
  color: var(--lit);
}
/* The outline of the symbol, centred on its edge; a rounded symbol has no corner to join. */
.stroke {
  color: transparent;
  -webkit-text-stroke: var(--icon-outline) var(--lit);
}
.level {
  color: var(--dim);
}
.lit {
  position: absolute;
  inset: 0;
  color: var(--lit);
}
</style>
