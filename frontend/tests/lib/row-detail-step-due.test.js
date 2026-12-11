import { describe, expect, it } from 'vitest'
import { isStepDueOverdue, stepDueDate } from '../../src/lib/row-detail/row-detail-steps.js'

describe('isStepDueOverdue', () => {
  const row = {
    due: '2026-12-04',
    isDueOverdue: false,
    fetDeadlines: { letterDue: '2026-10-09', packetDue: null },
    fetDeadlineOverdue: { letterDue: true, packetDue: false },
  }

  it('reads the flag for the step deadline it shows', () => {
    expect(stepDueDate(row, 'letter')).toBe('2026-10-09')
    expect(isStepDueOverdue(row, 'letter')).toBe(true)
  })

  it('falls back to the row due date and its flag', () => {
    expect(stepDueDate(row, 'packet')).toBe('2026-12-04')
    expect(isStepDueOverdue(row, 'packet')).toBe(false)
    expect(isStepDueOverdue({ ...row, isDueOverdue: true }, 'packet')).toBe(true)
  })
})
