// The panel's own controls of a little-dialkit panel as params of the mapper, in the folder `<id>/versions` after its
// controls: `version`, the version menu (a menu over the versions, base first); `save`, `duplicate` (save as a new
// version) and `reset` of its action row; `previous` and `next`, the version before or after the selected one,
// wrapping, as the keys `[` and `]` do. All through the public API of little-dialkit (`panel.versions`,
// `panel.actions`). Edits on the selected version, when the mapper leaves it or resets it: `Unsaved`.
import type { Panel, VersionEntry } from '@littlevoid/little-dialkit'
import type { DialConfig } from 'dialkit/vanilla'
import type { Param } from '../../host/adapter.ts'

export const FOLDER = 'versions'
const GROUP = 'Versions'
export const VERSION = 'version'
const PULSES = { save: 'Save', duplicate: 'Duplicate', reset: 'Reset', previous: 'Previous version', next: 'Next version' }
const STEPS: Record<string, number> = { previous: -1, next: 1 }

export type Toolbar = Pick<Panel<DialConfig>, 'versions' | 'actions'>

// What a version switch of the mapper does with edits: `discard` drops them (`versions.discard`, then the switch),
// `save` saves them into the version first (`actions.save`), `confirm` asks as the panel does. A reset is a discard:
// `discard` resets without asking (a page's `actions.onReset` still takes its place), `save` and `confirm` ask.
export type Unsaved = 'discard' | 'confirm' | 'save'

export class Versions {
  readonly owner: string
  private readonly toolbar: Toolbar
  private readonly unsaved: Unsaved

  constructor(panel: string, toolbar: Toolbar, unsaved: Unsaved) {
    this.owner = `${panel}/${FOLDER}`
    this.toolbar = toolbar
    this.unsaved = unsaved
  }

  params(): Param[] {
    const options = this.toolbar.versions.entries.map((entry) => entry.name)
    const menu: Param = { id: this.target(VERSION), label: 'Version', group: GROUP, style: 'menu', options }
    const pulses = Object.entries(PULSES).map(([key, label]) => ({ id: this.target(key), label, group: GROUP }))
    return [menu, ...pulses.map((pulse): Param => ({ ...pulse, style: 'pulse' }))]
  }

  // The target of a key of the folder (`version`, `save`, ...).
  target(key: string): string {
    return `${this.owner}:${key}`
  }

  has(target: string): boolean {
    return target.startsWith(`${this.owner}:`)
  }

  // The index of the selected version; a pulse reads 0.
  read(target: string): number {
    return target === this.target(VERSION) ? this.index() : 0
  }

  write(target: string, value: number): void {
    const key = target.slice(this.owner.length + 1)
    if (key === VERSION) return this.select(Math.round(value))
    if (value <= 0) return
    const step = STEPS[key]
    if (step !== undefined) return this.select(this.index() + step)
    this.act(key)
  }

  private act(key: string): void {
    const { actions } = this.toolbar
    if (key === 'save') actions.save()
    else if (key === 'duplicate') actions.saveAs()
    else if (key === 'reset') this.reset()
    else throw new Error(`${this.owner} has no target ${key}`)
  }

  private index(): number {
    const { entries, active } = this.toolbar.versions
    return entries.findIndex((entry) => entry.id === active.id)
  }

  private reset(): void {
    const { actions, versions } = this.toolbar
    if (this.unsaved !== 'discard' || actions.onReset) return actions.reset()
    versions.discard()
  }

  // Selects the version at `index`, wrapping at the ends; edits on the version left go as `unsaved` says.
  private select(index: number): void {
    const { versions, actions } = this.toolbar
    const count = versions.entries.length
    const entry = versions.entries[((index % count) + count) % count] as VersionEntry
    if (entry.id === versions.active.id) return
    if (versions.edited && this.unsaved === 'save') actions.save()
    if (versions.edited && this.unsaved === 'discard') versions.discard()
    versions.select(entry)
  }
}
