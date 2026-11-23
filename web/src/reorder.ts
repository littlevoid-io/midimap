// Where a page thumb dragged along the overview lands, and where its insert bar shows.

// The bar beside a thumb: before it, after it, or none.
export type Bar = 'before' | 'after' | ''

// The place, from 1, of page `page` released at `x`: one after each other thumb whose center (`centers`, px, of the
// pages from 1) is left of `x`.
export function landing(x: number, centers: number[], page: number): number {
  return centers.filter((center, i) => i !== page - 1 && center < x).length + 1
}

// The bar of the thumb of page `thumb` while page `page` would land at `place` (0: not dragged): on the side of that
// thumb the dragged one comes to; none where it stays.
export function barOf(thumb: number, page: number, place: number): Bar {
  if (thumb !== place || place === page) return ''
  return place < page ? 'before' : 'after'
}
