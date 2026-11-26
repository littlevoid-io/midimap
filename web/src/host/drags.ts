// Targets dragged from the rows of a panel library (`../adapters/rows.ts`) or of the app onto the panel of the mapper,
// in an HTML drag. A drop zone reads them here while the drag is over it: the data of a drag is readable on drop only.
let dragged: string[] | null = null

// The drag of `event` carries `targets`, also as text for other drop zones.
export function startDrag(event: DragEvent, targets: string[]): void {
  dragged = targets
  event.dataTransfer?.setData('text/plain', targets.join('\n'))
}

export function endDrag(): void {
  dragged = null
}

// The targets of the current drag; null while none is dragged.
export function draggedTargets(): string[] | null {
  return dragged
}
