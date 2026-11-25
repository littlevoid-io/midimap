// The number texts of the fixture host against `valueText` of Python (`texts` of the vectors).
import { expect, test } from 'vitest'
import texts from '../../spec/vectors/texts.json'
import { numberText } from '../src/dev/text'

const numbers = texts.filter((item) => item.mode === 'range' && !item.stepped && !item.options.length)

test.each(numbers)('$value reads $text', ({ value, text }) => {
  expect(numberText(value)).toBe(text)
})
