<script setup lang="ts">
import { BUILT, spoken } from '../state/version'
</script>

<template>
  <!-- In place of the panel while the host speaks another version of the messages: none of them is applied. -->
  <div role="alert" class="flex h-full flex-col items-center justify-center gap-2 px-6 text-center text-value">
    <b class="font-medium text-alert">Protocol mismatch</b>
    <p class="text-ink-1">The host speaks protocol version {{ spoken }}; this page was built for version {{ BUILT }}.</p>
    <p class="text-ink-3">
      Build the page from the same midimap as the host (in TouchDesigner: Rebuild Panel on the midimap COMP), then
      reload it.
    </p>
  </div>
</template>
