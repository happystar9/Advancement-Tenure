import { describe, expect, it } from 'vitest'
import { listTeamChanges } from '../../src/lib/fet-create/fet-team-changes.js'
import { observerName, withRemovedLabel } from '../../src/lib/fet-forms/shared/form-review-helpers.js'

describe('removed FET members', () => {
  it('labels work from a member taken off the team', () => {
    expect(withRemovedLabel('Jane Doe', true)).toBe('Jane Doe (removed from team)')
    expect(withRemovedLabel('Jane Doe', false)).toBe('Jane Doe')
  })

  it('names a removed observer from the observation when they are no longer on the roster', () => {
    const observation = { observerFacultyId: 9, observerName: 'Jane Doe', isObserverRemoved: true }

    expect(observerName(observation, [{ id: 2, name: 'Lead Person' }])).toBe('Jane Doe (removed from team)')
  })

  it('lists who is being removed when an edit takes a member off', () => {
    const existingTeam = {
      reviewType: 'tenure', due: '2026-12-01',
      roster: [{ id: 2, name: 'Lead Person', role: 'Lead' }, { id: 5, name: 'Jane Doe', role: 'Member' }, { id: 6, name: 'Sam Roe', role: 'Member' }],
    }
    const draft = { reviewType: 'tenure', dueDate: '2026-12-01', leadId: '2', memberIds: ['2', '5'] }
    const removed = listTeamChanges({ existingTeam, draft, pool: [] }).find((change) => change.id === 'removed')

    expect(removed.to).toBe('Sam Roe')
  })
})
