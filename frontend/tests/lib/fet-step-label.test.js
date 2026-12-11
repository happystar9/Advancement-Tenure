import { describe, expect, it } from 'vitest'
import fetStepLabel from '../../src/lib/table/fet-step-label.js'

describe('fetStepLabel', () => {
  it('shows the column wording of the current step', () => {
    const items = [
      { label: 'Responses', currentLabel: 'Responses', isCurrent: false },
      { label: 'A&T committee', currentLabel: 'Sent to A&T', isCurrent: true },
    ]

    expect(fetStepLabel(items, 'A&T committee')).toBe('Sent to A&T')
  })

  it('falls back to the step label when there is no column wording', () => {
    expect(fetStepLabel([{ label: 'Provost', isCurrent: true }])).toBe('Provost')
  })

  it('uses the row step once nothing is current', () => {
    expect(fetStepLabel([{ label: 'Board', isCurrent: false }], 'Ended early')).toBe('Ended early')
    expect(fetStepLabel(undefined, '')).toBe('Complete')
  })
})
