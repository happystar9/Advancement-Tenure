import { describe, expect, it } from 'vitest'
import {
  emptyMine,
  hasDraftOverSubmitted,
  letterResponseFormCopy,
  letterResponseFormState,
  previousResponseLabel,
  previousResponsesHint,
  responseDueOverdue,
  toLetterResponsesView,
} from '../../src/lib/fet-forms/letter/letter-response.js'

describe('responseDueOverdue', () => {
  it('reads the overdue flag that belongs to the shown due date', () => {
    const responses = { dueAt: '2026-03-19', isDueOverdue: true }

    expect(responseDueOverdue({ dueDate: '2026-04-01', isDueOverdue: false, responses })).toBe(false)
    expect(responseDueOverdue({ responses })).toBe(true)
    expect(responseDueOverdue({ responses: {}, row: { due: '2026-03-01', isDueOverdue: true } })).toBe(true)
    expect(responseDueOverdue({ responses: {} })).toBe(false)
  })

  it('reads the flag from the payload', () => {
    expect(toLetterResponsesView({ isDueOverdue: true }).isDueOverdue).toBe(true)
    expect(toLetterResponsesView(null).isDueOverdue).toBe(false)
  })

  it('reads whether the response due date has passed from the payload', () => {
    expect(toLetterResponsesView({ isDuePassed: true }).isDuePassed).toBe(true)
    expect(toLetterResponsesView({}).isDuePassed).toBe(false)
    expect(toLetterResponsesView(null).isDuePassed).toBe(false)
  })
})

describe('letter response packet lock', () => {
  it('reads why responses are closed from the payload', () => {
    expect(toLetterResponsesView({ packetLockReason: 'ended' }).packetLockReason).toBe('ended')
    expect(toLetterResponsesView({}).packetLockReason).toBeNull()
    expect(toLetterResponsesView(null).packetLockReason).toBeNull()
  })

  it('tells the viewer why responses are closed', () => {
    expect(letterResponseFormCopy('office', 'Dean', 'packet').awaitingPlaceholder).toMatch(/packet has been submitted/)
    expect(letterResponseFormCopy('office', 'Dean', 'ended').awaitingPlaceholder).toMatch(/ended early/)
    expect(letterResponseFormCopy('office', 'Dean', null).awaitingPlaceholder).toMatch(/not in yet/)
  })
})

describe('letter response submit button', () => {
  const draftState = { canWrite: true, record: emptyMine(), isEditing: true, draft: 'I agree.' }

  it('can submit a response with text', () => {
    expect(letterResponseFormState(draftState).canSubmit).toBe(true)
  })

  it('cannot submit an empty response', () => {
    expect(letterResponseFormState({ ...draftState, draft: '  ' }).canSubmit).toBe(false)
  })

  it('cannot submit again while the response is saving', () => {
    expect(letterResponseFormState({ ...draftState, isSubmitting: true }).canSubmit).toBe(false)
  })
})

describe('letter response versions', () => {
  it('flags a new draft written over a submitted response', () => {
    const submitted = { hasSubmitted: true, mine: { id: 4, isSubmitted: true } }
    const draftOver = { hasSubmitted: true, mine: { id: 5, isSubmitted: false } }
    const firstDraft = { hasSubmitted: false, mine: { id: 5, isSubmitted: false } }

    expect(hasDraftOverSubmitted(submitted)).toBe(false)
    expect(hasDraftOverSubmitted(draftOver)).toBe(true)
    expect(hasDraftOverSubmitted(firstDraft)).toBe(false)
  })

  it('keeps hasSubmitted from the payload', () => {
    expect(toLetterResponsesView({ hasSubmitted: true }).hasSubmitted).toBe(true)
    expect(toLetterResponsesView(null).hasSubmitted).toBe(false)
  })

  it('labels previous responses by why they were replaced', () => {
    expect(previousResponseLabel({ isSubmitted: true, isEarlierLetter: true }, 'Dec 1'))
      .toBe('Submitted Dec 1 · to the earlier letter')
    expect(previousResponseLabel({ isSubmitted: true, isEarlierLetter: false }, 'Dec 1'))
      .toBe('Submitted Dec 1 · replaced by a newer version')
    expect(previousResponsesHint([{ isEarlierLetter: true }])).toBe('to the earlier version of the letter')
    expect(previousResponsesHint([{ isEarlierLetter: true }, { isEarlierLetter: false }])).toBe('earlier versions')
  })
})
