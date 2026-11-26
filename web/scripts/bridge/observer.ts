// What an input changed, seen from the page, by the kinds of a trace (`spec/observer.py`): device messages, messages to
// every page and to the panel, target values, the store fields, the device status, clock and the ports open, the preset
// files and the map. The state table (`cells`) stays in the worker: the panel sees it in `state`.
import { isDeepStrictEqual } from 'node:util'
import type { Player } from './player.ts'

export type Observed = Record<string, unknown>

// The entries of `current` that differ from `previous`; null for an entry that is gone.
function changed(previous: Observed, current: Observed): Observed {
  const gone = Object.keys(previous).filter((key) => !(key in current))
  const differing = Object.entries(current).filter(([key, value]) => !isDeepStrictEqual(previous[key], value))
  return { ...Object.fromEntries(differing), ...Object.fromEntries(gone.map((key) => [key, null])) }
}

// The cells of a tsv text (`textCells`).
function cells(text: string): string[][] {
  return text
    ? text
        .replace(/\n$/, '')
        .split('\n')
        .map((line) => line.split('\t'))
    : []
}

function filled(value: unknown): boolean {
  return Array.isArray(value) ? value.length > 0 : Object.keys(value as object).length > 0
}

export class Observer {
  private readonly player: Player
  private readonly seen = new Map<string, Observed>()
  private counts = [0, 0, 0]
  private map = ''

  constructor(player: Player) {
    this.player = player
  }

  // What changed since the last call, by kind; kinds without a change are left out. `map`: the whole table.
  observe(): Observed {
    const { xl3, sent, store } = this.player
    const [device, pages, panel] = this.counts
    this.counts = [xl3.sent.length, sent.page.length, sent.panel.length]
    const found: Observed = {
      device: xl3.sent.slice(device),
      pages: sent.page.slice(pages),
      panel: sent.panel.slice(panel),
    }
    for (const [kind, current] of Object.entries(this.state())) {
      found[kind] = changed(this.seen.get(kind) ?? {}, current)
      this.seen.set(kind, current)
    }
    const map = store.getState().map
    found.map = map === this.map ? [] : cells(map)
    this.map = map
    return Object.fromEntries(Object.entries(found).filter(([, value]) => filled(value)))
  }

  private state(): Record<string, Observed> {
    const { adapters, sent, store, clock, xl3 } = this.player
    const values = [...adapters.values()].flatMap((adapter) =>
      adapter.params().map((param) => [param.id, adapter.read(param.id)]),
    )
    const { fields, files } = store.getState()
    return {
      values: Object.fromEntries(values),
      store: { ...fields },
      status: { status: sent.status, time: clock.time, ports: xl3.opened() },
      files,
    }
  }
}
