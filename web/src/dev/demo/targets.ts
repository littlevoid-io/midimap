// The targets of the demo: a plain-object adapter with three folders, listed with a slider per param: rows of the app
// itself, without a panel library. A row drags its target onto the panel (`host/zone.ts`), a folder title the targets
// of its folder; what a drag would carry is outlined under the cursor and follows it. A click on a folder title makes
// it the active one, which Follow maps.
import { folderTargets } from '../../adapters/rows.ts'
import { ghost, Marks } from '../../adapters/marks.ts'
import { draggedTargets, endDrag, startDrag } from '../../host/drags.ts'
import type { Field } from '../../host/objects.ts'
import { ObjectAdapter } from '../../host/objects.ts'

export const synth = new ObjectAdapter('synth', {
  'osc/pitch': { style: 'float', low: 20, high: 2000, value: 440 },
  'osc/shape': { style: 'menu', options: ['sine', 'square', 'saw'], value: 0 },
  'osc/detune': { style: 'int', low: -12, high: 12, value: 0 },
  'filter/cutoff': { style: 'float', value: 0.5 },
  'filter/resonance': { style: 'float', value: 0.2 },
  'filter/enabled': { style: 'toggle', value: 1 },
  'fx/mix': { style: 'float', value: 0.3 },
  'fx/trigger': { style: 'pulse', value: 0 },
})

const marks = new Marks()

// `handle` drags `targets`; `carried` is outlined while the cursor is on `handle` and in its drag.
function draggable(handle: HTMLElement, carried: HTMLElement, targets: string[]): void {
  handle.draggable = true
  handle.addEventListener('pointerenter', () => marks.set(carried))
  handle.addEventListener('pointerleave', () => {
    if (!draggedTargets()) marks.set(null)
  })
  handle.addEventListener('dragstart', (event) => {
    startDrag(event, targets)
    marks.set(carried)
    ghost(event, carried)
  })
  handle.addEventListener('dragend', () => {
    endDrag()
    marks.set(null)
  })
}

function text(field: Field): string {
  if (field.style === 'menu') return field.options?.[field.value] ?? ''
  return Number.isInteger(field.value) ? String(field.value) : field.value.toFixed(3)
}

function slider(path: string, field: Field): HTMLInputElement {
  const input = document.createElement('input')
  const [low, high] = field.style === 'menu' ? [0, (field.options?.length ?? 1) - 1] : [field.low ?? 0, field.high ?? 1]
  Object.assign(input, { type: 'range', min: String(low), max: String(high), value: String(field.value) })
  input.step = field.style === 'float' ? 'any' : '1'
  input.addEventListener('input', () => synth.set(path, Number(input.value)))
  return input
}

function row(path: string, field: Field): HTMLElement {
  const element = document.createElement('div')
  element.className = 'row'
  element.dataset.path = path
  const label = document.createElement('span')
  label.textContent = path.split('/').pop() ?? path
  const value = document.createElement('span')
  element.append(label, slider(path, field), value)
  draggable(element, element, [synth.target(path)])
  return element
}

// A folder: its title, then its rows.
function folder(name: string): HTMLElement {
  const owner = `synth/${name}`
  const element = document.createElement('div')
  const title = document.createElement('div')
  title.className = 'folder'
  title.dataset.owner = owner
  title.textContent = `${name} (${owner})`
  title.addEventListener('click', () => synth.activate(name))
  draggable(title, element, folderTargets(synth.params(), owner))
  element.append(title)
  return element
}

// Shows the values and the active folder as they are now.
function refresh(list: HTMLElement): void {
  for (const element of list.querySelectorAll<HTMLElement>('.row')) {
    const field = synth.fields[element.dataset.path ?? ''] as Field
    const [, input, value] = element.children as unknown as [HTMLElement, HTMLInputElement, HTMLElement]
    if (document.activeElement !== input) input.value = String(field.value)
    value.textContent = text(field)
  }
  for (const element of list.querySelectorAll<HTMLElement>('.folder'))
    element.classList.toggle('active', element.dataset.owner === synth.active())
}

export function listTargets(list: HTMLElement): void {
  const folders = new Map<string, HTMLElement>()
  for (const [path, field] of Object.entries(synth.fields)) {
    const name = path.split('/')[0] ?? ''
    if (!folders.has(name)) folders.set(name, list.appendChild(folder(name)))
    folders.get(name)?.append(row(path, field))
  }
  synth.watch(() => refresh(list))
  refresh(list)
}
