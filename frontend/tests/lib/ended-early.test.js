import { describe, expect, it } from 'vitest'
import { fetTeamActionsFor } from '../../src/lib/fet-progress/fet-team-actions.js'
import { finalDecision } from '../../src/lib/dossier/past-reviews/past-review-outcome.js'
import dueCountdown from '../../src/lib/table/due-countdown.js'

const noop = () => {}

function choiceLabels(row, openEndEarly) {
  const actions = fetTeamActionsFor('fet-progress', { openProgress: noop, openEdit: noop, openPacket: noop, openEndEarly })

  return actions.getRowChoices(row).map((choice) => choice.label)
}

describe('ending a review early', () => {
  it('offers End review early on current and forwarded teams when the admin can end reviews', () => {
    expect(choiceLabels({ isFetForward: false }, noop)).toEqual(['View FET progress', 'Edit FET team', 'End review early'])
    expect(choiceLabels({ isFetForward: true }, noop)).toEqual([
      'View Administrative progress', 'Download packet', 'End review early',
    ])
  })

  it('leaves the option out when no end action is given', () => {
    expect(choiceLabels({ isFetForward: false })).toEqual(['View FET progress', 'Edit FET team'])
  })

  it('shows the outcome the backend decided', () => {
    const decided = { label: 'Ended early by admin', isApproved: false, isEndedEarly: true }

    expect(finalDecision({ reviewType: 'tenure', finalDecision: decided })).toEqual(decided)
    expect(finalDecision(null)).toBeNull()
  })

  it('leaves overdue to the server flag, which is false for an ended review', () => {
    expect(dueCountdown('2020-01-01', false).isOverdue).toBe(false)
    expect(dueCountdown('2020-01-01', true).isOverdue).toBe(true)
  })
})
