// The adapter over a little-dialkit panel (`adapter.ts` of the host): its controls by the config DialKit's store holds
// (`dialkit/controls.ts`), its values in that store. A write sets the store as the panel does on an edit: the panel
// redraws, the subscribers of the panel are called, its undo records the step and its version shows an edit; the store
// clamps the value and snaps it to the step of its slider. A curve slider writes its value; its curve stays. The
// panel's own controls follow them: the version menu, and the actions save, save as, reset, previous and next version
// (`versions.ts`).
import type { Panel } from '@littlevoid/little-dialkit'
import { DialStore, type ControlMeta, type DialConfig, type DialKitController } from 'dialkit/vanilla'
import type { Action, Adapter, Change, Param } from '../host/adapter.ts'
import { entriesOf, isCurve, keyOf, numberOf, targetOf, valueOf, type Entry } from './dialkit/controls.ts'
import { controlsAt, headerAt, openFolders, rootOf, toolAt } from './dialkit/dom.ts'
import { Versions, type Toolbar, type Unsaved } from './dialkit/versions.ts'
import { folderRow, RowListener, type Row, type Rows } from './rows.ts'
import { Tracker } from './tracker.ts'

class DialKitAdapter implements Adapter, Rows {
  private readonly kit: DialKitController<DialConfig>
  private readonly root: HTMLElement
  private readonly tracker: Tracker
  private readonly versions: Versions

  constructor(kit: DialKitController<DialConfig>, slot: HTMLElement, toolbar: Toolbar, unsaved: Unsaved) {
    this.kit = kit
    this.root = rootOf(slot)
    this.tracker = new Tracker(this, () => this.start())
    this.versions = new Versions(kit.id, toolbar, unsaved)
  }

  params(): Param[] {
    return [...this.entries().map((entry) => entry.param), this.versions.param()]
  }

  actions(): Action[] {
    return this.versions.actions()
  }

  read(target: string): number {
    if (this.tracker.held(target)) return 1
    if (this.versions.has(target)) return this.versions.read(target)
    const { meta } = this.entry(target)
    return numberOf(meta, DialStore.getValue(this.kit.id, meta.path))
  }

  write(target: string, value: number): void {
    if (this.versions.has(target)) return this.versions.write(target, value)
    const { meta } = this.entry(target)
    if (meta.type === 'action') {
      if (value > 0) DialStore.triggerAction(this.kit.id, meta.path)
    } else this.kit.setValue(meta.path, valueOf(meta, value))
  }

  watch(changed: (change: Change) => void): () => void {
    return this.tracker.listen(changed)
  }

  active(): string | null {
    return this.tracker.active()
  }

  open(owner: string): void {
    const keys = owner === this.kit.id ? [] : owner.slice(this.kit.id.length + 1).split('/')
    openFolders(this.root, this.controls(), keys).scrollIntoView({ block: 'nearest' })
  }

  private controls(): ControlMeta[] {
    const config = DialStore.getPanel(this.kit.id)
    if (!config) throw new Error(`The panel ${this.kit.id} is gone`)
    return config.controls
  }

  private entries(): Entry[] {
    return entriesOf(this.kit.id, this.controls())
  }

  private entry(target: string): Entry {
    const found = this.entries().find((entry) => entry.param.id === target)
    if (!found) throw new Error(`${this.kit.id} has no target ${target}`)
    return found
  }

  private start(): () => void {
    const stop = this.kit.subscribe(() => this.tracker.check(), false)
    const listener = new RowListener(this.root, this, this.tracker)
    return () => {
      stop()
      listener.destroy()
    }
  }

  // The rows of the panel (`Rows`): a control of the toolbar or the action row is one; the toolbar and the action row
  // around them are the actions.
  row(element: Element): Row | null {
    const tool = toolAt(element)
    const actions = this.versions.actions().map((action) => action.id)
    if (tool?.key) return { element: tool.element, bar: tool.element, targets: [this.versions.target(tool.key)], owners: [] }
    if (tool) return { element: tool.element, bar: tool.element, targets: actions, owners: [] }
    const header = headerAt(element)
    if (header) return this.folder(header.folder, header.bar)
    const control = this.controlsAt(element)?.at(-1)
    const row = element.closest<HTMLElement>('.little-row')
    if (!control || !row || (control.type === 'folder' && !isCurve(control))) return null
    const target = targetOf(this.kit.id, control.path)
    const known = this.params().some((param) => param.id === target)
    return known ? { element: row, bar: row, targets: [target], owners: [] } : null
  }

  private folder(element: HTMLElement, bar: HTMLElement): Row | null {
    const owner = this.owner(bar)
    return owner === null ? null : folderRow(this.params(), owner, element, bar)
  }

  // The innermost folder at `element`: a row is in its folder, a folder header in that folder; the toolbar is on the
  // root.
  owner(element: Element): string | null {
    if (toolAt(element)) return this.kit.id
    const chain = this.controlsAt(element)
    if (!chain) return null
    const folders = chain.filter((meta) => meta.type === 'folder' && !isCurve(meta))
    return [this.kit.id, ...folders.map(keyOf)].join('/')
  }

  private controlsAt(element: Element): ControlMeta[] | null {
    return controlsAt(this.root, this.controls(), element)
  }
}

export type { Unsaved }

// Options of `dialkitAdapter`. `unsaved`: what a version switch or reset of the mapper does with edits (`Unsaved`).
export interface DialKitOptions {
  unsaved?: Unsaved
}

// The adapter of a little-dialkit panel; the panel id names its owner (`<id>/<folder>/...`); its own controls are
// `<id>:version.<key>`.
export function dialkitAdapter<Config extends DialConfig>(
  panel: Panel<Config>,
  { unsaved = 'discard' }: DialKitOptions = {},
): Adapter {
  return new DialKitAdapter(panel.kit, panel.slot, panel, unsaved)
}
