// Screen tones of an LED color (`rrggbb`): `lit` keeps the lightness order of the LEDs (deep blue darkest, yellow
// brightest) inside a band that reads on the dark ground, at the most chroma sRGB allows; `dim` is a toggle that is
// off, `tint` the plate of a selected group. The lit tone with alpha: `glow` around a light, `mark` the origin of a
// bound encoder or fader (dimmer than any value), `faint` its unlit track.

export type Tones = { lit: string; dim: string; tint: string }
type Triple = [number, number, number]

const LIT_BAND = { base: 0.6, mid: 0.452, scale: 0.62, top: 0.92 }
const NEUTRAL = 0.02
// Alpha of the lit tone, as the last byte of `#rrggbbaa`. Precomputed: Chromium 132 (the Web Render TOP) drops a
// `color-mix()` whose percentage is a `calc()`, and the glow with it.
const ALPHA = { glow: '8c', mark: '73', faint: '3d' }
const toLinear = (channel: number) => (channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4)
const toGamma = (channel: number) => (channel <= 0.0031308 ? 12.92 * channel : 1.055 * channel ** (1 / 2.4) - 0.055)
const cache = new Map<string, Tones>()

function oklab(hex: string): Triple {
  const [red, green, blue] = [0, 2, 4].map((at) => toLinear(parseInt(hex.slice(at, at + 2), 16) / 255))
  const long = Math.cbrt(0.4122214708 * red + 0.5363325363 * green + 0.0514459929 * blue)
  const medium = Math.cbrt(0.2119034982 * red + 0.6806995451 * green + 0.1073969566 * blue)
  const short = Math.cbrt(0.0883024619 * red + 0.2817188376 * green + 0.6299787005 * blue)
  return [
    0.2104542553 * long + 0.793617785 * medium - 0.0040720468 * short,
    1.9779984951 * long - 2.428592205 * medium + 0.4505937099 * short,
    0.0259040371 * long + 0.7827717662 * medium - 0.808675766 * short,
  ]
}

function linearOf(lightness: number, chroma: number, hue: number): Triple {
  const a = chroma * Math.cos(hue)
  const b = chroma * Math.sin(hue)
  const long = (lightness + 0.3963377774 * a + 0.2158037573 * b) ** 3
  const medium = (lightness - 0.1055613458 * a - 0.0638541728 * b) ** 3
  const short = (lightness - 0.0894841775 * a - 1.291485548 * b) ** 3
  return [
    4.0767416621 * long - 3.3077115913 * medium + 0.2309699292 * short,
    -1.2684380046 * long + 2.6097574011 * medium - 0.3413193965 * short,
    -0.0041960863 * long - 0.7034186147 * medium + 1.707614701 * short,
  ]
}

const inGamut = (rgb: Triple) => rgb.every((channel) => channel >= -1e-4 && channel <= 1 + 1e-4)

// The color at `lightness` and `hue` (radians) with the most chroma up to `cap` that sRGB holds, as `#rrggbb`.
export function tone(lightness: number, cap: number, hue: number): string {
  let [low, high] = [0, cap]
  for (let step = 0; step < 24; step++) {
    const middle = (low + high) / 2
    if (inGamut(linearOf(lightness, middle, hue))) low = middle
    else high = middle
  }
  const rgb = linearOf(lightness, low, hue).map((channel) => Math.min(1, Math.max(0, channel)))
  return `#${rgb
    .map((channel) =>
      Math.round(toGamma(channel) * 255)
        .toString(16)
        .padStart(2, '0'),
    )
    .join('')}`
}

export function tonesOf(hex: string): Tones {
  const known = cache.get(hex)
  if (known) return known
  const [lightness, a, b] = oklab(hex)
  const hue = Math.atan2(b, a)
  const lit = Math.min(LIT_BAND.top, LIT_BAND.base + (lightness - LIT_BAND.mid) * LIT_BAND.scale)
  // White and greys stay grey: their hue is noise.
  const chroma = Math.hypot(a, b) < NEUTRAL ? 0 : 1
  const tones = {
    lit: tone(lit, 0.3 * chroma, hue),
    dim: tone(0.4, 0.11 * chroma, hue),
    tint: tone(0.27, 0.055 * chroma, hue),
  }
  cache.set(hex, tones)
  return tones
}

// A touched control without a binding: the neutral tones of the unbound look, faded by `--touch` (alpha without
// `calc()`, see `ALPHA`), and no origin mark. `--dim` is the unbound icon under the lit one.
export const TOUCH_STYLE = {
  '--lit': 'rgb(126 134 150 / var(--touch))',
  '--glow': 'rgb(84 91 106 / var(--touch))',
  '--dim': 'var(--color-ink-3)',
  '--mark': 'transparent',
}

// The tones as the CSS variables the cells and the plate read.
export function toneStyle(hex: string | null | undefined): Record<string, string> {
  if (!hex) return {}
  const { lit, dim, tint } = tonesOf(hex)
  const alpha = { '--glow': lit + ALPHA.glow, '--mark': lit + ALPHA.mark, '--faint': lit + ALPHA.faint }
  return { '--lit': lit, '--dim': dim, '--tint': tint, ...alpha }
}
