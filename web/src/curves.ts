// The mapping curves the tab bar offers, and how it draws and names them.
import curves from '../../spec/curves.json'
import styles from '../../spec/styles.json'
import { EASINGS } from './easing'
import type { ControlState } from './protocol'

export const LINEAR = curves.linear
// The families of the picker: those that rise from 0 to 1 without turning back. Back, Elastic and Bounce leave 0..1
// or bounce, so a value has several positions (`core/values.py`); a map file can still name them.
const FAMILIES = ['Quadratic', 'Cubic', 'Quartic', 'Quintic', 'Sinusoidal', 'Exponential', 'Circular']
const VARIANTS = ['In', 'Out', 'InOut', 'OutIn']
// The curves of the picker, family by family: a grid that flows by column shows the families across and the
// variants down.
export const CHOICES = FAMILIES.flatMap((family) => VARIANTS.map((variant) => `${family}.${variant}`))
export const ROWS = VARIANTS.length
// Light types whose value a curve shapes: the styles a button does not switch (`float`, `int`, `menu`).
const SHAPED = new Set(styles.styles.filter((style) => !(style in styles.switches)))
const BOX = 24
const INSET = 3
const SEGMENTS = 32
// The narrowest cell that shows its curve, px. There a small encoder keeps 45 px of value line beside the curve (22 px)
// and its ring: six characters of the mono value (`Sparse`, `-0.125`). The cut started below it (900 x 480: 86 px).
export const CURVE_CELL = 112

// True when a curve shapes the value of the binding of `control`; an action has no curve. A button writes `min` or
// `max`, or steps a menu or an int (`pressed` of `core/drive.py`): its curve does nothing.
export function shaped(control: ControlState): boolean {
  return Boolean(control.curve) && SHAPED.has(control.type) && control.kind !== 'button'
}

// True when the cell of `control`, `width` px wide, shows its curve (`CellCurve`); else the tab of the control does.
export function curveInCell(control: ControlState, width: number): boolean {
  return shaped(control) && width >= CURVE_CELL
}

// The color of the drawn curve `curve`: accented when it is not linear; `muted` dims a linear one.
export function curveTone(curve: string, muted = false): string {
  if (curve !== LINEAR) return 'text-accent'
  return muted ? 'text-ink-4' : ''
}

// The curve the bindings of `controls` share; null when they differ.
export function common(controls: ControlState[]): string | null {
  const curves = new Set(controls.map((control) => control.curve))
  return curves.size === 1 ? [...curves][0] : null
}

// The name of `curve` for people (`Cubic InOut`); null: the curves differ.
export function curveName(curve: string | null): string {
  if (curve === null) return 'Mixed'
  return curve === LINEAR ? 'Linear' : curve.replace('.', ' ')
}

// `curve` as an SVG path of SEGMENTS lines in a BOX x BOX box, rising from the bottom left to the top right inside
// INSET. A curve that leaves 0..1 is scaled down to fit.
export function curvePath(curve: string): string {
  const ease = EASINGS[curve]
  const values = Array.from({ length: SEGMENTS + 1 }, (_, step) => ease(step / SEGMENTS))
  const low = Math.min(0, ...values)
  const span = Math.max(1, ...values) - low
  const size = BOX - 2 * INSET
  const points = values.map((value, step) => {
    const x = INSET + (step / SEGMENTS) * size
    const y = BOX - INSET - ((value - low) / span) * size
    return `${Number(x.toFixed(2))} ${Number(y.toFixed(2))}`
  })
  return `M${points.join('L')}`
}
