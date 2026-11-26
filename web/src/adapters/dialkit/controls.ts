// The controls of a DialKit panel (its config as DialKit's store compiles it) as params of the mapper. Folders are
// owners: the control `blur.radius` of the panel `scene` is the target `scene/blur:radius`. Sliders and little-dialkit
// curve sliders are `float` (`int` on a whole step from a whole minimum), toggles `toggle`, selects `menu`, actions
// `pulse`. Colours, text, images, transitions and pads have no style of the mapper: they are left out.
import type { ControlMeta, DialValue } from 'dialkit/vanilla'
import type { Param } from '../../host/adapter.ts'

// A control the mapper drives: its param, and the control that holds its value (of a curve slider: its `value`).
export interface Entry {
  param: Param
  meta: ControlMeta
}

type Option = NonNullable<ControlMeta['options']>[number]

const STYLES = { toggle: 'toggle', select: 'menu', action: 'pulse' } as const

// The key of a control in its folder.
export function keyOf(meta: ControlMeta): string {
  return meta.path.slice(meta.path.lastIndexOf('.') + 1)
}

// The target of a control path.
export function targetOf(panel: string, path: string): string {
  const keys = path.split('.')
  return `${[panel, ...keys.slice(0, -1)].join('/')}:${keys.at(-1)}`
}

// A folder written by little-dialkit's `curve()`: a slider `value` and a select `curve` (as its own `isCurve`, which
// it does not export).
export function isCurve(meta: ControlMeta): boolean {
  const [value, curve] = meta.children ?? []
  if (meta.type !== 'folder' || meta.children?.length !== 2) return false
  return value?.type === 'slider' && value.path === `${meta.path}.value` && curve?.path === `${meta.path}.curve`
}

function optionValue(option: Option): string {
  return typeof option === 'string' ? option : option.value
}

function slider(meta: ControlMeta, param: Omit<Param, 'style'>): Param {
  const { min, max, step } = meta
  if (min === undefined || max === undefined || step === undefined) throw new Error(`${meta.path} has no range`)
  return { ...param, style: Number.isInteger(step) && Number.isInteger(min) ? 'int' : 'float', low: min, high: max }
}

function entryOf(panel: string, meta: ControlMeta, group: string): Entry | null {
  const param = { id: targetOf(panel, meta.path), label: meta.label, group }
  const held = isCurve(meta) ? (meta.children?.[0] as ControlMeta) : meta
  if (held.type === 'slider') return { param: slider(held, param), meta: held }
  if (held.type === 'select') {
    const options = (held.options ?? []).map((option) => (typeof option === 'string' ? option : option.label))
    return { param: { ...param, style: 'menu', options }, meta: held }
  }
  const style = STYLES[held.type as keyof typeof STYLES]
  return style ? { param: { ...param, style }, meta: held } : null
}

// The entries of `controls` in panel order; `group`: the labels of the folders they sit in.
export function entriesOf(panel: string, controls: ControlMeta[], group = ''): Entry[] {
  return controls.flatMap((meta) => {
    if (meta.type !== 'folder' || isCurve(meta)) return entryOf(panel, meta, group) ?? []
    return entriesOf(panel, meta.children ?? [], group ? `${group}/${meta.label}` : meta.label)
  })
}

// The value of a control in the units of its style.
export function numberOf(meta: ControlMeta, value: DialValue | undefined): number {
  if (meta.type === 'toggle') return value ? 1 : 0
  if (meta.type === 'select') return (meta.options ?? []).findIndex((option) => optionValue(option) === value)
  if (meta.type === 'action') return 0
  return value as number
}

// The value a control takes for a value in the units of its style.
export function valueOf(meta: ControlMeta, value: number): DialValue {
  if (meta.type === 'toggle') return value >= 0.5
  if (meta.type !== 'select') return value
  const option = meta.options?.[Math.round(value)]
  if (option === undefined) throw new Error(`${meta.path} has no option ${value}`)
  return optionValue(option)
}
