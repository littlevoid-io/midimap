// A control state for the tests: unbound, one cell, with `fields` over it.
import type { ControlState } from '../src/protocol'

export function control(name: string, fields: Partial<ControlState> = {}): ControlState {
  const layout = { kind: 'encoder', row: 1, column: 1, width: 1, height: 1, join: '', legend: '', icon: '', size: 0 }
  const binding = {
    target: '',
    label: '',
    text: '',
    position: null,
    color: null,
    group: '',
    auto: false,
    pinned: false,
    curve: '',
    layer: '',
  }
  const light = { type: '', steps: 0, index: null, origin: null }
  const preset = { changed: false, warning: '' }
  return { control: name, ...layout, ...binding, ...light, physical: null, pickup: false, ...preset, ...fields }
}
