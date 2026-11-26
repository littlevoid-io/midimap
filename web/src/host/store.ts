// What the page keeps of the host (`Stored`): a Zustand vanilla store with `persist`, under one key of a storage
// (`localStorage` by default). The host in the worker owns the truth while it runs: it reads the store once at start,
// and from then on only its `stored` messages write it (`browser/mirror.py`). The app reads it.
import { createJSONStorage, persist, type StateStorage } from 'zustand/middleware'
import { createStore, type StoreApi } from 'zustand/vanilla'
import type { FromWorker, Stored } from './messages.ts'

// The key in the storage, and the version of what is kept there: another version is not read.
export const KEY = 'midimap'
const VERSION = 1

export const EMPTY: Stored = { map: '', files: {}, fields: { page: 1, layer: 1, preset: '', mode: 'edit' } }

export type StoredStore = ReturnType<typeof createStored>
// The store as the app sees it: read only.
export type StoredView = Pick<StoreApi<Stored>, 'getState' | 'subscribe'>

export function createStored(storage: StateStorage = localStorage, key: string = KEY) {
  return createStore<Stored>()(
    persist(() => EMPTY, { name: key, version: VERSION, storage: createJSONStorage(() => storage) }),
  )
}

// Resolves once the store holds what the storage kept (at once for a synchronous storage).
export function hydrated(store: StoredStore): Promise<void> {
  if (store.persist.hasHydrated()) return Promise.resolve()
  return new Promise((resolve) => {
    const stop = store.persist.onFinishHydration(() => {
      stop()
      resolve()
    })
  })
}

// Applies a `stored` message of the host: the map, the files (null: removed) and the fields it names.
export function keep(store: StoredStore, change: Extract<FromWorker, { kind: 'stored' }>): void {
  store.setState((state) => {
    const files = { ...state.files }
    for (const [name, text] of Object.entries(change.files ?? {})) {
      if (text === null) delete files[name]
      else files[name] = text
    }
    return { map: change.map ?? state.map, files, fields: change.fields ?? state.fields }
  })
}
