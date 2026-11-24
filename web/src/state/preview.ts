// The preview of an edit: the host says what the edit would change, and the panel marks those controls.
import { ref, shallowRef } from 'vue'
import type { Act, Change, Changes, Edit, Snapshot } from '../protocol'
import { send } from './host'

const SETTLE_MS = 600
// What the previewed edit changes, by control.
export const changes = shallowRef(new Map<string, Change>())
// What the host says about the previewed edit ('' for nothing).
export const note = ref('')
// Why the edit previewed last changes nothing ('' for none): it stays while the edit is previewed, then for WARN_MS;
// asked for by a click (`again`), for WARN_MS from its answer.
export const warning = ref('')
const WARN_MS = 6000
let fading: ReturnType<typeof setTimeout> | undefined
let clicked = false
// The edit previewed last, as JSON, and the id of its request.
let previewed = 'null'
let asked = 0
// The request of the last edit by key (`keyed`).
let quiet = 0
// The targets of the controls in the last state, as JSON; after a drop, those at the drop and the timer of `settle`.
let targets = ''
let dropped: string | null = null
let settling: ReturnType<typeof setTimeout> | undefined

// Marks `found` (none: no marks) with the note of the host, and ends the wait of `settle`.
function show(found: Change[], said = ''): void {
  clearTimeout(settling)
  dropped = null
  changes.value = new Map(found.map((change) => [change.control, change]))
  note.value = said
}

// Starts the time after which the warning goes.
function fade(): void {
  clearTimeout(fading)
  if (warning.value) fading = setTimeout(() => (warning.value = ''), WARN_MS)
}

// Asks the host what `edit` would change (null: nothing is dragged). The marks of the preview before stay until the
// answer comes. `again`: asks also when `edit` is the one previewed last (a click shows its warning again).
export function preview(edit: Edit | null, again = false): void {
  const key = JSON.stringify(edit)
  if (key === previewed && !again) return
  previewed = key
  asked += 1
  clicked = again
  fade()
  if (edit) send({ type: 'preview', id: asked, edit })
  else show([])
}

// An edit by key (a paste): sent at once after its preview, whose answer marks nothing and shows only why the edit
// changes nothing, for WARN_MS.
export function keyed(edit: Act): void {
  preview(edit, true)
  quiet = asked
  send(edit)
}

// The answer of the host; one to an older request is dropped.
export function answered(message: Changes): void {
  if (message.id !== asked) return
  show(message.id === quiet ? [] : message.changes, message.refused ? '' : message.note)
  if (!message.refused) return
  clearTimeout(fading)
  warning.value = message.note
  if (clicked) fade()
}

// A drop: the marks stay until a state has other bindings (the edit arrived), at most SETTLE_MS. Without this the
// panel would show the bindings from before the edit for a moment.
export function settle(): void {
  previewed = 'null'
  asked += 1
  dropped = targets
  settling = setTimeout(() => show([]), SETTLE_MS)
}

// A new state: ends the wait of `settle` when its bindings differ from those at the drop.
export function settled(message: Snapshot): void {
  targets = JSON.stringify(message.controls.map((control) => control.target))
  if (dropped !== null && targets !== dropped) show([])
}
