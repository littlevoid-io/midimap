// The panel's own controls of a little-dialkit panel for the mapper, on its root owner `<id>`: the param
// `version.active`, the version menu (a menu over the versions, base first), and the actions (`Adapter.actions`, source
// `Versions`) `version.save`, `version.saveAs` and `version.reset` of its action row, `version.previous` and
// `version.next`, the version before or after the selected one, wrapping, as the keys `[` and `]` do. All through the
// public API of little-dialkit (`panel.versions`, `panel.actions`). Edits on the selected version, when the mapper
// leaves it or resets it: `Unsaved`.
import type { Panel, VersionEntry } from '@littlevoid/little-dialkit'
import type { DialConfig } from 'dialkit/vanilla'
import type { Action, Param } from '../../host/adapter.ts'

const PREFIX = 'version.'
const GROUP = 'Versions'
const ACTIVE = 'active'
const ACTIONS = {
  save: 'Save',
  saveAs: 'Save as new version',
  reset: 'Reset',
  previous: 'Previous version',
  next: 'Next version',
}
const STEPS: Record<string, number> = { previous: -1, next: 1 }

export type Toolbar = Pick<Panel<DialConfig>, 'versions' | 'actions'>

// What a version switch of the mapper does with edits: `discard` drops them (`versions.discard`, then the switch),
// `save` saves them into the version first (`actions.save`), `confirm` asks as the panel does. A reset is a discard:
// `discard` resets without asking (a page's `actions.onReset` still takes its place), `save` and `confirm` ask.
export type Unsaved = 'discard' | 'confirm' | 'save'

export class Versions {
  private readonly panel: string
  private readonly toolbar: Toolbar
  private readonly unsaved: Unsaved

  constructor(panel: string, toolbar: Toolbar, unsaved: Unsaved) {
    this.panel = panel
    this.toolbar = toolbar
    this.unsaved = unsaved
  }

  // The version menu.
  param(): Param {
    const options = this.toolbar.versions.entries.map((entry) => entry.name)
    return { id: this.target(ACTIVE), label: 'Version', group: GROUP, style: 'menu', options }
  }

  actions(): Action[] {
    return Object.entries(ACTIONS).map(([key, label]) => ({ id: this.target(key), label, group: GROUP }))
  }

  // The target of a key (`active`, `save`, ...).
  target(key: string): string {
    return `${this.panel}:${PREFIX}${key}`
  }

  has(target: string): boolean {
    return target.startsWith(this.target(''))
  }

  // The index of the selected version; an action reads 0.
  read(target: string): number {
    return target === this.target(ACTIVE) ? this.index() : 0
  }

  write(target: string, value: number): void {
    const key = target.slice(this.target('').length)
    if (key === ACTIVE) return this.select(Math.round(value))
    if (value <= 0) return
    const step = STEPS[key]
    if (step !== undefined) return this.select(this.index() + step)
    this.act(key)
  }

  private act(key: string): void {
    const { actions } = this.toolbar
    if (key === 'save') actions.save()
    else if (key === 'saveAs') actions.saveAs()
    else if (key === 'reset') this.reset()
    else throw new Error(`${this.panel} has no target ${PREFIX}${key}`)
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
