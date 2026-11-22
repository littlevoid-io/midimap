// The ring of an encoder: 270 degrees from the lower left, clockwise, in a 22 x 22 box. A light is drawn as arcs
// along it, each its own path (no dashes).
import type { Light, Segment } from './lights'

const CENTER = 11
const RADIUS = 9
const START = (135 * Math.PI) / 180
const TURN = (270 * Math.PI) / 180
// px along the ring.
const LENGTH = RADIUS * TURN
const SEGMENT_GAP = 2.4 / LENGTH
// The mark at the origin of a bound control: lit at every value, so a value of 0 still shows its color.
const MARK = 2.4 / LENGTH

export type Arc = { path: string; faded: boolean }
// `track`: below, unlit; `mark`: the origin of a bound control; `lit`: the value, with the glow.
export type Arcs = { track: Arc[]; mark: Arc | null; lit: Arc[] }

function point(at: number): string {
  const angle = START + at * TURN
  return `${(CENTER + RADIUS * Math.cos(angle)).toFixed(3)} ${(CENTER + RADIUS * Math.sin(angle)).toFixed(3)}`
}

// The path of the ring from `from` to `to`, fractions of the sweep.
export function arcPath(from: number, to: number): string {
  const large = (to - from) * 270 > 180 ? 1 : 0
  return `M ${point(from)} A ${RADIUS} ${RADIUS} 0 ${large} 1 ${point(to)}`
}

function arc(from: number, to: number, faded = false): Arc {
  return { path: arcPath(from, to), faded }
}

// A short arc centred on `at`, kept on the ring.
function mark(at: number): Arc {
  const from = Math.min(Math.max(at - MARK / 2, 0), 1 - MARK)
  return arc(from, from + MARK)
}

function segments(lights: Segment[]): Arcs {
  const size = (1 - (lights.length - 1) * SEGMENT_GAP) / lights.length
  const arcs = lights.map((segment, index) => {
    const from = index * (size + SEGMENT_GAP)
    return { arc: arc(from, from + size, segment.faded), lit: segment.lit }
  })
  return {
    track: arcs.filter((one) => !one.lit).map((one) => one.arc),
    mark: null,
    lit: arcs.flatMap((one) => (one.lit ? [one.arc] : [])),
  }
}

export function arcsOf(light: Light): Arcs {
  const whole = [arc(0, 1)]
  if (light.shape === 'segments') return segments(light.segments)
  if (light.shape === 'switch')
    return light.on ? { track: [], mark: null, lit: whole } : { track: whole, mark: mark(0), lit: [] }
  if (light.shape === 'none') return { track: whole, mark: null, lit: [] }
  const [from, to] = [Math.min(light.from, light.to), Math.max(light.from, light.to)]
  return { track: whole, mark: mark(light.from), lit: to > from ? [arc(from, to)] : [] }
}
