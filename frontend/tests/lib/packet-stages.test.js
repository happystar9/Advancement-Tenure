import { describe, expect, it } from 'vitest'
import { PACKET_STAGES } from '../../src/lib/role/packet-stages.js'
import { canForwardToProvost } from '../../src/lib/table/at-recommendation-label.js'

const AT_A_T = { isFetForward: true, isAtForward: false, isLetterComplete: true }
const SENT_ON = { ...AT_A_T, isAtForward: true }

function shownIn(row) {
  return Object.keys(PACKET_STAGES).filter((stage) => PACKET_STAGES[stage].isShown(row))
}

describe('packet stages', () => {
  it('keeps a packet at A&T in the A&T current list', () => {
    expect(shownIn(AT_A_T)).toEqual(['atcCurrent'])
  })

  it('moves a sent packet to A&T completed and the Provost and President current lists', () => {
    expect(shownIn(SENT_ON)).toEqual(['atcCompleted', 'provostCurrent', 'presidentCurrent'])
  })

  it('keeps a sent packet current for the Provost and President until the review is final', () => {
    expect(shownIn({ ...SENT_ON, hasFinalDecision: false })).toEqual(['atcCompleted', 'provostCurrent', 'presidentCurrent'])
  })

  it('moves a review with a final decision to the Provost and President completed lists', () => {
    expect(shownIn({ ...SENT_ON, hasFinalDecision: true })).toEqual(['atcCompleted', 'provostCompleted', 'presidentCompleted'])
  })

  it('leaves ended-early reviews out of every current list', () => {
    expect(shownIn({ ...AT_A_T, isEndedEarly: true })).toEqual(['atcCompleted'])
    expect(shownIn({ ...SENT_ON, isEndedEarly: true })).toEqual(['atcCompleted', 'provostCompleted', 'presidentCompleted'])
  })

  it('counts only current packets as needing the Provost and President', () => {
    expect(PACKET_STAGES.provostCurrent.needsAction(SENT_ON)).toBe(true)
    expect(PACKET_STAGES.presidentCompleted.needsAction({ ...SENT_ON, hasFinalDecision: true })).toBe(false)
  })

  it('leaves a review ended before it reached A&T out of the A&T lists', () => {
    expect(shownIn({ isFetForward: false, isEndedEarly: true })).toEqual([])
  })
})

describe('canForwardToProvost', () => {
  it('lets the admin send a complete packet that is at A&T', () => {
    expect(canForwardToProvost(AT_A_T)).toBe(true)
  })

  it('does not offer sending a sent or ended-early packet', () => {
    expect(canForwardToProvost(SENT_ON)).toBe(false)
    expect(canForwardToProvost({ ...AT_A_T, isEndedEarly: true })).toBe(false)
  })
})
