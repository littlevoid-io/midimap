// The adapter over a Tweakpane pane (`adapter.ts` of the host): its bindings, buttons, folders and the pages of its
// tabs (`tweakpane/blades.ts`). A write sets the value of a binding as a user edit does: the pane shows it, the bound
// object gets it and its `change` handlers are called. Tweakpane tells of edits through events, but of no blade added
// or removed: the adapter compares the values and params once per frame while it is watched, as the lil-gui adapter
// does. That also finds values the app sets on its objects.
import type { Pane } from 'tweakpane'
import type { Adapter, Change, Param } from '../host/adapter.ts'
import { folderRow, RowListener, type Row, type Rows } from './rows.ts'
import { Tracker } from './tracker.ts'
import { treeOf, type Container, type Entry, type Tree } from './tweakpane/blades.ts'
import { numberOf, write } from './tweakpane/values.ts'

class TweakpaneAdapter implements Adapter, Rows {
  private readonly pane: Pane
  private readonly name: string
  private readonly tracker: Tracker
  private frame = 0

  constructor(pane: Pane, name: string) {
    this.pane = pane
    this.name = name
    this.tracker = new Tracker(this, () => this.start())
  }

  params(): Param[] {
    return this.tree().entries.map((entry) => entry.param)
  }

  read(target: string): number {
    return this.tracker.held(target) ? 1 : numberOf(this.entry(target))
  }

  write(target: string, value: number): void {
    write(this.entry(target), value)
  }

  watch(changed: (change: Change) => void): () => void {
    return this.tracker.listen(changed)
  }

  active(): string | null {
    return this.tracker.active()
  }

  // Expands the folder and those around it, selects the pages it is on.
  open(owner: string): void {
    const found = this.tree().containers.find((container) => container.owner === owner)
    if (!found) throw new Error(`${this.name} has no folder ${owner}`)
    for (let container: Container | null = found; container; container = container.parent) {
      if ('expanded' in container.api) container.api.expanded = true
      else container.api.selected = true
    }
    found.element.scrollIntoView({ block: 'nearest' })
  }

  private tree(): Tree {
    return treeOf(this.pane, this.name)
  }

  private entry(target: string): Entry {
    const found = this.tree().entries.find((entry) => entry.param.id === target)
    if (!found) throw new Error(`${this.name} has no target ${target}`)
    return found
  }

  private start(): () => void {
    this.tick()
    const listener = new RowListener(this.pane.element, this, this.tracker)
    return () => {
      cancelAnimationFrame(this.frame)
      listener.destroy()
    }
  }

  private tick(): void {
    this.tracker.check()
    this.frame = requestAnimationFrame(() => this.tick())
  }

  // The rows of the pane (`Rows`).
  row(element: Element): Row | null {
    const { containers, entries } = this.tree()
    const folder = containers.find((container) => container.header.contains(element))
    if (folder) return folderRow(this.params(), folder.owner, folder.element, folder.header)
    const found = entries.find((entry) => entry.element.contains(element))
    return found ? { element: found.element, bar: found.element, targets: [found.param.id], owners: [] } : null
  }

  // The innermost folder or page at `element`: a row is in its folder, a header in its own.
  owner(element: Element): string | null {
    const around = this.tree().containers.filter((container) =>
      [container.api.element, container.header].some((part) => part.contains(element)),
    )
    return around.at(-1)?.owner ?? null
  }
}

// The adapter of a Tweakpane pane; `name` names its owner (`<name>/<folder title>/...`), by default the title of the
// pane.
export function tweakpaneAdapter(pane: Pane, name: string | undefined = pane.title): Adapter {
  if (!name) throw new Error('A pane without a title needs a name')
  return new TweakpaneAdapter(pane, name)
}
