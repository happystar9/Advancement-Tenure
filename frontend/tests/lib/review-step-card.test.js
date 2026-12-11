import { describe, expect, it } from 'vitest'
import { reviewStepCaption, reviewStepChecks, reviewStepDues } from '../../src/lib/landing/review-step-card.js'

describe('reviewStepDues', () => {
  it('turns a deadline into a due pill and keeps its done flag', () => {
    const step = { lines: [{ label: 'Due', date: '2027-01-22', isDeadline: true, isDone: true }] }

    expect(reviewStepDues(step)).toEqual([
      { label: '', date: '2027-01-22', isDone: true, isExtended: false, isOverdue: false },
    ])
  })

  it('keeps the server overdue flag', () => {
    const step = { lines: [{ label: 'Due', date: '2020-01-10', isDeadline: true, isDone: false, isOverdue: true }] }

    expect(reviewStepDues(step)[0].isOverdue).toBe(true)
  })

  it('keeps a start date and plain text as text', () => {
    const step = {
      lines: [{ label: 'A&T begins', date: '2027-03-01' }, { text: 'Required: 2/7' }, 'Note', { text: '' }],
    }

    expect(reviewStepDues(step)).toEqual(['A&T begins Mar 1, 2027', 'Required: 2/7', 'Note'])
  })

  it('handles a step without lines', () => {
    expect(reviewStepDues({})).toEqual([])
  })
})

describe('reviewStepChecks', () => {
  it('maps checklist items to card checks', () => {
    const step = { checklist: [{ id: 'mine', label: 'My response', isDone: true }, { id: 'letter', label: 'Letter' }] }

    expect(reviewStepChecks(step)).toEqual([
      { id: 'mine', label: 'My response', isChecked: true },
      { id: 'letter', label: 'Letter', isChecked: false },
    ])
  })
})

describe('reviewStepCaption', () => {
  it('hides the not started status', () => {
    expect(reviewStepCaption({ status: 'Not started' })).toBe('')
    expect(reviewStepCaption({ status: 'Letter sent' })).toBe('Letter sent')
    expect(reviewStepCaption({})).toBe('')
  })
})
