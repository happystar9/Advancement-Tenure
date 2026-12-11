import { describe, expect, it } from 'vitest'
import { isComprehensiveReadyForLetter } from '../../src/lib/fet-forms/letter/letter-share.js'

describe('isComprehensiveReadyForLetter', () => {
  it('waits for a comprehensive review to exist and be submitted', () => {
    expect(isComprehensiveReadyForLetter(null)).toBe(false)
    expect(isComprehensiveReadyForLetter({ status: 'draft', allMembersAcknowledged: true })).toBe(false)
  })

  it('waits for every member to agree or disagree', () => {
    expect(isComprehensiveReadyForLetter({ status: 'submitted', allMembersAcknowledged: false })).toBe(false)
    expect(isComprehensiveReadyForLetter({ status: 'submitted', allMembersAcknowledged: true })).toBe(true)
  })
})
