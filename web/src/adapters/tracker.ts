// What the adapters of panel libraries share: their listeners, the active owner, the pulse held, and the params and
// values last reported, to find what changed where a library tells only that something did (DialKit) or nothing
// (lil-gui: polled).
import type { Action, Adapter, Change, Param } from '../host/adapter.ts'

export type Source = Pick<Adapter, 'params' | 'actions' | 'read'>

export class Tracker {
  private readonly source: Source
  // Called when the first listener comes; returns what ends it, called when the last one leaves.
  private readonly start: () => () => void
  private readonly listeners = new Set<(change: Change) => void>()
  private stop: (() => void) | null = null
  // The params last reported, as text, and the values of their targets.
  private shape = ''
  private readonly values = new Map<string, number>()
  private owner: string | null = null
  // The pulse pressed in the panel of the library (`presses.ts`).
  private pressed: string | null = null

  constructor(source: Source, start: () => () => void) {
    this.source = source
    this.start = start
  }

  // Adds a listener; the returned function removes it.
  listen(changed: (change: Change) => void): () => void {
    if (this.listeners.size === 0) {
      this.seen(this.described())
      this.stop = this.start()
    }
    this.listeners.add(changed)
    return () => this.leave(changed)
  }

  // Reports the params when they changed, else the values that changed since last seen.
  check(): void {
    const params = this.described()
    if (JSON.stringify(params) !== this.shape) {
      this.seen(params)
      return this.emit({ kind: 'params' })
    }
    const targets = params.map((param) => param.id).filter((id) => this.values.get(id) !== this.source.read(id))
    for (const target of targets) this.values.set(target, this.source.read(target))
    if (targets.length > 0) this.emit({ kind: 'values', targets })
  }

  active(): string | null {
    return this.owner
  }

  activate(owner: string): void {
    if (owner === this.owner) return
    this.owner = owner
    this.emit({ kind: 'active' })
  }

  // `target` is held (a pulse pressed in the panel) until the next hold; null: none.
  hold(target: string | null): void {
    if (target === this.pressed) return
    this.pressed = target
    this.check()
  }

  // True while `target` is held: the adapter reads it as 1.
  held(target: string): boolean {
    return target === this.pressed
  }

  // The params and the actions of the source (a held action reads 1).
  private described(): (Param | Action)[] {
    return [...this.source.params(), ...(this.source.actions?.() ?? [])]
  }

  private seen(params: (Param | Action)[]): void {
    this.shape = JSON.stringify(params)
    this.values.clear()
    for (const param of params) this.values.set(param.id, this.source.read(param.id))
  }

  private leave(changed: (change: Change) => void): void {
    this.listeners.delete(changed)
    if (this.listeners.size > 0) return
    this.stop?.()
    this.stop = null
  }

  private emit(change: Change): void {
    for (const listener of this.listeners) listener(change)
  }
}
