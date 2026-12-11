import { describe, expect, it } from 'vitest'
import teamFormDue from '../../src/lib/fet-forms/team-form-due.js'

describe('teamFormDue', () => {
  it('uses the letter deadline and its server overdue flag', () => {
    const team = { deadlines: { letterDue: '2026-10-09' }, deadlineOverdue: { letterDue: true }, due: '2026-12-04' }

    expect(teamFormDue(team)).toEqual({ date: '2026-10-09', isOverdue: true })
  })

  it('falls back to the packet due date and its flag without a calendar', () => {
    expect(teamFormDue({ deadlines: {}, due: '2026-12-04', isDueOverdue: true })).toEqual({ date: '2026-12-04', isOverdue: true })
  })

  it('is empty without a team', () => {
    expect(teamFormDue(null)).toEqual({ date: '', isOverdue: false })
  })
})
