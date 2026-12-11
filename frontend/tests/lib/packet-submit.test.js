import { describe, expect, it } from 'vitest'
import { responsesAllowPacketSubmit } from '../../src/lib/fet-forms/letter/packet-submit.js'

const allIn = [
  { authorRole: 'candidate', isSubmitted: true },
  { authorRole: 'chair', isSubmitted: true },
  { authorRole: 'dean', isSubmitted: true },
]
const chairMissing = allIn.filter((item) => item.authorRole !== 'chair')

describe('responsesAllowPacketSubmit', () => {
  it('allows the packet once all three responses are in', () => {
    expect(responsesAllowPacketSubmit(allIn, false, true)).toBe(true)
  })

  it('blocks a missing response until the server says the due date has passed', () => {
    expect(responsesAllowPacketSubmit(chairMissing, false, true)).toBe(false)
  })

  it('allows a missing response once the due date has passed', () => {
    expect(responsesAllowPacketSubmit(chairMissing, true, true)).toBe(true)
  })

  it('blocks the packet until the letter is shared, even after the due date', () => {
    expect(responsesAllowPacketSubmit(chairMissing, true, false)).toBe(false)
    expect(responsesAllowPacketSubmit(chairMissing, true)).toBe(false)
  })
})
