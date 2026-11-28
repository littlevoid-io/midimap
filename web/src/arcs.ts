// The ring of an encoder: 270 degrees from the lower left, clockwise, in a 22 x 22 box. A light is drawn as arcs
// along it, each its own path (no dashes).
import { pulses, type Light, type Segment, type Shift } from './lights'
import type { Pickup } from './pickup'

const CENTER = 11
const RADIUS = 9
const START = (135 * Math.PI) / 180
const TURN = (270 * Math.PI) / 180
// px along the ring.
const LENGTH = RADIUS * TURN
const SEGMENT_GAP = 1.6 / LENGTH
// The mark at the origin of a bound control: lit at every value, so a value of 0 still shows its color.
const MARK = 2.4 / LENGTH

// The pickup indicator: half the width of the band around the travel left, and half the length of the tick at the
// physical position, both across the ring.
const BAND = 2.75
const TICK = 3.5
// The virtual knob (`knobRect`): a rounded rectangle across the ring, longer than the tick so that a knob at the
// physical position frames it, and as wide as a few degrees of the ring.
const KNOB = { length: 9, width: 4.5, radius: 1.5 }

// `pulse`: its turn in the pulse after a move of the window (0 first), absent: none.
export type Arc = { path: string; faded: 0 | 1 | 2; pulse?: number }
// `track`: below, unlit; `mark`: the origin of a bound control; `lit`: the value, with the glow.
export type Arcs = { track: Arc[]; mark: Arc | null; lit: Arc[] }
// `tick`: the physical position; `band`: the outline of the travel left until pickup, null once picked up.
export type PickupArcs = { tick: string; band: string | null }

function point(at: number, radius = RADIUS): string {
  const angle = START + at * TURN
  return `${(CENTER + radius * Math.cos(angle)).toFixed(3)} ${(CENTER + radius * Math.sin(angle)).toFixed(3)}`
}

function large(from: number, to: number): number {
  return (to - from) * 270 > 180 ? 1 : 0
}

// The path of the ring from `from` to `to`, fractions of the sweep.
export function arcPath(from: number, to: number): string {
  return `M ${point(from)} A ${RADIUS} ${RADIUS} 0 ${large(from, to)} 1 ${point(to)}`
}

// The outline of a band wider than the ring from `from` to `to`: out along the outer edge, back along the inner one.
export function bandPath(from: number, to: number): string {
  const [outer, inner, flag] = [RADIUS + BAND, RADIUS - BAND, large(from, to)]
  const out = `M ${point(from, outer)} A ${outer} ${outer} 0 ${flag} 1 ${point(to, outer)}`
  return `${out} L ${point(to, inner)} A ${inner} ${inner} 0 ${flag} 0 ${point(from, inner)} Z`
}

export function pickupArcs(pickup: Pickup): PickupArcs {
  const tick = `M ${point(pickup.at, RADIUS - TICK)} L ${point(pickup.at, RADIUS + TICK)}`
  return { tick, band: pickup.travel ? bandPath(...pickup.travel) : null }
}

// The attributes of the virtual knob at `at`: drawn across the ring right of its centre, then turned to `at`.
export function knobRect(at: number) {
  const { length, width, radius } = KNOB
  const turn = (((START + at * TURN) * 180) / Math.PI).toFixed(3)
  const [x, y] = [CENTER + RADIUS - length / 2, CENTER - width / 2]
  return { x, y, width: length, height: width, rx: radius, transform: `rotate(${turn} ${CENTER} ${CENTER})` }
}

function arc(from: number, to: number, faded: 0 | 1 | 2 = 0): Arc {
  return { path: arcPath(from, to), faded }
}

// A short arc centred on `at`, kept on the ring.
function mark(at: number): Arc {
  const from = Math.min(Math.max(at - MARK / 2, 0), 1 - MARK)
  return arc(from, from + MARK)
}

function segments(lights: Segment[], shift: Shift | undefined): Arcs {
  const size = (1 - (lights.length - 1) * SEGMENT_GAP) / lights.length
  const turns = pulses(lights, shift)
  const arcs = lights.map((segment, index) => {
    const from = index * (size + SEGMENT_GAP)
    return { arc: { ...arc(from, from + size, segment.faded), pulse: turns[index] ?? undefined }, lit: segment.lit }
  })
  return {
    track: arcs.filter((one) => !one.lit).map((one) => one.arc),
    mark: null,
    lit: arcs.flatMap((one) => (one.lit ? [one.arc] : [])),
  }
}

export function arcsOf(light: Light): Arcs {
  const whole = [arc(0, 1)]
  if (light.shape === 'segments') return segments(light.segments, light.shift)
  if (light.shape === 'switch')
    return light.on ? { track: [], mark: null, lit: whole } : { track: whole, mark: mark(0), lit: [] }
  if (light.shape === 'none') return { track: whole, mark: null, lit: [] }
  const [from, to] = [Math.min(light.from, light.to), Math.max(light.from, light.to)]
  return { track: whole, mark: mark(light.from), lit: to > from ? [arc(from, to)] : [] }
}
