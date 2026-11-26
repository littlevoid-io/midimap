import { expect, test } from 'vitest'
import type { StateStorage } from 'zustand/middleware'
import { createStored, EMPTY, hydrated, keep, KEY } from '../../src/host/store.ts'

function memory(): StateStorage & { items: Map<string, string> } {
  const items = new Map<string, string>()
  return {
    items,
    getItem: (key) => items.get(key) ?? null,
    setItem: (key, value) => void items.set(key, value),
    removeItem: (key) => void items.delete(key),
  }
}

test('a stored message changes the map, the files it names and the fields', () => {
  const store = createStored(memory())
  keep(store, { kind: 'stored', map: 'control\ttarget\n', files: { 'a.map.tsv': 'x', 'a.values.tsv': 'y' } })
  keep(store, { kind: 'stored', files: { 'a.values.tsv': null }, fields: { ...EMPTY.fields, preset: 'a' } })
  expect(store.getState()).toEqual({
    map: 'control\ttarget\n',
    files: { 'a.map.tsv': 'x' },
    fields: { ...EMPTY.fields, preset: 'a' },
  })
})

test('the store persists under its key and is read again by a new store', () => {
  const storage = memory()
  keep(createStored(storage), { kind: 'stored', map: 'kept\n' })
  expect([...storage.items.keys()]).toEqual([KEY])
  expect(createStored(storage).getState().map).toBe('kept\n')
})

test('an app picks the key', () => {
  const storage = memory()
  keep(createStored(storage, 'show'), { kind: 'stored', map: 'kept\n' })
  expect(createStored(storage, 'show').getState().map).toBe('kept\n')
  expect(createStored(storage).getState()).toEqual(EMPTY)
})

test('a store on an asynchronous storage is hydrated once it read it', async () => {
  const items = memory()
  items.setItem(KEY, JSON.stringify({ state: { ...EMPTY, map: 'later\n' }, version: 1 }))
  const slow: StateStorage = { ...items, getItem: async (key) => items.getItem(key) }
  const store = createStored(slow)
  expect(store.getState().map).toBe('')
  await hydrated(store)
  expect(store.getState().map).toBe('later\n')
})
