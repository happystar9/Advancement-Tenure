import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import dueUrgency, { dueStampShortText, dueStampText } from '../../src/lib/fet-forms/due-urgency.js'

beforeEach(() => {
  vi.useFakeTimers()
  vi.setSystemTime(new Date(2026, 2, 10, 23, 30))
})

afterEach(() => {
  vi.useRealTimers()
})

describe('dueUrgency', () => {
  it('has no level without a usable date', () => {
    for (const value of [null, '', '—', 'soon']) {
      expect(dueUrgency(value).level).toBe('none')
    }
  })

  it('stays plain more than 4 weeks out', () => {
    expect(dueUrgency('2026-04-08')).toEqual({ level: 'later', days: 29 })
  })

  it('turns bold within 4 weeks', () => {
    expect(dueUrgency('2026-04-07')).toEqual({ level: 'soon', days: 28 })
    expect(dueUrgency('2026-03-25')).toEqual({ level: 'soon', days: 15 })
  })

  it('turns yellow within 2 weeks', () => {
    expect(dueUrgency('2026-03-24')).toEqual({ level: 'close', days: 14 })
    expect(dueUrgency('2026-03-11')).toEqual({ level: 'close', days: 1 })
  })

  it('turns red on the due date', () => {
    expect(dueUrgency('2026-03-10')).toEqual({ level: 'due', days: 0 })
  })

  it('never decides overdue from the date alone', () => {
    expect(dueUrgency('2026-03-09')).toEqual({ level: 'due', days: 0 })
    expect(dueUrgency('2026-03-01')).toEqual({ level: 'due', days: 0 })
  })

  it('is done when the step is finished, even past the date', () => {
    expect(dueUrgency('2026-03-01', true).level).toBe('done')
  })

  it('follows the server overdue flag when one is sent', () => {
    expect(dueUrgency('2026-03-09', false, true)).toEqual({ level: 'overdue', days: -1 })
    expect(dueUrgency('2026-03-09', false, false)).toEqual({ level: 'due', days: 0 })
    expect(dueUrgency('2026-03-10', false, true)).toEqual({ level: 'overdue', days: -1 })
    expect(dueStampShortText('2026-03-09', false, false)).toBe('Due today')
  })
})

describe('dueStampText', () => {
  it('shows only the date when it is far off', () => {
    expect(dueStampText('2026-05-01')).toBe('Due May 1, 2026')
    expect(dueStampText('2026-04-08')).toBe('Due Apr 8, 2026')
  })

  it('counts down inside 4 weeks', () => {
    expect(dueStampText('2026-04-07')).toBe('Due Apr 7, 2026 · 28 days left')
    expect(dueStampText('2026-03-15', { label: 'Letter' })).toBe('Letter due Mar 15, 2026 · 5 days left')
    expect(dueStampText('2026-03-11')).toBe('Due Mar 11, 2026 · 1 day left')
    expect(dueStampText('2026-03-10')).toBe('Due Mar 10, 2026 · today')
  })

  it('says how late an overdue date is when the server says it is overdue', () => {
    expect(dueStampText('2026-03-07', { isOverdue: true })).toBe('Overdue by 3 days · Mar 7, 2026')
    expect(dueStampText('2026-03-09', { label: 'Packet', isOverdue: true })).toBe('Packet overdue by 1 day · Mar 9, 2026')
    expect(dueStampText('2026-03-07')).toBe('Due Mar 7, 2026 · today')
  })

  it('shows a finished step as done', () => {
    expect(dueStampText('2026-03-01', { isDone: true })).toBe('Done · was due Mar 1, 2026')
  })

  it('marks an extension', () => {
    expect(dueStampText('2026-05-01', { label: 'Letter', isExtended: true })).toBe('Letter due May 1, 2026 (extended)')
  })

  it('is empty without a date', () => {
    expect(dueStampText('')).toBe('')
  })
})

describe('dueStampShortText', () => {
  it('is empty without a usable date', () => {
    expect(dueStampShortText(null)).toBe('')
  })

  it('says only done once the work is in', () => {
    expect(dueStampShortText('2021-05-09', true)).toBe('Done')
  })

  it('shows the date when it is far off', () => {
    expect(dueStampShortText('2026-05-01')).toBe('May 1, 2026')
  })

  it('counts days left, today, and days overdue', () => {
    expect(dueStampShortText('2026-03-15')).toBe('5 days left')
    expect(dueStampShortText('2026-03-11')).toBe('1 day left')
    expect(dueStampShortText('2026-03-10')).toBe('Due today')
    expect(dueStampShortText('2026-03-07', false, true)).toBe('3 days overdue')
    expect(dueStampShortText('2026-03-07')).toBe('Due today')
  })
})
