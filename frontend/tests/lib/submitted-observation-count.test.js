import { describe, expect, it } from 'vitest'
import submittedObservationCount from '../../src/lib/fet-forms/observation/submitted-observation-count.js'

describe('submittedObservationCount', () => {
  it('counts only submitted observations from the observations response', () => {
    const response = { observations: [{ status: 'draft' }, { status: 'submitted' }, { status: 'submitted' }] }

    expect(submittedObservationCount(response)).toBe(2)
  })

  it('counts a plain list too', () => {
    expect(submittedObservationCount([{ status: 'submitted' }, { status: 'draft' }])).toBe(1)
  })

  it('is zero when every observation is a draft', () => {
    expect(submittedObservationCount({ observations: [{ status: 'draft' }] })).toBe(0)
  })

  it('is zero without observations', () => {
    expect(submittedObservationCount(undefined)).toBe(0)
    expect(submittedObservationCount({})).toBe(0)
  })
})
