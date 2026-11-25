// The easing curves of `utils/easing` (Penner, by tween.js name `<Family>.<In|Out|InOut|OutIn>`, and `Linear.None`),
// ported; the names and their order are those of `spec/curves.json`. `spec/vectors/curves.json` holds their values
// from Python.
import spec from '../../spec/curves.json'

export type Curve = (t: number) => number
type Family = { In: Curve; Out: Curve; InOut: Curve }

const BACK = 1.70158
const ELASTIC_PERIOD = 5 * Math.PI
const BOUNCE = 7.5625
// End, center and offset of each arc of the bounce.
const BOUNCE_STEPS = [
  [1 / 2.75, 0, 0],
  [2 / 2.75, 1.5 / 2.75, 0.75],
  [2.5 / 2.75, 2.25 / 2.75, 0.9375],
  [Infinity, 2.625 / 2.75, 0.984375],
] as const

function power(exponent: number): Family {
  return {
    In: (t) => t ** exponent,
    Out: (t) => 1 - (1 - t) ** exponent,
    InOut: (t) => (t < 0.5 ? 0.5 * (2 * t) ** exponent : 1 - 0.5 * (2 - 2 * t) ** exponent),
  }
}

function bounceOut(t: number): number {
  const [, center, offset] = BOUNCE_STEPS[BOUNCE_STEPS.findIndex(([end]) => t < end)]
  return BOUNCE * (t - center) ** 2 + offset
}

function elasticIn(t: number): number {
  return t === 0 || t === 1 ? t : -(2 ** (10 * (t - 1))) * Math.sin((t - 1.1) * ELASTIC_PERIOD)
}

function elasticOut(t: number): number {
  return t === 0 || t === 1 ? t : 2 ** (-10 * t) * Math.sin((t - 0.1) * ELASTIC_PERIOD) + 1
}

function elasticInOut(t: number): number {
  if (t === 0 || t === 1) return t
  const wave = Math.sin((2 * t - 1.1) * ELASTIC_PERIOD)
  return t < 0.5 ? -0.5 * 2 ** (10 * (2 * t - 1)) * wave : 0.5 * 2 ** (-10 * (2 * t - 1)) * wave + 1
}

function backInOut(t: number): number {
  const s = BACK * 1.525
  const u = 2 * t
  return u < 1 ? 0.5 * u * u * ((s + 1) * u - s) : 0.5 * ((u - 2) ** 2 * ((s + 1) * (u - 2) + s) + 2)
}

function exponentialInOut(t: number): number {
  if (t === 0 || t === 1) return t
  return t < 0.5 ? 0.5 * 1024 ** (2 * t - 1) : 0.5 * (2 - 2 ** (-10 * (2 * t - 1)))
}

function circularInOut(t: number): number {
  return t < 0.5 ? 0.5 * (1 - Math.sqrt(1 - (2 * t) ** 2)) : 0.5 * (Math.sqrt(1 - (2 * t - 2) ** 2) + 1)
}

const FAMILIES: Record<string, Family> = {
  Quadratic: power(2),
  Cubic: power(3),
  Quartic: power(4),
  Quintic: power(5),
  Sinusoidal: {
    In: (t) => 1 - Math.sin(((1 - t) * Math.PI) / 2),
    Out: (t) => Math.sin((t * Math.PI) / 2),
    InOut: (t) => 0.5 * (1 - Math.sin(Math.PI * (0.5 - t))),
  },
  Exponential: {
    In: (t) => (t === 0 ? 0 : 1024 ** (t - 1)),
    Out: (t) => (t === 1 ? 1 : 1 - 2 ** (-10 * t)),
    InOut: exponentialInOut,
  },
  Circular: {
    In: (t) => 1 - Math.sqrt(1 - t * t),
    Out: (t) => Math.sqrt(1 - (t - 1) ** 2),
    InOut: circularInOut,
  },
  Elastic: { In: elasticIn, Out: elasticOut, InOut: elasticInOut },
  Back: {
    In: (t) => (t === 1 ? 1 : t * t * ((BACK + 1) * t - BACK)),
    Out: (t) => (t === 0 ? 0 : (t - 1) ** 2 * ((BACK + 1) * (t - 1) + BACK) + 1),
    InOut: backInOut,
  },
  Bounce: {
    In: (t) => 1 - bounceOut(1 - t),
    Out: bounceOut,
    InOut: (t) => (t < 0.5 ? (1 - bounceOut(1 - 2 * t)) * 0.5 : bounceOut(2 * t - 1) * 0.5 + 0.5),
  },
}

// `Out` over the first half, `In` over the second: fast at both ends, slow through the middle (0.5 at 0.5).
function outIn({ In, Out }: Family): Curve {
  return (t) => (t < 0.5 ? 0.5 * Out(2 * t) : 0.5 + 0.5 * In(2 * t - 1))
}

// The curve named `<Family>.<Kind>`; a name without a port throws.
function curveOf(name: string): Curve {
  if (name === spec.linear) return (t) => t
  const [family, kind] = name.split('.')
  const curves = FAMILIES[family]
  if (!curves || !(kind === 'OutIn' || kind in curves)) throw new Error(`no curve ${name}`)
  return kind === 'OutIn' ? outIn(curves) : curves[kind as keyof Family]
}

export const EASINGS: Record<string, Curve> = Object.fromEntries(
  Object.keys(spec.curves).map((name) => [name, curveOf(name)]),
)
