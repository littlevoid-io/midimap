// The number texts of the fixture host against `valueText` of Python (`texts` of the vectors).
import { expect, test } from 'vitest'
import vectors from '../../spec/vectors.json'
import { numberText } from '../src/dev/text'

const numbers = vectors.texts.filter((item) => item.mode === 'range' && !item.stepped && !item.options.length)

test.each(numbers)('$value reads $text', ({ value, text }) => {
  expect(numberText(value)).toBe(text)
})
