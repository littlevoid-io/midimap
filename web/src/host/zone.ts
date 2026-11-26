// The element of a mounted panel as a drop zone for targets dragged from the rows of the page (HTML drag and drop,
// `drags.ts`): the host marks where a drop would bind and binds it to the control the panel finds there. Points are
// (u, v) of the element, from its bottom left. `WorkerTransport.mount` sets it up: an app needs no code for it.
import type { Mapper } from './mapper.ts'
import { draggedTargets } from './drags.ts'

// What a drop zone tells the host.
export type Drops = Pick<Mapper, 'drag' | 'point' | 'drop'>

export class DropZone {
  private readonly element: HTMLElement
  private readonly drops: Drops
  private readonly controller = new AbortController()
  // Enters and leaves of the elements inside: the drag is over the panel while more entered than left.
  private depth = 0
  private last = ''

  constructor(element: HTMLElement, drops: Drops) {
    this.element = element
    this.drops = drops
    const signal = { signal: this.controller.signal }
    element.addEventListener('dragenter', (event) => this.enter(event), signal)
    element.addEventListener('dragover', (event) => this.over(event), signal)
    element.addEventListener('dragleave', () => this.leave(), signal)
    element.addEventListener('drop', (event) => this.drop(event), signal)
  }

  destroy(): void {
    this.controller.abort()
  }

  private point(event: DragEvent): [number, number] {
    const box = this.element.getBoundingClientRect()
    return [(event.clientX - box.left) / box.width, 1 - (event.clientY - box.top) / box.height]
  }

  private enter(event: DragEvent): void {
    const targets = draggedTargets()
    if (!targets) return
    event.preventDefault()
    if (this.depth++ === 0) this.drops.drag(targets)
  }

  private over(event: DragEvent): void {
    if (!draggedTargets()) return
    event.preventDefault()
    const [u, v] = this.point(event)
    if (`${u},${v}` !== this.last) this.drops.point(u, v)
    this.last = `${u},${v}`
  }

  private leave(): void {
    if (draggedTargets() && --this.depth === 0) this.drops.drag(null)
  }

  private drop(event: DragEvent): void {
    const targets = draggedTargets()
    if (!targets) return
    event.preventDefault()
    this.depth = 0
    this.drops.drop(targets, ...this.point(event))
  }
}
