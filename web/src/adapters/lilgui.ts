// The adapter over a lil-gui GUI (`adapter.ts` of the host): its controllers and folders (`lilgui/controllers.ts`). A
// write calls `setValue` as a user edit does: the GUI shows it and `onChange` handlers are called; `onFinishChange`
// is not, as during a drag (a mapped control has no end of an edit). lil-gui reports changes through one handler per
// GUI and controller, which belong to the app: the adapter compares the values and params once per frame while it is
// watched, as `listen()` of lil-gui does. That also finds values the app sets on its objects.
import { GUI } from 'lil-gui'
import type { Adapter, Change, Param } from '../host/adapter.ts'
import { controllersOf, entryOf, foldersOf, numberOf, titleOf, write, type Entry } from './lilgui/controllers.ts'
import { folderTargets, RowListener, type Row } from './rows.ts'
import { Tracker } from './tracker.ts'

class LilGuiAdapter implements Adapter {
  private readonly gui: GUI
  private readonly name: string
  private readonly tracker: Tracker
  private frame = 0

  constructor(gui: GUI, name: string) {
    this.gui = gui
    this.name = name
    this.tracker = new Tracker(this, () => this.start())
  }

  params(): Param[] {
    return this.entries().map((entry) => entry.param)
  }

  read(target: string): number {
    return numberOf(this.entry(target).controller)
  }

  write(target: string, value: number): void {
    write(this.entry(target).controller, value)
  }

  watch(changed: (change: Change) => void): () => void {
    return this.tracker.listen(changed)
  }

  active(): string | null {
    return this.tracker.active()
  }

  open(owner: string): void {
    const folder = this.guis().find((gui) => this.ownerOf(gui) === owner)
    if (!folder) throw new Error(`${this.name} has no folder ${owner}`)
    for (const gui of [this.gui, ...foldersOf(folder)]) gui.open()
    folder.domElement.scrollIntoView({ block: 'nearest' })
  }

  // The GUI and its folders.
  private guis(): GUI[] {
    return [this.gui, ...this.gui.foldersRecursive()]
  }

  private ownerOf(gui: GUI): string {
    return [this.name, ...foldersOf(gui).map(titleOf)].join('/')
  }

  private entries(): Entry[] {
    return controllersOf(this.gui).flatMap((controller) => entryOf(controller, this.ownerOf(controller.parent)) ?? [])
  }

  private entry(target: string): Entry {
    const found = this.entries().find((entry) => entry.param.id === target)
    if (!found) throw new Error(`${this.name} has no target ${target}`)
    return found
  }

  private start(): () => void {
    this.tick()
    const rows = { row: (element: Element) => this.row(element), owner: (element: Element) => this.owner(element) }
    const listener = new RowListener(this.gui.domElement, rows, (owner) => this.tracker.activate(owner))
    return () => {
      cancelAnimationFrame(this.frame)
      listener.destroy()
    }
  }

  private tick(): void {
    this.tracker.check()
    this.frame = requestAnimationFrame(() => this.tick())
  }

  private row(element: Element): Row | null {
    const title = element.closest<HTMLElement>('.lil-title')
    if (title) return this.folder(title)
    const row = element.closest<HTMLElement>('.lil-controller')
    const found = this.entries().find((entry) => entry.controller.domElement === row)
    return row && found ? { element: row, bar: row, targets: [found.param.id] } : null
  }

  private folder(title: HTMLElement): Row | null {
    const gui = this.guis().find((candidate) => candidate.$title === title)
    const targets = gui ? folderTargets(this.params(), this.ownerOf(gui)) : []
    return gui && targets.length > 0 ? { element: gui.domElement, bar: title, targets } : null
  }

  // The innermost folder at `element`: a controller is in its folder, a title in its own.
  private owner(element: Element): string | null {
    const folder = element.closest('.lil-gui')
    const gui = this.guis().find((candidate) => candidate.domElement === folder)
    return gui ? this.ownerOf(gui) : null
  }
}

// The adapter of a lil-gui GUI; `name` names its owner (`<name>/<folder title>/...`), by default the title of the GUI.
export function lilGuiAdapter(gui: GUI, name: string = titleOf(gui)): Adapter {
  return new LilGuiAdapter(gui, name)
}
