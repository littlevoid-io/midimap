// @vitest-environment happy-dom
// The adapter of a little-dialkit panel: params, values, changes, folders.
import { DialStore } from 'dialkit/vanilla'
import { expect, test, vi } from 'vitest'
import type { Change } from '../../src/host/adapter.ts'
import { create, type Config } from './scene.ts'

test('the controls are params, folders owners; colours are left out; the controls of the panel itself follow', () => {
  expect(create().adapter.params().slice(0, -6)).toEqual([
    { id: 'scene:radius', label: 'Radius', group: '', style: 'float', low: 0, high: 100 },
    { id: 'scene/glow:samples', label: 'Samples', group: 'Glow', style: 'int', low: 1, high: 64 },
    { id: 'scene/glow:on', label: 'On', group: 'Glow', style: 'toggle' },
    { id: 'scene/glow/shape:mode', label: 'Mode', group: 'Glow/Shape', style: 'menu', options: ['box', 'Gauss'] },
    { id: 'scene:shake', label: 'Shake', group: '', style: 'pulse' },
  ])
})

test('a write sets the value as the panel does: snapped to the step; a curve slider keeps its curve', () => {
  const { adapter, panel } = create()
  adapter.write('scene:radius', 33.3)
  adapter.write('scene/glow:on', 0)
  adapter.write('scene/glow/shape:mode', 1)
  expect(panel.kit.getValues().radius).toEqual({ value: 33.5, curve: 'cubicIn' })
  expect(['scene:radius', 'scene/glow:on', 'scene/glow/shape:mode'].map((id) => adapter.read(id))).toEqual([33.5, 0, 1])
  expect(panel.kit.getValues().glow.shape.mode).toBe('gauss')
})

test('a pulse fires the action of the panel', () => {
  const onAction = vi.fn()
  const { adapter } = create(onAction)
  adapter.write('scene:shake', 1)
  adapter.write('scene:shake', 0)
  expect(onAction.mock.calls).toEqual([['shake']])
})

test('an edit on the panel and new controls are reported', () => {
  const { adapter, panel, config } = create()
  const changes: Change[] = []
  adapter.watch((change) => changes.push(change))
  DialStore.updateValue('scene', 'glow.samples', 20)
  panel.kit.updateConfig({ ...config, extra: [0.5, 0, 1] } as Config)
  expect(changes).toEqual([{ kind: 'values', targets: ['scene/glow:samples'] }, { kind: 'params' }])
  expect(adapter.params().at(-7)?.id).toBe('scene:extra')
})

test('open shows a closed folder and its parents', () => {
  const { adapter } = create()
  const header = document.querySelector<HTMLElement>('[aria-label^="Glow"]') as HTMLElement
  header.click()
  expect(header.closest<HTMLElement>('.dialkit-folder')?.dataset.open).toBe('false')
  adapter.open?.('scene/glow/shape')
  expect(header.closest<HTMLElement>('.dialkit-folder')?.dataset.open).toBe('true')
})
