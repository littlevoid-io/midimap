// The blades of a Tweakpane pane as params of the mapper. Folders and the pages of tabs are owners by their titles:
// the binding of `cutoff` in the folder `Filter` of the pane named `synth` is the target `synth/Filter:cutoff`. Sliders
// (numbers with a range) are `float` (`int` on a whole step from a whole minimum and origin), lists `menu`, booleans
// `toggle`, buttons `pulse`. Numbers without a range, strings, colours, points, monitors and blades that are no
// bindings (`addBlade`) have no style of the mapper: they are left out.
//
// Public API of Tweakpane 4: `children`, `pages`, `title`, `key`, `label`, `min`, `max`, `options`, `exportState`.
// Not in it, so through the controllers that `@tweakpane/core` types (documented `@hidden`, the layer its plugins build
// on): the bound value (`controller.value`), the header of a folder or a page, the button of a button blade. Private:
// the step of a slider (`stepOf`).
import type { CompositeConstraint, InputBindingValue, ListItem, StepConstraint } from '@tweakpane/core'
import {
  ButtonApi,
  FolderApi,
  ListInputBindingApi,
  SliderInputBindingApi,
  TabApi,
  type BladeApi,
  type InputBindingApi,
  type TabPageApi,
} from 'tweakpane'
import type { Param } from '../../host/adapter.ts'

// A folder (the pane itself too) or the page of a tab: an owner.
export interface Container {
  api: FolderApi | TabPageApi
  owner: string
  // The titles from the pane down to it, joined by `/`: the group of its params.
  group: string
  // Outlined and shown in a drag: the folder, the whole tab of a page (`api.element` is the page's body only).
  element: HTMLElement
  // The header: the title button of a folder, the tab button of a page.
  header: HTMLElement
  parent: Container | null
}

interface Pressed {
  param: Param
  element: HTMLElement
  button: HTMLButtonElement
}

interface Bound {
  param: Param
  element: HTMLElement
  value: InputBindingValue<unknown>
  // The values of the options of a list, in order; empty for others.
  items: unknown[]
}

// A param and its row; read and written by `values.ts`.
export type Entry = Pressed | Bound

export interface Tree {
  containers: Container[]
  entries: Entry[]
}

// The step of a slider, kept by its value in a private field (`value_.constraint` of Tweakpane 4.0.5, which this was
// tested against): the number input composes a step, a range and a list constraint.
export function stepOf(binding: SliderInputBindingApi): StepConstraint | undefined {
  const value = binding.controller.value as unknown as { value_: { constraint?: CompositeConstraint<number> } }
  const constraints = value.value_.constraint?.constraints ?? []
  return constraints.find((constraint): constraint is StepConstraint => 'step' in constraint)
}

function child(api: FolderApi | TabPageApi, title: string, parent: Container, element: HTMLElement): Container {
  const header =
    api instanceof FolderApi ? api.controller.view.buttonElement : api.controller.itemController.view.element
  const group = parent.group ? `${parent.group}/${title}` : title
  return { api, owner: `${parent.owner}/${title}`, group, element, header, parent }
}

// The pane named `name` with its folders and pages, and their params, in panel order.
export function treeOf(pane: FolderApi, name: string): Tree {
  const root = { api: pane, owner: name, group: '', element: pane.element, header: pane.controller.view.buttonElement }
  const tree: Tree = { containers: [], entries: [] }
  visit({ ...root, parent: null }, tree)
  return tree
}

function visit(container: Container, tree: Tree): void {
  tree.containers.push(container)
  for (const blade of container.api.children) {
    if (blade instanceof FolderApi) visit(child(blade, blade.title ?? '', container, blade.element), tree)
    else if (blade instanceof TabApi)
      for (const page of blade.pages) visit(child(page, page.title, container, blade.element), tree)
    else {
      const entry = entryOf(blade, container)
      if (entry) tree.entries.push(entry)
    }
  }
}

// A boolean input; a monitor's state is `readonly`.
function isToggle(blade: BladeApi): boolean {
  const binding = blade.exportState().binding as { value?: unknown; readonly?: boolean } | undefined
  return typeof binding?.value === 'boolean' && !binding.readonly
}

type Styled = Omit<Param, 'id' | 'label' | 'group'>

function sliderOf(binding: SliderInputBindingApi): Styled {
  const { min: low, max: high } = binding
  const step = stepOf(binding)
  const whole = step && [step.step, step.origin, low].every(Number.isInteger)
  return { style: whole ? 'int' : 'float', low, high }
}

// The style of a binding and the values of its options; null for one left out.
function styleOf(blade: BladeApi): { style: Styled; items: unknown[] } | null {
  if (blade instanceof SliderInputBindingApi) return { style: sliderOf(blade), items: [] }
  if (blade instanceof ListInputBindingApi) {
    const options: ListItem<unknown>[] = blade.options
    const items = options.map((option) => option.value)
    return { style: { style: 'menu', options: options.map((option) => option.text) }, items }
  }
  return isToggle(blade) ? { style: { style: 'toggle' }, items: [] } : null
}

function entryOf(blade: BladeApi, { owner, group }: Container): Entry | null {
  if (blade instanceof ButtonApi) {
    const param: Param = { id: `${owner}:${blade.title}`, label: blade.label || blade.title, group, style: 'pulse' }
    return { param, element: blade.element, button: blade.controller.buttonController.view.buttonElement }
  }
  const styled = styleOf(blade)
  if (!styled) return null
  // Every blade with a style is an input binding.
  const binding = blade as InputBindingApi
  const param: Param = { ...styled.style, id: `${owner}:${binding.key}`, label: binding.label || binding.key, group }
  return { param, element: blade.element, value: binding.controller.value, items: styled.items }
}
