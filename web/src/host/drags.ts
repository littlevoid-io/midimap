// What is dragged from the rows of a panel library (`../adapters/rows.ts`) or of the app onto the panel of the mapper,
// in an HTML drag. A drop zone reads it here while the drag is over it: the data of a drag is readable on drop only.

// Targets (`<owner>:<name>`) bind from the control hit on; owners (folders) are mapped there as one group each, in
// their order, as operators dropped in TouchDesigner.
export interface Dragged {
  targets: string[]
  owners: string[]
}

let current: Dragged | null = null

// The drag of `event` carries `targets` and `owners`, also as text (one per line) for other drop zones.
export function startDrag(event: DragEvent, targets: string[], owners: string[] = []): void {
  current = { targets, owners }
  event.dataTransfer?.setData('text/plain', [...owners, ...targets].join('\n'))
}

export function endDrag(): void {
  current = null
}

// What the current drag carries; null while none is dragged.
export function dragged(): Dragged | null {
  return current
}
