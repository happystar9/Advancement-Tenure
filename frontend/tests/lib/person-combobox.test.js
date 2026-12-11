import { describe, expect, it } from 'vitest'
import { groupOptions, matchesPerson } from '../../src/lib/person-combobox/option-groups.js'

const PEOPLE = [
  { id: 1, name: 'Ada Dean', division: 'Science', department: '' },
  { id: 2, name: 'Ben Bio', division: 'Science', department: 'Biology' },
  { id: 3, name: 'Cal Bio', division: 'Science', department: 'Biology' },
  { id: 4, name: 'Dee Chem', division: 'Science', department: 'Chemistry' },
  { id: 5, name: 'Eve Art', division: 'Arts', department: 'Music', roleLabel: 'Department Chair' },
]

function division(person) {
  return person.division
}

function department(person) {
  return person.department
}

describe('groupOptions', () => {
  it('puts everyone in one unlabeled group without a groupFor', () => {
    const groups = groupOptions(PEOPLE)

    expect(groups).toHaveLength(1)
    expect(groups[0].label).toBe('')
    expect(groups[0].people.map((person) => person.id)).toEqual([1, 2, 3, 4, 5])
  })

  it('splits runs of the same group label', () => {
    const groups = groupOptions(PEOPLE, division)

    expect(groups.map((group) => group.label)).toEqual(['Science', 'Arts'])
    expect(groups[0].sections).toEqual([])
  })

  it('nests departments as sections and keeps people with no department at the top', () => {
    const [science, arts] = groupOptions(PEOPLE, division, department)

    expect(science.people.map((person) => person.id)).toEqual([1])
    expect(science.sections.map((section) => section.label)).toEqual(['Biology', 'Chemistry'])
    expect(science.sections[0].people.map((person) => person.id)).toEqual([2, 3])
    expect(arts.sections[0].people.map((person) => person.id)).toEqual([5])
  })

  it('leaves people with no group label flat, even with a department', () => {
    const [group] = groupOptions([{ id: 6, name: 'Fay', division: '', department: 'Biology' }], division, department)

    expect(group.label).toBe('')
    expect(group.people.map((person) => person.id)).toEqual([6])
    expect(group.sections).toEqual([])
  })

  it('gives every group and section a unique key', () => {
    const groups = groupOptions(PEOPLE, division, department)
    const keys = groups.flatMap((group) => [group.key, ...group.sections.map((section) => section.key)])

    expect(new Set(keys).size).toBe(keys.length)
  })
})

describe('matchesPerson', () => {
  it('matches everyone on an empty query', () => {
    expect(matchesPerson(PEOPLE[0], '  ')).toBe(true)
  })

  it('matches name, department, division, and role label without case', () => {
    expect(matchesPerson(PEOPLE[1], 'bio')).toBe(true)
    expect(matchesPerson(PEOPLE[4], 'arts')).toBe(true)
    expect(matchesPerson(PEOPLE[4], 'chair')).toBe(true)
    expect(matchesPerson(PEOPLE[0], 'music')).toBe(false)
  })
})
