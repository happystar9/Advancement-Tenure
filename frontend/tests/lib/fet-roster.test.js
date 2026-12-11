import { describe, expect, it } from 'vitest'
import fetRoster, { findLead, leadName } from '../../src/lib/table/fet-roster.js'

describe('fetRoster', () => {
  it('lists the lead first, then each member', () => {
    const row = { fetLead: 'Thomas Barnes', fetTeam: 'Ana Cruz, Lee Park' }

    expect(fetRoster(row)).toEqual([
      { name: 'Thomas Barnes', isLead: true },
      { name: 'Ana Cruz', isLead: false },
      { name: 'Lee Park', isLead: false },
    ])
  })

  it('lists members when there is no lead yet', () => {
    expect(fetRoster({ fetLead: '—', fetTeam: 'Ana Cruz' })).toEqual([
      { name: 'Ana Cruz', isLead: false },
    ])
  })

  it('lists only the lead when there are no members', () => {
    expect(fetRoster({ fetLead: 'Thomas Barnes', fetTeam: '—' })).toEqual([
      { name: 'Thomas Barnes', isLead: true },
    ])
  })

  it('is empty without a lead or members', () => {
    expect(fetRoster({ fetLead: '—', fetTeam: '—' })).toEqual([])
    expect(fetRoster({})).toEqual([])
  })
})

describe('findLead and leadName', () => {
  const team = {
    roster: [
      { id: 2, name: 'Ana Cruz', role: 'Member' },
      { id: 1, name: 'Thomas Barnes', role: 'Lead' },
    ],
  }

  it('finds the lead on a team roster', () => {
    expect(findLead(team)?.id).toBe(1)
    expect(leadName(team)).toBe('Thomas Barnes')
  })

  it('handles a team with no lead or no roster', () => {
    expect(findLead({ roster: [] })).toBeUndefined()
    expect(findLead(null)).toBeUndefined()
    expect(leadName(undefined)).toBe('')
  })
})
