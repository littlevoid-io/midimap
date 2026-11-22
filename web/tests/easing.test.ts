// The port of `utils/easing` against the values of the Python curves (`curves` of the vectors).
import { expect, test } from 'vitest'
import vectors from '../../spec/vectors.json'
import { EASINGS } from '../src/easing'

test('the port has the curves of utils/easing, in its order', () => {
  expect(Object.keys(EASINGS)).toEqual(vectors.curves.map((sampled) => sampled.curve))
})

test.each(vectors.curves)('$curve has the values of utils/easing', ({ curve, values }) => {
  const steps = values.length - 1
  values.forEach((value, step) => expect(EASINGS[curve](step / steps), `${curve} at ${step}`).toBeCloseTo(value, 5))
})
