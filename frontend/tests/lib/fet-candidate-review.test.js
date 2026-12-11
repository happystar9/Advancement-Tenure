import { describe, expect, it } from 'vitest'
import { asNewReviewCandidate } from '../../src/lib/fet-create/fet-candidate-review.js'
import { isFetTrack } from '../../src/lib/fet-create/fet-review-track.js'

const PERSON = {
  id: '12',
  rank: 'Assistant Professor',
  reviewId: '40',
  reviewType: 'Advancement',
  reviewTypeLabel: 'Advancement to Associate Professor',
  targetRank: 'Associate Professor',
}

describe('asNewReviewCandidate', () => {
  it('drops a finished review so the new team starts a fresh one', () => {
    const candidate = asNewReviewCandidate({ ...PERSON, hasFinalDecision: true })

    expect(candidate.reviewId).toBeNull()
    expect(candidate.targetRank).toBeNull()
    expect(isFetTrack(candidate.reviewType)).toBe(false)
    expect(candidate.rank).toBe('Assistant Professor')
  })

  it('keeps an open review so its team joins it', () => {
    const person = { ...PERSON, hasFinalDecision: false }

    expect(asNewReviewCandidate(person)).toBe(person)
  })

  it('passes through a missing person', () => {
    expect(asNewReviewCandidate(null)).toBeNull()
  })
})
