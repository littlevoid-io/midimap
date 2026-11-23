// Whether `element` (a `truncate` element) cuts its text.
export function overflows(element: Element | null): boolean {
  return Boolean(element && element.scrollWidth > element.clientWidth)
}
