// The hit area of a drive (`components/perform`), an element over the whole cell. In `perform` the whole cell drives;
// in `edit` (an experiment, `drivesInEdit`) only the shape of the control (`shape`, a selector in the cell: the LED of
// a button, the track of a fader, the arc of an encoder) grown by `pad` px. A press the drive takes is marked
// (`preventDefault`): the cell leaves it alone, so it starts no cell drag and changes no selection. Any other press
// goes on to the cell. While the pointer is over the hit area or the drive holds it, the drive is `aimed`: the cell
// shows the value hover (`ControlCell.css`) instead of its own.
import { computed, ref } from 'vue'
import { isNear } from '../../gestures'
import { performing } from '../../state/mode'

export class Area {
  // The pointer is over the hit area, no button held.
  private readonly over = ref(false)
  // The last press was the drive's: its click selects nothing.
  private taken = false
  // The drive holds the pointer of a press it took (the face of the cell does not sink then).
  readonly held = ref(false)
  // The cursor of the drive shows: over the cell in `perform`, over the hit area in `edit`.
  readonly shown = computed(() => performing.value || this.over.value)
  // A press would drive the control, or a drag of the drive goes on.
  readonly aimed = computed(() => this.over.value || this.held.value)

  constructor(
    private readonly shape: string,
    private readonly pad: number,
  ) {}

  // Whether the drive takes the press `event`.
  takes(event: PointerEvent): boolean {
    this.taken = performing.value || this.reaches(event)
    if (this.taken) event.preventDefault()
    return this.taken
  }

  // The drive captured the pointer of the press (`held` true) or let it go.
  hold(held: boolean): void {
    this.held.value = held
  }

  clicked(event: MouseEvent): void {
    if (this.taken) event.preventDefault()
  }

  // Whether `event` is over the hit area: anywhere on the cell in `perform`.
  reaches(event: MouseEvent): boolean {
    if (performing.value) return true
    const shape = (event.currentTarget as HTMLElement).parentElement?.querySelector(this.shape)
    return shape ? isNear(shape.getBoundingClientRect(), { x: event.clientX, y: event.clientY }, this.pad) : false
  }

  // The pointer moved over the cell; a held button keeps the cursor and the hover of its drag.
  hovered(event: PointerEvent): void {
    if (!event.buttons) this.over.value = this.reaches(event)
  }

  left(): void {
    this.over.value = false
  }
}
