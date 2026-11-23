<script setup lang="ts">
import { computed, useTemplateRef } from 'vue'
import { dotsOf } from '../overview'
import { barOf } from '../reorder'
import { controls, snapshot } from '../state/panel'
import { performing } from '../state/mode'
import { addPage, bindings, lastPage, removePage } from '../state/pages'
import { clicked, grab, held, place } from '../state/reorder'
import IconButton from './IconButton.vue'
import PanelTooltip from './PanelTooltip.vue'
import PageDots from './PageDots.vue'
import SymbolIcon from './SymbolIcon.vue'

// Every page as a small map; a click shows the page. The draft (the empty page after the last one) has a dashed
// frame and a dimmed, blurred `Draft` cover. In `edit`: a page thumb has a remove button at its top right while
// hovered or focused, and on a coarse pointer (touch, no hover) on the page shown; none while one page is left. A
// thumb of a page with rows drags along the others to move its page (`state/reorder`); a bar marks where it lands.
// After the last thumb an empty, dimmed thumb with `+` shows the draft: a new page at the end. None while the draft
// is shown.
const pages = computed(() => dotsOf(controls.value, bindings.value, snapshot.value?.pages ?? 0))
const empty = computed(() => dotsOf(controls.value, [], 1)[0] ?? [])
const draft = computed(() => (snapshot.value?.draft ? snapshot.value.page : 0))
const removable = computed(() => !performing.value && pages.value.length > 1 && !place.value)
const addable = computed(() => !performing.value && !draft.value && Boolean(snapshot.value))
// The landing bar beside each thumb while one is dragged.
const bars = computed(() => pages.value.map((_, index) => barOf(index + 1, held.value, place.value)))
const nav = useTemplateRef<HTMLElement>('nav')
const CURRENT = 'bg-white/7 inset-ring inset-ring-white/30'
const DRAFT = 'bg-white/7 outline-1 -outline-offset-1 outline-dashed outline-white/40'
const CENTER = 'absolute inset-0 flex items-center justify-center'
const REMOVE =
  'pointer-events-none absolute top-0.5 -right-1.5 grid size-4 place-items-center rounded-full bg-raised text-ink-2 opacity-0 inset-ring inset-ring-hair-2 group-hover:pointer-events-auto group-hover:opacity-100 group-has-focus-visible:pointer-events-auto group-has-focus-visible:opacity-100 hover:text-alert'
const SHOWN = 'pointer-coarse:pointer-events-auto pointer-coarse:opacity-100'
// The landing bar, in the middle of the 4 px gap beside a thumb.
const BAR = 'pointer-events-none absolute inset-y-0 w-0.5 rounded-full bg-ink-1'

// Pages with rows move in `edit` while there are two or more; the draft stays last.
function movable(page: number): boolean {
  return !performing.value && lastPage.value > 1 && page <= lastPage.value
}

// A press with the main button on a movable thumb holds it; the centers of the thumbs give its landing place.
function pressed(page: number, event: PointerEvent): void {
  if (event.button !== 0 || !movable(page)) return
  const thumbs = [...(nav.value?.querySelectorAll('[data-thumb]') ?? [])].slice(0, lastPage.value)
  const centers = thumbs.map((thumb) => thumb.getBoundingClientRect()).map((box) => box.left + box.width / 2)
  grab(page, event, centers)
}
</script>

<template>
  <nav ref="nav" class="flex items-center gap-1">
    <span
      v-for="(dots, index) in pages"
      :key="index"
      class="group relative"
      :class="{ 'opacity-40': place > 0 && index + 1 === held }"
    >
      <i v-if="bars[index]" :class="[BAR, bars[index] === 'before' ? '-left-[3px]' : '-right-[3px]']" />
      <PanelTooltip
        :text="index + 1 === draft ? `Page ${index + 1}: draft, gone once left without a binding` : `Page ${index + 1}`"
      >
        <button
          data-thumb
          :aria-label="`Page ${index + 1}`"
          class="relative block rounded-control px-1 py-0.5 group-hover:bg-white/10"
          :class="[
            index + 1 === draft ? DRAFT : index + 1 === snapshot?.page ? CURRENT : '',
            movable(index + 1) && 'cursor-grab',
          ]"
          @pointerdown="pressed(index + 1, $event)"
          @click="clicked(index + 1, $event)"
        >
          <PageDots :dots />
          <span
            v-if="index + 1 === draft"
            :class="CENTER"
            class="rounded-control bg-black/45 text-name font-medium text-ink-1 backdrop-blur-[1.5px]"
          >
            Draft
          </span>
        </button>
      </PanelTooltip>
      <PanelTooltip v-if="removable" :text="`Remove page ${index + 1}`">
        <button
          :aria-label="`Remove page ${index + 1}`"
          :class="[REMOVE, index + 1 === snapshot?.page && SHOWN]"
          @click="removePage(index + 1)"
        >
          <SymbolIcon name="remove" :size="12" />
        </button>
      </PanelTooltip>
    </span>
    <IconButton v-if="addable" label="Add a page at the end" class="relative px-1 py-0.5" @click="addPage">
      <PageDots :dots="empty" class="opacity-40" />
      <span :class="CENTER"><SymbolIcon name="add" :size="16" /></span>
    </IconButton>
  </nav>
</template>
