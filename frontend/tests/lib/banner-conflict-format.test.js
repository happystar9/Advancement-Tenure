import { describe, expect, it } from 'vitest'
import { splitConflicts } from '../../src/lib/admin/banner-conflicts/banner-conflict-format.js'

describe('splitConflicts', () => {
  it('puts departed and returned people in their own group', () => {
    const conflicts = [
      { id: 1, kind: 'field' },
      { id: 2, kind: 'new_person' },
      { id: 3, kind: 'departed' },
      { id: 4, kind: 'returned' },
      { id: 5, kind: 'email_collision' },
    ]

    const { changes, people, departures } = splitConflicts(conflicts)

    expect(changes.map((conflict) => conflict.id)).toEqual([1])
    expect(people.map((conflict) => conflict.id)).toEqual([2, 5])
    expect(departures.map((conflict) => conflict.id)).toEqual([3, 4])
  })
})
