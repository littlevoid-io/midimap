// The pages of the map: the bindings of every page (for the overview) and the page intents.
import { computed, shallowRef } from 'vue'
import type { Bindings, Bound, Target } from '../protocol'
import { restoring } from '../selection'
import { send } from './host'
import { act, acting, selection, snapshot, turn } from './panel'

// The first binding of each control on every page, as the host last sent them.
export const bindings = shallowRef<Bound[]>([])
// The groups a sort would change: the others have no sort button.
export const unsorted = shallowRef<Target[]>([])
// The controls a restore would change, and those of them that are selected: without any, no restore button.
export const restorable = shallowRef<string[]>([])
export const selectedRestorable = computed(() => restoring(selection.value, restorable.value))
// The groups whose pin does not fit: their pin button is muted.
export const unpinnable = shallowRef<Target[]>([])

export function bind(message: Bindings): void {
  unpinnable.value = message.unpinnable
  bindings.value = message.bindings
  unsorted.value = message.unsorted
  restorable.value = message.restorable
}

// Shows the page `page`.
export function show(page: number): void {
  if (snapshot.value) turn(page - snapshot.value.page)
}

// The last page with rows: the draft after it does not count.
export const lastPage = computed(() => (snapshot.value ? snapshot.value.pages - Number(snapshot.value.draft) : 0))

// A new page is the draft after the last page: it is shown, and kept once it gets a binding.
export function addPage(): void {
  show(lastPage.value + 1)
}

// Page `page` takes the place `to`; the pages between move one toward the place it left. The host keeps the page
// shown, under its new number.
export function movePage(page: number, to: number): void {
  send({ ...acting('move', { kind: 'page', name: String(page) }), page: to })
}

// Removes `page`, any page, with its bindings; the pages after it move one back. The host keeps the page shown, or
// shows the one before `page` when it was shown.
export function removePage(page: number): void {
  act('remove', { kind: 'page', name: String(page) })
}
