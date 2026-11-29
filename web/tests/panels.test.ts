// The panels of the device profiles. `panels.json`: the places and page-map marks of the Launch Control XL 3 as laid
// out before runs (`runs.ts`) existed; its joins are runs of equal tracks or hold a `size`, so they stay as they were.
import { expect, test } from 'vitest'
import { place, span } from '../src/geometry'
import { dotsOf } from '../src/overview'
import { grid } from '../src/tracks'
import recorded from './panels.json'
import { profile } from './profiles'

test('the Launch Control XL 3 sits where it sat before runs, on the panel and in the page maps', () => {
  const controls = profile('lcxl3')
  recorded.sizes.forEach((bounds, index) => {
    const layout = grid(controls, bounds)
    const places = Object.fromEntries(controls.map((one) => [one.control, place(one, controls, layout)]))
    expect(places).toEqual(recorded.places[index])
  })
  const [dots] = dotsOf(controls, [], 1)
  expect(
    Object.fromEntries(dots.map(({ control, x, y, width, height }) => [control, { x, y, width, height }])),
  ).toEqual(recorded.dots)
})

test('the sixteen MPD218 pads are equally tall, also pads 1-4 over the two button rows', () => {
  const controls = profile('mpd218')
  const layout = grid(controls, { width: 960, height: 400 })
  const heights = controls.filter((one) => one.join === 'pads').map((pad) => span(pad, controls, layout).height)
  expect(Math.max(...heights) - Math.min(...heights)).toBeLessThanOrEqual(1)
})

test('the eight MiniLab 3 pads are equally wide over the tracks of their row, on the panel and in the page maps', () => {
  const controls = profile('minilab3')
  const pads = controls.filter((one) => one.join === 'pads')
  const layout = grid(controls, { width: 1100, height: 600 })
  const widths = pads.map((pad) => place(pad, controls, layout).width)
  expect(Math.max(...widths) - Math.min(...widths)).toBeLessThanOrEqual(1)
  const [first, last] = [place(pads[0], controls, layout), place(pads[7], controls, layout)]
  expect([first.x, last.x + last.width]).toEqual([Math.round(layout.columns.offsets[4]), 1100])
  const [dots] = dotsOf(controls, [], 1)
  const marks = dots.filter((dot) => pads.some((pad) => pad.control === dot.control))
  expect(new Set(marks.map((mark) => mark.width)).size).toBe(1)
})
