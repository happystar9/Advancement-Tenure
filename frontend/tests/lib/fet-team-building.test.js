import { describe, expect, it } from 'vitest'
import { checkFetComposition } from '../../src/lib/fet-create/fet-composition.js'
import {
  EMPTY_SEATS,
  filledRequiredSeats,
  seatMemberIds,
  seatOptions,
  seatsFromRoster,
} from '../../src/lib/fet-create/fet-seats.js'

const CANDIDATE = { id: 1, division: 'Science', department: 'Biology' }

const POOL = [
  { id: 1, division: 'Science', department: 'Biology', tenured: true },
  { id: 2, division: 'Science', department: 'Biology', tenured: true },
  { id: 3, division: 'Science', department: 'Chemistry', tenured: false },
  { id: 4, division: 'Science', department: 'Physics', tenured: true, isAtcMember: true },
  { id: 5, division: 'Arts', department: 'Music', tenured: true },
  { id: 6, division: 'Business', department: 'Accounting', tenured: false },
]

function poolIds(options) {
  return options.map((member) => member.id)
}

function rulesThatFail(result) {
  return result.rules.filter((rule) => !rule.pass).map((rule) => rule.id)
}

describe('checkFetComposition', () => {
  const validTeam = [POOL[1], POOL[2], POOL[4]]

  it('passes a valid team', () => {
    const result = checkFetComposition({ members: validTeam, leadId: '2', candidateDivision: 'Science' })

    expect(result.isOk).toBe(true)
  })

  it('fails a team with fewer than three members', () => {
    const result = checkFetComposition({ members: [POOL[1], POOL[4]], leadId: 2, candidateDivision: 'Science' })

    expect(rulesThatFail(result)).toEqual(['min-three'])
  })

  it('lets an edit save a two-member team with a warning', () => {
    const result = checkFetComposition({ members: [POOL[1], POOL[4]], leadId: 2, candidateDivision: 'Science', isEditing: true })
    const warning = result.rules.find((rule) => rule.id === 'min-three')

    expect(result.isOk).toBe(true)
    expect(warning).toMatchObject({ pass: false, isWarning: true })
  })

  it('only warns about the division mix when editing', () => {
    const sameDivisionOnly = [POOL[1], POOL[2]]
    const result = checkFetComposition({ members: sameDivisionOnly, leadId: 2, candidateDivision: 'Science', isEditing: true })
    const outside = result.rules.find((rule) => rule.id === 'outside-division')

    expect(result.isOk).toBe(true)
    expect(outside).toMatchObject({ pass: false, isWarning: true })
  })

  it('still blocks a new team without a member from outside the division', () => {
    const result = checkFetComposition({ members: [POOL[1], POOL[2], POOL[3]], leadId: 2, candidateDivision: 'Science' })

    expect(result.isOk).toBe(false)
    expect(rulesThatFail(result)).toEqual(['outside-division'])
  })

  it('still needs two members when editing', () => {
    const result = checkFetComposition({ members: [POOL[1]], leadId: 2, candidateDivision: 'Science', isEditing: true })

    expect(result.isOk).toBe(false)
    expect(rulesThatFail(result)).toContain('min-two')
  })

  it('fails when the lead is not tenured', () => {
    const result = checkFetComposition({ members: validTeam, leadId: 3, candidateDivision: 'Science' })

    expect(rulesThatFail(result)).toEqual(['lead-tenured'])
  })

  it('fails when the lead is from another division', () => {
    const result = checkFetComposition({ members: validTeam, leadId: 5, candidateDivision: 'Science' })

    expect(rulesThatFail(result)).toEqual(['lead-tenured'])
  })

  it('fails when there is no lead or the lead is not on the team', () => {
    expect(checkFetComposition({ members: validTeam, leadId: '', candidateDivision: 'Science' }).isOk).toBe(false)
    expect(checkFetComposition({ members: validTeam, leadId: 4, candidateDivision: 'Science' }).isOk).toBe(false)
  })

  it('fails without a member from outside the division', () => {
    const members = [POOL[1], POOL[2], POOL[3]]
    const result = checkFetComposition({ members, leadId: 2, candidateDivision: 'Science' })

    expect(rulesThatFail(result)).toEqual(['outside-division'])
  })

  it('fails without a member from the same division', () => {
    const members = [POOL[4], POOL[5], { id: 7, division: 'Arts', tenured: true }]
    const result = checkFetComposition({ members, leadId: 7, candidateDivision: 'Science' })

    expect(rulesThatFail(result)).toEqual(['lead-tenured', 'same-division'])
  })

  it('fails every division rule when the candidate has no division', () => {
    const result = checkFetComposition({ members: validTeam, leadId: 2, candidateDivision: '' })

    expect(rulesThatFail(result)).toEqual(['lead-tenured', 'same-division', 'outside-division'])
  })
})

describe('seatOptions', () => {
  function options(seatKind, seats = EMPTY_SEATS, ownValue = '') {
    return poolIds(seatOptions({ pool: POOL, seats, candidate: CANDIDATE, seatKind, ownValue }))
  }

  it('never offers the candidate for their own team', () => {
    for (const kind of ['lead', 'division', 'outside', 'extra']) {
      expect(options(kind)).not.toContain(1)
    }
  })

  it('offers only tenured, same-division, non-ATC members as lead', () => {
    expect(options('lead')).toEqual([2])
  })

  it('offers only same-division members for the division seat', () => {
    expect(options('division').sort()).toEqual([2, 3, 4])
  })

  it('offers only other-division members for the outside seat', () => {
    expect(options('outside').sort()).toEqual([5, 6])
  })

  it('does not offer a member already in another seat', () => {
    const seats = { ...EMPTY_SEATS, leadId: '2', outsideId: '5' }

    expect(options('division', seats)).not.toContain(2)
    expect(options('extra', seats)).not.toContain(5)
  })

  it('still offers a seat\'s own member back to that seat', () => {
    const seats = { ...EMPTY_SEATS, leadId: '2' }

    expect(options('lead', seats, '2')).toEqual([2])
  })

  it('lists same-department members first', () => {
    expect(options('extra')[0]).toBe(2)
  })
})

describe('seatsFromRoster', () => {
  it('rebuilds seats from an existing team', () => {
    const roster = [
      { id: 5, role: 'Member', division: 'Arts' },
      { id: 2, role: 'Lead', division: 'Science' },
      { id: 3, role: 'Member', division: 'Science' },
      { id: 6, role: 'Member', division: 'Business' },
    ]

    expect(seatsFromRoster(roster, CANDIDATE)).toEqual({
      leadId: '2',
      divisionId: '3',
      outsideId: '5',
      extraIds: ['6'],
    })
  })

  it('returns empty seats for an empty roster', () => {
    expect(seatsFromRoster([], CANDIDATE)).toEqual(EMPTY_SEATS)
    expect(seatsFromRoster(null, CANDIDATE)).toEqual(EMPTY_SEATS)
  })
})

describe('seatMemberIds and filledRequiredSeats', () => {
  it('lists each member once', () => {
    const seats = { leadId: 2, divisionId: '3', outsideId: '', extraIds: ['3', 5] }

    expect(seatMemberIds(seats)).toEqual(['2', '3', '5'])
  })

  it('counts only the three required seats', () => {
    expect(filledRequiredSeats(EMPTY_SEATS)).toBe(0)
    expect(filledRequiredSeats({ leadId: '2', divisionId: '', outsideId: '5', extraIds: ['6'] })).toBe(2)
  })
})
