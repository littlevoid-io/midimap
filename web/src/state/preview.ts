// The preview of an edit: the host says what the edit would change, and the map marks those controls.
import { ref, shallowRef } from 'vue'
import type { Change, Changes, Edit, Snapshot } from '../protocol'
import { send } from './host'

const SETTLE_MS = 600
// What the previewed edit changes, by control.
export const changes = shallowRef(new Map<string, Change>())
// What the host says about the previewed edit ('' for nothing).
export const note = ref('')
// The edit previewed last, as JSON, and the id of its request.
let previewed = 'null'
let asked = 0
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

// Asks the host what `edit` would change (null: nothing is dragged). The marks of the preview before stay until the
// answer comes.
export function preview(edit: Edit | null): void {
  const key = JSON.stringify(edit)
  if (key === previewed) return
  previewed = key
  asked += 1
  if (edit) send({ type: 'preview', id: asked, edit })
  else show([])
}

// The answer of the host; one to an older request is dropped.
export function answered(message: Changes): void {
  if (message.id === asked) show(message.changes, message.note)
}

// A drop: the marks stay until a state has other bindings (the edit arrived), at most SETTLE_MS. Without this the
// map would show the bindings from before the edit for a moment.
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
