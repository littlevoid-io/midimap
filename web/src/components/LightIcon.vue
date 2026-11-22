<script setup lang="ts">
import type { Component } from 'vue'
import type { IconLight } from '../lights'

// A printed icon that is the light of its button: neutral without a binding, a thin line in the lit tone at rest for
// a pulse, else the dim icon under the lit one, which shows at the level of the light.
defineProps<{ icon: Component; light: IconLight }>()
const STROKE = { thin: 1.25, solid: 2.25 }
</script>

<template>
  <span class="relative size-4">
    <component :is="icon" v-if="light.state === 'none'" class="absolute inset-0 size-full text-ink-3" />
    <component
      :is="icon"
      v-else-if="light.state === 'hollow'"
      class="lit glow-svg absolute inset-0 size-full"
      :stroke-width="STROKE.thin"
    />
    <template v-else>
      <component :is="icon" class="dim absolute inset-0 size-full" :stroke-width="STROKE.solid" />
      <component
        :is="icon"
        class="lit glow-svg absolute inset-0 size-full"
        :stroke-width="STROKE.solid"
        :style="{ opacity: light.level }"
      />
    </template>
  </span>
</template>

<style scoped>
.dim {
  color: var(--dim);
}
.lit {
  color: var(--lit);
}
</style>
