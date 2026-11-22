<script setup lang="ts">
import { glyphOf, SYMBOLS, type SymbolName } from '../glyphs'

// A symbol of the page (`glyphs.ts`) in the current color. `size`: px of its square; `weight`: `wght` of the font;
// `filled`: `FILL` 1.
const props = withDefaults(defineProps<{ name: SymbolName; size?: number; weight?: number; filled?: boolean }>(), {
  size: 18,
  weight: 400,
})
</script>

<template>
  <span
    class="symbol"
    :style="{
      fontSize: `${props.size}px`,
      fontVariationSettings: `'FILL' ${props.filled ? 1 : 0}, 'wght' ${props.weight}, 'GRAD' 0, 'opsz' 20`,
    }"
    aria-hidden="true"
    >{{ glyphOf(SYMBOLS[props.name]) }}</span
  >
</template>

<style scoped>
/* The box is the em square of the font (see `LightIcon`). */
.symbol {
  display: block;
  flex: none;
  width: 1em;
  height: 1em;
  font-family: 'Material Symbols Rounded';
  line-height: 1;
  white-space: nowrap;
}
</style>
