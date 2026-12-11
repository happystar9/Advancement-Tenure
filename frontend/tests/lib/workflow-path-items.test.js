import { describe, expect, it } from 'vitest'
import { markReached, toItem } from '../../src/lib/landing/workflow-path-items.js'

function items(steps, currentStepId) {
  return markReached(steps.map((step, index) => toItem(step, '', undefined, currentStepId, index)))
}

describe('workflow path items', () => {
  it('marks the current step and the arrows up to it', () => {
    const path = items([{ id: 'a', tone: 'done' }, { id: 'b' }, { id: 'c', tone: 'idle' }], 'b')

    expect(path.map((item) => item.isCurrent)).toEqual([false, true, false])
    expect(path.map((item) => item.isReached)).toEqual([true, true, false])
  })

  it('does not call a finished step current but keeps the path reached', () => {
    const path = items([{ id: 'a', tone: 'done' }, { id: 'b', tone: 'done' }], 'b')

    expect(path.map((item) => item.isCurrent)).toEqual([false, false])
    expect(path.map((item) => item.isReached)).toEqual([true, true])
    expect(path[1].tone).toBe('done')
  })
})
