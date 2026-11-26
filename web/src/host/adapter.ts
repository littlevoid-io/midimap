// The adapter contract: what a panel library (DialKit, lil-gui, a plain object) gives the mapper. Its params are the
// targets of the map; its active folder is the owner Follow maps, as the operator selected in TouchDesigner.
//
// A target is `<owner>:<name>`: the owner is `<panel>` or `<panel>/<folder>` (folders joined by `/`), the name a key in
// it, without `:`. Groups of the map, Follow and drops of a folder work on owners.

// How a param holds its value (`spec/styles.json`): `float`, `int` over `low`..`high`; `menu` over the indices of
// `options`; `toggle` 0 or 1; `momentary` 1 while held; `pulse` fires on a write above 0 and keeps no value.
export type Style = 'float' | 'int' | 'toggle' | 'momentary' | 'pulse' | 'menu'

// The owner of a target.
export function ownerOfTarget(target: string): string {
  return target.slice(0, target.lastIndexOf(':'))
}

export interface Param {
  id: string
  label: string
  style: Style
  // `float`, `int`: the range; default 0..1.
  low?: number
  high?: number
  // `menu`: the labels of its items.
  options?: string[]
  // The folder the param sits on, as the panel shows it.
  group?: string
}

// A function of the panel (save, next version): a pulse the map binds to buttons only, on the menu of a button on the
// panel, and not mapped by Follow. Its id is a target as a param's; `write(id, 1)` runs it, `read(id)` is 0.
export type Action = Pick<Param, 'id' | 'label' | 'group'>

// What changed on the adapter: `values` of these targets (by its user or its program, also by `write`: the host skips
// what it wrote), its `params` (added, removed, described anew), the `active` owner.
export type Change = { kind: 'values'; targets: string[] } | { kind: 'params' } | { kind: 'active' }

export interface Adapter {
  // The params in panel order.
  params(): Param[]
  // The actions of the panel; `group`: the source the menu lists them under. A `params` change also tells of these.
  actions?(): Action[]
  // The value of a target in the units of its style.
  read(target: string): number
  // Sets a target (a menu index, a toggle 0 or 1; a pulse and an action fire above 0).
  write(target: string, value: number): void
  // Calls `changed` on each change until the returned function is called.
  watch(changed: (change: Change) => void): () => void
  // The owner the user works in (the open or last used folder); null for none.
  active(): string | null
  // Shows the folder of `owner` (opens it and its parents, scrolls to it): the panel opened the params of a binding.
  open?(owner: string): void
}
