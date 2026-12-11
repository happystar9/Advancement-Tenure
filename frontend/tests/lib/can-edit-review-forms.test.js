import { describe, expect, it } from 'vitest'
import { reviewRoleForTeam } from '../../src/lib/fet-forms/shared/can-edit-review-forms.js'

const NON_FET_ROLES = ['faculty_member', 'department_chair', 'dean', 'admin']

const TEAM = {
  roster: [
    { id: 10, role: 'Lead' },
    { id: 11, role: 'Member' },
    { id: 12, role: 'Observer' },
  ],
}

describe('reviewRoleForTeam', () => {
  it('gives the lead the fet_lead role', () => {
    expect(reviewRoleForTeam('fet_member', TEAM, '10')).toBe('fet_lead')
  })

  it('gives a roster member the fet_member role', () => {
    expect(reviewRoleForTeam('fet_lead', TEAM, 11)).toBe('fet_member')
  })

  it('gives no role to a FET user who is not on this team', () => {
    expect(reviewRoleForTeam('fet_member', TEAM, 99)).toBeNull()
    expect(reviewRoleForTeam('fet_lead', TEAM, 99)).toBeNull()
  })

  it('gives no role when the team or roster is missing', () => {
    expect(reviewRoleForTeam('fet_member', null, 10)).toBeNull()
    expect(reviewRoleForTeam('fet_member', {}, 10)).toBeNull()
  })

  it('gives no role to an unknown roster role', () => {
    expect(reviewRoleForTeam('fet_member', TEAM, 12)).toBeNull()
  })

  it('passes non-FET roles through unchanged', () => {
    for (const role of NON_FET_ROLES) {
      expect(reviewRoleForTeam(role, TEAM, 99)).toBe(role)
    }
  })
})
