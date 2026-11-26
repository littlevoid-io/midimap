// The controllers of a lil-gui GUI as params of the mapper. Folders are owners by their titles: the controller of
// `cutoff` in the folder `Filter` of the GUI named `synth` is the target `synth/Filter:cutoff`. Numbers with a range are
// `float` (`int` on a whole step from a whole minimum), booleans `toggle`, options `menu`, functions `pulse`. Numbers
// without a range, colours and strings have no style of the mapper: they are left out.
import {
  BooleanController,
  FunctionController,
  GUI,
  NumberController,
  OptionController,
  type Controller,
} from 'lil-gui'
import type { Param } from '../../host/adapter.ts'

export interface Entry {
  param: Param
  controller: Controller
}

interface Fields {
  _min?: number
  _max?: number
  _step: number
  _values: unknown[]
  _names: unknown[]
}

// The fields lil-gui keeps the range of a number and the items of an option in: private, with setters but no getters
// (`_min`, `_max`, `_step`, `_values`, `_names` of lil-gui 0.21.0, which this was tested against).
export function internals(controller: Controller) {
  const fields = controller as unknown as Fields
  return { low: fields._min, high: fields._max, step: fields._step, values: fields._values, names: fields._names }
}

// The folders from the root down to `gui`, without the root.
export function foldersOf(gui: GUI): GUI[] {
  const folders: GUI[] = []
  for (let folder = gui; folder.parent; folder = folder.parent) folders.unshift(folder)
  return folders
}

export function titleOf(gui: GUI): string {
  return gui.$title.textContent
}

// The controllers of `gui` and its folders, in panel order.
export function controllersOf(gui: GUI): Controller[] {
  return gui.children.flatMap((child) => (child instanceof GUI ? controllersOf(child) : [child]))
}

function styled(controller: Controller): Omit<Param, 'id' | 'label' | 'group'> | null {
  const { low, high, step, names } = internals(controller)
  if (controller instanceof NumberController) {
    if (low === undefined || high === undefined) return null
    return { style: Number.isInteger(step) && Number.isInteger(low) ? 'int' : 'float', low, high }
  }
  if (controller instanceof OptionController) return { style: 'menu', options: names.map(String) }
  if (controller instanceof BooleanController) return { style: 'toggle' }
  return controller instanceof FunctionController ? { style: 'pulse' } : null
}

// The entry of a controller of the folder `owner`; null for one left out.
export function entryOf(controller: Controller, owner: string): Entry | null {
  const style = styled(controller)
  if (!style) return null
  const group = foldersOf(controller.parent).map(titleOf).join('/')
  const label = controller.$name.textContent
  return { param: { ...style, id: `${owner}:${controller.property}`, label, group }, controller }
}

// The value of a controller in the units of its style.
export function numberOf(controller: Controller): number {
  if (controller instanceof OptionController) return internals(controller).values.indexOf(controller.getValue())
  if (controller instanceof FunctionController) return 0
  return Number(controller.getValue())
}

// Sets a controller as a user edit does: a number snaps to its step within its range, as on a slider drag; a function
// is called by a click on its button.
export function write(controller: Controller, value: number): void {
  const { low, high, step, values } = internals(controller)
  if (controller instanceof FunctionController) {
    if (value > 0) controller.$button.click()
  } else if (controller instanceof NumberController) {
    if (low === undefined || high === undefined) throw new Error(`${controller.property} has no range`)
    const snapped = Number((low + Math.round((value - low) / step) * step).toPrecision(15))
    controller.setValue(Math.min(high, Math.max(low, snapped)))
  } else if (controller instanceof OptionController) {
    const index = Math.round(value)
    if (index < 0 || index >= values.length) throw new Error(`${controller.property} has no option ${value}`)
    controller.setValue(values[index])
  } else controller.setValue(value >= 0.5)
}
