// A number as `valueText` of `core/values.py` shows it (`texts` of the vectors): three significant digits without
// trailing zeros, whole where Python's `.3g` would use an exponent.

// `toExponential` rounds a tie away from zero, Python's format to the even digit.
function rounded(value: number): string {
  const finer = value.toExponential(3)
  const [mantissa, exponent] = finer.split('e')
  const tie = Number(finer) === value && mantissa.endsWith('5')
  const even = Number(mantissa.at(-2)) % 2 === 0
  return tie && even ? `${mantissa.slice(0, -1)}e${exponent}` : value.toExponential(2)
}

export function numberText(value: number): string {
  const text = rounded(value)
  const exponent = Number(text.split('e')[1])
  if (value !== 0 && (exponent < -4 || exponent >= 3)) return String(Math.floor(value + 0.5))
  return String(Number(text))
}
