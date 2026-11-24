// TEMPORARY (Q19): the switch between the two curve indicators the owner compares before choosing one. Page-local:
// `?indicator=tab` in the address shows option B (`ControlTab`: a tab of the selected control beside its group tab),
// anything else option A (`CellCurve`: the curve in the cell). Delete this file with the losing option.
import { shaped } from './curves'
import type { ControlState } from './protocol'

export const INDICATOR = new URLSearchParams(location.search).get('indicator') === 'tab' ? 'tab' : 'cell'

// Option A: the cell of `control` shows its curve.
export function indicated(control: ControlState): boolean {
  return INDICATOR === 'cell' && shaped(control)
}
