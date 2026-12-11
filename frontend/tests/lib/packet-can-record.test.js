import { describe, expect, it } from 'vitest'
import { PACKET_DECISIONS } from '../../src/lib/packets/packet-decisions.js'

describe('packet canRecord', () => {
  it('reads the server flag for both the Provost and the President', () => {
    for (const roleName of ['provost', 'president']) {
      const { canRecord } = PACKET_DECISIONS[roleName]

      expect(canRecord({ isAtForward: true, canRecord: true })).toBe(true)
      expect(canRecord({ isAtForward: true, canRecord: false })).toBe(false)
      expect(canRecord({ isAtForward: true })).toBe(false)
    }
  })
})

describe('packet waiting copy', () => {
  it('tells the Provost and President a final review can no longer be changed', () => {
    for (const roleName of ['provost', 'president']) {
      const copy = PACKET_DECISIONS[roleName].waitingCopy({ isAtForward: true, isPresApprove: true, hasFinalDecision: true })

      expect(copy).toBe('This review is final, so this decision can no longer be changed.')
    }
  })

  it('keeps the usual copy while the review is open', () => {
    const copy = PACKET_DECISIONS.president.waitingCopy({ isAtForward: true, isPresApprove: true, hasFinalDecision: false })

    expect(copy).toBe('You can switch this until the review is final.')
  })
})
