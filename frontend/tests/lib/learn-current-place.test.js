import { describe, expect, it } from 'vitest'
import learnCurrentPlace from '../../src/lib/learn/learn-current-place.js'

function placeFor(person) {
  return learnCurrentPlace(null, person)
}

describe('learnCurrentPlace', () => {
  it('points tenure-track faculty to interim while the backend clock has it ahead', () => {
    const person = { tenureStatus: 'On Track', tenureClock: { isInterimAhead: true } }

    expect(placeFor(person)).toEqual({ topicId: 'interim-review', stepIndex: -1 })
  })

  it('points tenure-track faculty to tenure once the backend clock moves past interim', () => {
    const person = { tenureStatus: 'On Track', tenureClock: { isInterimAhead: false } }

    expect(placeFor(person).topicId).toBe('tenure-review')
  })

  it('points other ranked faculty to rank advancement', () => {
    expect(placeFor({ tenureStatus: 'Tenured', rank: 'Associate Professor' }).topicId).toBe('rank-advancement')
  })

  it('has no topic without a person', () => {
    expect(placeFor(null).topicId).toBe('')
  })
})
