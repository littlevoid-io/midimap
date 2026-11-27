// One full repaint of the page without a visible change: the body at an opacity of 0.999 for two animation frames,
// then as it was. Workaround for the browser of a TouchDesigner Web Render TOP (2025.33230), which can stall after a
// resize with an empty texture until the page is damaged; this change was measured to end that stall at once. A
// request while one runs adds nothing: its restore, two frames on, is a change too.

let running = false

export function repaint(): void {
  if (running) return
  running = true
  const style = document.body.style
  const opacity = style.opacity
  style.opacity = '0.999'
  requestAnimationFrame(() =>
    requestAnimationFrame(() => {
      style.opacity = opacity
      running = false
    }),
  )
}
