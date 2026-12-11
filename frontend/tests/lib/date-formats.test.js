import { describe, expect, it } from 'vitest'
import { formatDate } from '../../src/lib/format-date.js'
import formatTableDate from '../../src/lib/table/format-table-date.js'
import { formatLetterDate } from '../../src/lib/fet-forms/letter/recommendation-letter.js'
import { readableDate } from '../../src/lib/admin/due-dates/due-date-text.js'
import { dayLabel } from '../../src/lib/table/due-countdown.js'

describe('formatDate options', () => {
  it('uses long month names when asked', () => {
    expect(formatDate('2026-09-05', { isLong: true })).toBe('September 5, 2026')
  })

  it('returns the invalid fallback for text that is not a date', () => {
    expect(formatDate('soon')).toBe('soon')
    expect(formatDate('soon', { invalid: '' })).toBe('')
  })
})

describe('date wrappers', () => {
  it('formats table dates from the day part only', () => {
    expect(formatTableDate('2026-03-01T23:30:00Z')).toBe('Mar 1, 2026')
    expect(formatTableDate('')).toBe('—')
    expect(formatTableDate('Fall 2026')).toBe('Fall 2026')
  })

  it('formats letter dates and hides bad ones', () => {
    expect(formatLetterDate('2026-03-01')).toBe('Mar 1, 2026')
    expect(formatLetterDate('')).toBe('')
    expect(formatLetterDate('not a date')).toBe('')
  })

  it('writes readable due dates with long months', () => {
    expect(readableDate('2026-03-01')).toBe('March 1, 2026')
    expect(readableDate('2026-03-01T10:00:00')).toBe('March 1, 2026')
    expect(readableDate('later')).toBe('later')
  })
})

describe('dayLabel', () => {
  it('uses the singular for one day', () => {
    expect(dayLabel(1)).toBe('1 day')
    expect(dayLabel(3)).toBe('3 days')
  })
})
