// The pages of the fixture host, rough stand-ins for `core/paging.py`: the pages with rows (`?pages=<n>`, default 2)
// and the page shown, up to the draft after the last one. Page `n` of the start binds the first `n` encoders in a
// color of its own, so a move shows in the overview. A new page is the draft, reached by a turn.
import type { Act, Bound } from '../protocol'

const COLORS = ['ff8000', '00a0ff', '40d070', 'ff4060', 'b070ff', 'ffd030']
const START = Number(new URLSearchParams(location.search).get('pages') ?? 2)

// `order`: the start number of each page, in page order (0: a page without rows).
export const pages = {
  order: Array.from({ length: START }, (_, i) => i + 1),
  page: 1,
  get count(): number {
    return this.order.length
  },
}

function shownAt(page: number): void {
  pages.page = Math.min(Math.max(page, 1), pages.count + 1)
}

export function turn(step: number): void {
  shownAt(pages.page + step)
}

// The number of `page` once page `moved` took the place `to` (`renumbered` of `core/rows.py`).
function renumbered(page: number, moved: number, to: number): number {
  if (page === moved) return to
  if (moved < page && page <= to) return page - 1
  return to <= page && page < moved ? page + 1 : page
}

// `move`: page `name` takes the place `to`, the page shown stays shown. `remove`: `name` goes; the page shown
// stays, or the one before `name` shows when it was `name`.
export function pageAct(action: Act['action'], name: string, to: number): void {
  const page = Number(name)
  if (action === 'move' && page <= pages.count && to >= 1 && to <= pages.count) {
    pages.order.splice(to - 1, 0, ...pages.order.splice(page - 1, 1))
    pages.page = renumbered(pages.page, page, to)
  } else if (action === 'remove') {
    const shown = page <= pages.page ? pages.page - 1 : pages.page
    pages.order.splice(page - 1, 1)
    if (!pages.count) pages.order.push(0)
    shownAt(shown)
  }
}

// The bindings of every page.
export function boundOf(): Bound[] {
  return pages.order.flatMap((start, i) =>
    Array.from({ length: start }, (_, k) => ({
      page: i + 1,
      control: `k${k + 1}`,
      target: `geo${start}:Par${k + 1}`,
      label: `Par ${k + 1}`,
      color: COLORS[(start - 1) % COLORS.length],
      group: '',
      auto: false,
    })),
  )
}
