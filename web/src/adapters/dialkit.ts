// The adapter over a little-dialkit panel (`adapter.ts` of the host): its controls by the config DialKit's store holds
// (`dialkit/controls.ts`), its values in that store. A write sets the store as the panel does on an edit: the panel
// redraws, the subscribers of the panel are called, its undo records the step and its version shows an edit; the store
// clamps the value and snaps it to the step of its slider. A curve slider writes its value; its curve stays.
import type { Panel } from '@littlevoid/little-dialkit'
import { DialStore, type ControlMeta, type DialConfig, type DialKitController } from 'dialkit/vanilla'
import type { Adapter, Change, Param } from '../host/adapter.ts'
import { entriesOf, isCurve, keyOf, numberOf, targetOf, valueOf, type Entry } from './dialkit/controls.ts'
import { controlsAt, headerAt, openFolders, rootOf } from './dialkit/dom.ts'
import { folderTargets, RowListener, type Row } from './rows.ts'
import { Tracker } from './tracker.ts'

class DialKitAdapter implements Adapter {
  private readonly kit: DialKitController<DialConfig>
  private readonly root: HTMLElement
  private readonly tracker: Tracker

  constructor(kit: DialKitController<DialConfig>, slot: HTMLElement) {
    this.kit = kit
    this.root = rootOf(slot)
    this.tracker = new Tracker(this, () => this.start())
  }

  params(): Param[] {
    return this.entries().map((entry) => entry.param)
  }

  read(target: string): number {
    const { meta } = this.entry(target)
    return numberOf(meta, DialStore.getValue(this.kit.id, meta.path))
  }

  write(target: string, value: number): void {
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
    const rows = { row: (element: Element) => this.row(element), owner: (element: Element) => this.owner(element) }
    const listener = new RowListener(this.root, rows, (owner) => this.tracker.activate(owner))
    return () => {
      stop()
      listener.destroy()
    }
  }

  private row(element: Element): Row | null {
    const header = headerAt(element)
    if (header) return this.folder(header.folder, header.bar)
    const control = this.controlsAt(element)?.at(-1)
    const row = element.closest<HTMLElement>('.little-row')
    if (!control || !row || (control.type === 'folder' && !isCurve(control))) return null
    const target = targetOf(this.kit.id, control.path)
    return this.params().some((param) => param.id === target) ? { element: row, bar: row, targets: [target] } : null
  }

  private folder(element: HTMLElement, bar: HTMLElement): Row | null {
    const owner = this.owner(bar)
    const targets = owner === null ? [] : folderTargets(this.params(), owner)
    return targets.length > 0 ? { element, bar, targets } : null
  }

  // The innermost folder at `element`: a row is in its folder, a folder header in that folder.
  private owner(element: Element): string | null {
    const chain = this.controlsAt(element)
    if (!chain) return null
    const folders = chain.filter((meta) => meta.type === 'folder' && !isCurve(meta))
    return [this.kit.id, ...folders.map(keyOf)].join('/')
  }

  private controlsAt(element: Element): ControlMeta[] | null {
    return controlsAt(this.root, this.controls(), element)
  }
}

// The adapter of a little-dialkit panel; the panel id names its owner (`<id>/<folder>/...`).
export function dialkitAdapter<Config extends DialConfig>(panel: Panel<Config>): Adapter {
  return new DialKitAdapter(panel.kit, panel.slot)
}
