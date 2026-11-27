// The example messages of the vectors are valid by the schema the types of the page are generated from.
import Ajv2020 from 'ajv/dist/2020'
import { expect, test } from 'vitest'
import schema from '../../spec/protocol.json'
import messages from '../../spec/vectors/messages.json'

// `protocolVersion` of the schema root: the version of the messages, a keyword of this schema only.
const ajv = new Ajv2020({ keywords: ['protocolVersion'] }).addSchema(schema, 'protocol')
const DIRECTIONS = { page: 'ToPage', host: 'ToHost' }

test.each(messages)('a message to the $to is valid: $message.type', ({ to, message }) => {
  const validate = ajv.getSchema(`protocol#/$defs/${DIRECTIONS[to as keyof typeof DIRECTIONS]}`)
  expect(validate?.(message), JSON.stringify(validate?.errors)).toBe(true)
})

test('a message with an unknown type is not valid', () => {
  expect(ajv.getSchema('protocol#/$defs/ToHost')?.({ type: 'state' })).toBe(false)
})
