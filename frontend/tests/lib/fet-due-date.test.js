import { describe, expect, it } from 'vitest'
import { springSemesterEnd } from '../../src/lib/fet-create/fet-due-date.js'

const TERMS = [
  { academicYear: 2026, term: 'fall', startsOn: '2026-08-24', endsOn: '2026-12-18' },
  { academicYear: 2026, term: 'spring', startsOn: '2027-01-11', endsOn: '2027-05-07' },
  { academicYear: 2027, term: 'spring', startsOn: '2028-01-10', endsOn: '2028-05-05' },
]

describe('springSemesterEnd', () => {
  it('uses the Banner end date of the coming spring during fall', () => {
    expect(springSemesterEnd(TERMS, new Date(2026, 10, 23))).toBe('2027-05-07')
  })

  it('keeps the current spring while it is still running', () => {
    expect(springSemesterEnd(TERMS, new Date(2027, 2, 1))).toBe('2027-05-07')
  })

  it('moves to the next spring once this one has ended', () => {
    expect(springSemesterEnd(TERMS, new Date(2027, 5, 1))).toBe('2028-05-05')
  })

  it('falls back to May 15 when Banner has not published the spring', () => {
    expect(springSemesterEnd([], new Date(2026, 10, 23))).toBe('2027-05-15')
    expect(springSemesterEnd([], new Date(2027, 2, 1))).toBe('2027-05-15')
  })
})
