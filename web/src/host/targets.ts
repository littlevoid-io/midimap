// The adapters of the page as one set of targets for the host, which mirrors them (`browser/targets.py`): their params
// with values, their value changes and the active owner go to the worker; the writes of the host go to the adapter of
// each target. A value the host has, also one it wrote, is not sent back to it: after a write the host has what the
// adapter holds (a library may round it to its step).
import { ownerOfTarget, type Adapter, type Change, type Param } from './adapter.ts'
import type { Described, ToWorker } from './messages.ts'

export class Targets {
  private readonly post: (message: ToWorker) => void
  // Each adapter with the function that ends its watch.
  private readonly adapters = new Map<Adapter, () => void>()
  // The adapter of each target, and the value the host has of it.
  private readonly owners = new Map<string, Adapter>()
  private readonly known = new Map<string, number>()
  private owner: string | null = null
  // The target the host writes now: the adapter may report it while it is written.
  private writing: string | null = null

  constructor(post: (message: ToWorker) => void) {
    this.post = post
  }

  // Adds an adapter; the returned function removes it.
  add(adapter: Adapter): () => void {
    if (this.adapters.has(adapter)) throw new Error('This adapter is added already')
    this.adapters.set(
      adapter,
      adapter.watch((change) => this.changed(adapter, change)),
    )
    this.owner = adapter.active() ?? this.owner
    this.post({ kind: 'params', params: this.params() })
    this.post({ kind: 'active', owner: this.owner })
    return () => this.remove(adapter)
  }

  // Every param with its value, then the actions of its adapter as pulses, in the order the adapters were added.
  params(): Described[] {
    this.owners.clear()
    this.known.clear()
    return [...this.adapters.keys()].flatMap((adapter) => [
      ...adapter.params().map((param) => this.read(adapter, param)),
      ...(adapter.actions?.() ?? []).map((action) => this.read(adapter, { ...action, style: 'pulse', action: true })),
    ])
  }

  // The owner Follow maps: of the adapter whose active owner changed last.
  active(): string | null {
    return this.owner
  }

  // Values the host wrote, by target.
  write(values: Record<string, number>): void {
    for (const [target, value] of Object.entries(values)) {
      const adapter = this.owners.get(target)
      if (!adapter) continue
      this.writing = target
      adapter.write(target, value)
      this.writing = null
      this.known.set(target, adapter.read(target))
    }
  }

  // Shows the folders of `owners` in the adapters that have them (`Owners.open` of the host).
  reveal(owners: string[]): void {
    for (const owner of owners) {
      const target = [...this.owners.keys()].find((key) => ownerOfTarget(key) === owner)
      if (target !== undefined) this.owners.get(target)?.open?.(owner)
    }
  }

  private remove(adapter: Adapter): void {
    this.adapters.get(adapter)?.()
    this.adapters.delete(adapter)
    this.post({ kind: 'params', params: this.params() })
  }

  private read(adapter: Adapter, param: Param & Pick<Described, 'action'>): Described {
    if (this.owners.has(param.id)) throw new Error(`Two params are named ${param.id}`)
    const value = adapter.read(param.id)
    this.owners.set(param.id, adapter)
    this.known.set(param.id, value)
    return { ...param, value }
  }

  private changed(adapter: Adapter, change: Change): void {
    if (change.kind === 'params') this.post({ kind: 'params', params: this.params() })
    else if (change.kind === 'active') {
      this.owner = adapter.active()
      this.post({ kind: 'active', owner: this.owner })
    } else this.values(adapter, change.targets)
  }

  private values(adapter: Adapter, targets: string[]): void {
    const values: Record<string, number> = {}
    for (const target of targets) {
      const value = adapter.read(target)
      if (target === this.writing || this.known.get(target) === value) continue
      this.known.set(target, value)
      values[target] = value
    }
    if (Object.keys(values).length > 0) this.post({ kind: 'values', values })
  }
}
