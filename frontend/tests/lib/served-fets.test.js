import { describe, expect, it } from 'vitest'
import {
  nextServedDue,
  nextServedItem,
  servedFetItems,
  servedTeams,
} from '../../src/lib/landing/served-fets.js'

const VIEWER = '10'

const DEADLINES = {
  observationDue: '2026-12-01',
  comprehensiveDue: '2027-01-15',
  letterDue: '2027-02-01',
  responseDue: '2027-02-15',
  packetDue: '2027-03-01',
}

function team(reviewId, role, extra = {}) {
  return {
    reviewId,
    faculty: `Person ${reviewId}`,
    reviewTypeLabel: 'Tenure',
    roster: role ? [{ id: VIEWER, role }] : [{ id: '99', role: 'Lead' }],
    deadlines: DEADLINES,
    ...extra,
  }
}

describe('servedTeams', () => {
  it('keeps only cleared teams the viewer is on', () => {
    const teams = [team(1, 'Lead'), team(2, null), team(3, 'Member', { isAaCleared: false }), team(4, 'Member')]

    expect(servedTeams(teams, VIEWER).map((item) => item.reviewId)).toEqual([1, 4])
  })
})

describe('servedFetItems', () => {
  it('builds one item per team, earliest due first and undated last', () => {
    const dues = { 1: '2027-02-01', 2: '', 3: '2026-12-01' }
    const teams = [team(1, 'Lead'), team(2, 'Member'), team(3, 'Member')]
    const items = servedFetItems(teams, VIEWER, (item) => dues[item.reviewId])

    expect(items.map((item) => item.reviewId)).toEqual(['3', '1', '2'])
    expect(items[1]).toMatchObject({ roleName: 'fet_lead', roleLabel: 'Lead', initials: 'P1', dueDate: '2027-02-01' })
    expect(items[0].roleName).toBe('fet_member')
    expect(nextServedDue(items)).toBe('2026-12-01')
  })

  it('carries the server overdue flag for each due date', () => {
    const teams = [team(1, 'Lead'), team(3, 'Member')]
    const dues = { 1: '2027-02-01', 3: '2026-12-01' }
    const items = servedFetItems(teams, VIEWER, (item) => dues[item.reviewId], (item) => item.reviewId === 3)

    expect(items.map((item) => item.isDueOverdue)).toEqual([true, false])
    expect(nextServedItem(items).isDueOverdue).toBe(true)
    expect(nextServedItem([])).toBe(null)
  })

  it('has no next due date when nothing is open', () => {
    expect(nextServedDue(servedFetItems([team(1, 'Lead')], VIEWER))).toBe('')
    expect(nextServedDue([])).toBe('')
  })
})
