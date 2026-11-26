// The adapter over a plain object (`adapter.ts`): for demos, tests and apps without a panel library.
import type { Adapter, Change, Param } from './adapter.ts'

// A field of the object: its value and how the mapper sees it; `label` defaults to its key, `group` to its folder.
export type Field = Omit<Param, 'id' | 'label'> & { label?: string; value: number }

// The owner of a folder of `panel` (`''`: the panel itself).
export function ownerOf(panel: string, folder: string): string {
  return folder ? `${panel}/${folder}` : panel
}

// The folder and the key of a path `<folder>/<key>` (no `/`: no folder).
function parts(path: string): [string, string] {
  const slash = path.lastIndexOf('/')
  return [path.slice(0, Math.max(slash, 0)), path.slice(slash + 1)]
}

// `fields` by path `<folder>/<key>`, changed in place. `set` is the app changing a value, `activate` the user opening
// a folder.
export class ObjectAdapter implements Adapter {
  readonly panel: string
  readonly fields: Record<string, Field>
  private readonly listeners = new Set<(change: Change) => void>()
  private current: string | null = null

  constructor(panel: string, fields: Record<string, Field>) {
    this.panel = panel
    this.fields = fields
  }

  // The target of a path.
  target(path: string): string {
    const [folder, key] = parts(path)
    return `${ownerOf(this.panel, folder)}:${key}`
  }

  params(): Param[] {
    return Object.entries(this.fields).map(([path, field]) => {
      const [folder, key] = parts(path)
      return { ...field, id: this.target(path), label: field.label ?? key, group: field.group ?? folder }
    })
  }

  read(target: string): number {
    return this.field(target).value
  }

  write(target: string, value: number): void {
    const field = this.field(target)
    if (field.style !== 'pulse') field.value = value
    this.emit({ kind: 'values', targets: [target] })
  }

  watch(changed: (change: Change) => void): () => void {
    this.listeners.add(changed)
    return () => this.listeners.delete(changed)
  }

  active(): string | null {
    return this.current
  }

  set(path: string, value: number): void {
    this.write(this.target(path), value)
  }

  // The folder the user works in (`''`: the panel itself); null: none.
  activate(folder: string | null): void {
    this.current = folder === null ? null : ownerOf(this.panel, folder)
    this.emit({ kind: 'active' })
  }

  private field(target: string): Field {
    const path = Object.keys(this.fields).find((key) => this.target(key) === target)
    if (path === undefined) throw new Error(`${this.panel} has no target ${target}`)
    return this.fields[path] as Field
  }

  private emit(change: Change): void {
    for (const listener of this.listeners) listener(change)
  }
}
