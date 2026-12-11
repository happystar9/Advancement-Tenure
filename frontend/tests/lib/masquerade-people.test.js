import { describe, expect, it } from 'vitest'
import {
  fetBadge,
  groupPeople,
  isSectionOpen,
  masqueradePeople,
  searchPeople,
  visiblePeople,
} from '../../src/lib/masquerade/masquerade-people.js'
import { withRecent } from '../../src/hooks/masquerade/use-recent-masquerades.js'

const PEOPLE = [
  { kind: 'faculty', id: 1, firstName: 'Priya', lastName: 'Naidoo', roleName: 'fet_lead', division: 'Science', department: 'Biology' },
  { kind: 'faculty', id: 2, firstName: 'Priyanka', lastName: 'Shah', roleName: 'faculty_member', division: 'Arts', department: 'Music' },
  { kind: 'faculty', id: 6, firstName: 'Zed', lastName: 'Cole', roleName: 'department_chair', division: 'Science', department: 'Biology' },
  { kind: 'faculty', id: 7, firstName: 'Dee', lastName: 'Ward', roleName: 'division_dean', division: 'Science', department: 'Biology' },
  { kind: 'faculty', id: 3, firstName: 'Ana', lastName: 'Priyadi', roleName: 'department_chair', division: '' },
  { kind: 'staff', id: 4, firstName: 'Sam', lastName: 'Lee', roleName: 'provost' },
  { kind: 'staff', id: 5, firstName: 'Bo', lastName: 'Trustee', roleName: 'board_of_trustees' },
]

const TEAMS = [
  { roster: [{ id: 1 }, { id: 2 }] },
  { roster: [{ id: 1 }] },
  { roster: [{ id: 2 }], isFetForward: true, fetForwardChangedAt: '2020-10-01T00:00:00Z' },
  { roster: [{ id: 2 }], isAaCleared: false },
]

describe('masqueradePeople', () => {
  const entries = masqueradePeople(PEOPLE, TEAMS)

  it('counts only the FETs their sidebar lists, and includes the Board of Trustees', () => {
    const byName = Object.fromEntries(entries.map((entry) => [entry.label, entry]))

    expect(byName['Priya Naidoo'].fetCount).toBe(2)
    expect(byName['Priyanka Shah'].fetCount).toBe(1)
    expect(byName['Ana Priyadi'].fetCount).toBe(0)
    expect(byName['Sam Lee'].fetCount).toBeNull()
    expect(byName['Bo Trustee'].staffId).toBe(5)
    expect(byName['Bo Trustee'].roleLabel).not.toBe('')
  })

  it('opens FET members as faculty and names other roles', () => {
    const lead = entries.find((entry) => entry.facultyId === 1)
    const staff = entries.find((entry) => entry.staffId === 4)

    expect(lead.roleName).toBe('faculty_member')
    expect(lead.roleLabel).toBe('')
    expect(staff.facultyId).toBeNull()
    expect(staff.roleLabel).not.toBe('')
  })

  it('shows someone who is faculty and on A&T once, with both roles and both records', () => {
    const merged = masqueradePeople([{
      kind: 'faculty',
      id: 21,
      facultyId: 21,
      staffId: 9,
      firstName: 'Danielle',
      lastName: 'Larsen',
      roleName: 'faculty_member',
      roleNames: ['faculty_member', 'fet_member', 'atc'],
      division: 'Social and Behavioral Sciences',
      department: 'Education and Family Studies',
    }], TEAMS)

    expect(merged).toHaveLength(1)
    expect(merged[0].facultyId).toBe(21)
    expect(merged[0].staffId).toBe(9)
    expect(merged[0].roleName).toBe('faculty_member')
    expect(merged[0].roleNames).toEqual(['faculty_member', 'fet_member', 'atc'])
    expect(merged[0].roleLabel).toBe('A&T')
    expect(searchPeople(merged, 'a&t')).toHaveLength(1)
  })

  it('ranks names that start with the search first', () => {
    const names = searchPeople(entries, 'priya').map((entry) => entry.label)

    expect(names).toEqual(['Priya Naidoo', 'Priyanka Shah', 'Ana Priyadi'])
  })

  it('groups divisions first, then faculty without one, then Administration', () => {
    expect(groupPeople(entries).map((group) => group.label)).toEqual(['Arts', 'Science', 'Other faculty', 'Administration'])
  })

  it('puts deans at the top of a division and chairs first in their department', () => {
    const science = groupPeople(entries).find((group) => group.label === 'Science')

    expect(science.people.map((entry) => entry.label)).toEqual(['Dee Ward'])
    expect(science.sections.map((section) => section.label)).toEqual(['Biology'])
    expect(science.sections[0].people.map((entry) => entry.label)).toEqual(['Zed Cole', 'Priya Naidoo'])
  })

  it('opens divisions and closes departments until toggled', () => {
    const groups = groupPeople(entries)
    const science = groups.find((group) => group.label === 'Science')
    const biology = science.sections[0]

    expect(isSectionOpen(science.key, new Set())).toBe(true)
    expect(isSectionOpen(biology.key, new Set())).toBe(false)
    expect(visiblePeople(groups, new Set()).map((entry) => entry.label)).not.toContain('Zed Cole')
    expect(visiblePeople(groups, new Set([biology.key])).map((entry) => entry.label)).toContain('Zed Cole')
    expect(visiblePeople(groups, new Set([science.key])).map((entry) => entry.label)).not.toContain('Dee Ward')
  })
})

describe('masquerade badges and chips', () => {
  it('labels FET counts', () => {
    expect(fetBadge(0)).toEqual({ label: 'Not on a FET', isOnFet: false })
    expect(fetBadge(1).label).toBe('On 1 FET')
    expect(fetBadge(3).label).toBe('On 3 FETs')
    expect(fetBadge(null)).toBeNull()
  })

  it('keeps the two newest recent people without repeats', () => {
    const start = ['a', 'b'].map((key) => ({ key, label: key }))
    const next = withRecent(start, { key: 'b', label: 'b', roleName: 'faculty_member', facultyId: 7 })

    expect(next.map((item) => item.key)).toEqual(['b', 'a'])
    expect(withRecent(next, { key: 'e', label: 'e' }).map((item) => item.key)).toEqual(['e', 'b'])
  })
})
