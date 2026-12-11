import { describe, expect, it } from 'vitest'
import countNeedingFet from '../../src/lib/table/count-needing-fet.js'

describe('countNeedingFet', () => {
  it('leaves out faculty waiting on an advancement opt-in', () => {
    const rows = [
      { id: 'a' },
      { id: 'b', isAwaitingOptIn: true },
      { id: 'c', isAwaitingOptIn: false },
    ]

    expect(countNeedingFet(rows)).toBe(2)
  })

  it('counts nothing without rows', () => {
    expect(countNeedingFet(undefined)).toBe(0)
  })
})
