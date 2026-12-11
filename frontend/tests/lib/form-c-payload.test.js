import { describe, expect, it } from 'vitest'
import {
  emptyFormCPayload,
  formCMissingFields,
  formCSubmitError,
  normalizeFormCPayload,
} from '../../src/lib/fet-forms/forms/form-c-payload.js'

function completeForm(formType) {
  const form = emptyFormCPayload({ formType, facultyName: 'Pat Doe' })

  return {
    ...form,
    courseObserved: 'BIO 1010',
    criteria: form.criteria.map(() => ({ moments: 'Clear examples', comments: '', rating: '3' })),
    strengths: 'Engaging',
    questions: 'None',
    suggestions: 'More breaks',
  }
}

describe('emptyFormCPayload', () => {
  it('builds the right number of criteria for each form', () => {
    expect(emptyFormCPayload({ formType: 'c1' }).criteria).toHaveLength(4)
    expect(emptyFormCPayload({ formType: 'c2' }).criteria).toHaveLength(8)
    expect(emptyFormCPayload({ formType: 'c3' }).criteria).toHaveLength(5)
  })

  it('falls back to C1 for an unknown form type', () => {
    expect(emptyFormCPayload({ formType: 'z9' }).formType).toBe('c1')
  })
})

describe('formCSubmitError', () => {
  it('allows a complete form', () => {
    for (const formType of ['c1', 'c2', 'c3']) {
      expect(formCSubmitError(completeForm(formType))).toBeNull()
    }
  })

  it('blocks a form with no course observed', () => {
    const error = formCSubmitError({ ...completeForm('c1'), courseObserved: '   ' })

    expect(error).toBe('Course observed is required to submit')
  })

  it('blocks a form with one missing rating or piece of evidence', () => {
    const form = completeForm('c3')
    form.criteria[2] = { ...form.criteria[2], rating: '', moments: '' }

    expect(formCSubmitError(form)).toBe([
      'All ratings are required to submit',
      'Evidence is required for every criterion to submit',
    ].join('\n'))
  })

  it('requires strengths, questions, and suggestions on C1 and C3 only', () => {
    const blankPrompts = { strengths: '', questions: '', suggestions: '' }

    expect(formCSubmitError({ ...completeForm('c1'), ...blankPrompts }))
      .toBe('Strengths, questions, and suggestions are required to submit')
    expect(formCSubmitError({ ...completeForm('c3'), ...blankPrompts })).not.toBeNull()
    expect(formCSubmitError({ ...completeForm('c2'), ...blankPrompts })).toBeNull()
  })
})

describe('formCMissingFields', () => {
  it('lists each missing field with the criterion number', () => {
    const form = completeForm('c1')
    form.criteria[1] = { ...form.criteria[1], rating: '' }
    form.suggestions = ''

    const missing = formCMissingFields(form, [{ number: '1' }, { number: '2a' }])

    expect(missing).toEqual([
      { id: 'criterion-1', label: 'Rating 2a is required' },
      { id: 'prompt-suggestions', label: 'Suggestions field is required' },
    ])
  })

  it('lists nothing for a complete form', () => {
    expect(formCMissingFields(completeForm('c2'))).toEqual([])
  })
})

describe('normalizeFormCPayload', () => {
  it('keeps saved answers', () => {
    const saved = completeForm('c3')

    expect(normalizeFormCPayload(saved)).toEqual(saved)
  })

  it('returns an empty form for missing data', () => {
    const form = normalizeFormCPayload(null, { formType: 'c2', facultyName: 'Pat Doe' })

    expect(form.formType).toBe('c2')
    expect(form.facultyName).toBe('Pat Doe')
    expect(form.criteria).toHaveLength(8)
  })

  it('uses the review faculty name over an edited saved name', () => {
    const saved = { ...emptyFormCPayload({ formType: 'c1' }), facultyName: 'Typed Over' }

    expect(normalizeFormCPayload(saved, { facultyName: 'Pat Doe' }).facultyName).toBe('Pat Doe')
    expect(normalizeFormCPayload(saved).facultyName).toBe('Typed Over')
  })

  it('cleans up bad values without crashing', () => {
    const form = normalizeFormCPayload({
      formType: 'c1',
      courseObserved: 42,
      date: 'next tuesday',
      criteria: [{ rating: 4, moments: 'kept' }],
      strengths: null,
    })

    expect(form.courseObserved).toBe('')
    expect(form.date).toMatch(/^\d{4}-\d{2}-\d{2}$/)
    expect(form.criteria).toHaveLength(4)
    expect(form.criteria[0]).toEqual({ moments: 'kept', comments: '', rating: '' })
    expect(form.strengths).toBe('')
  })

  it('drops extra criteria beyond the form type', () => {
    const extra = Array.from({ length: 10 }, () => ({ rating: '2', moments: 'x', comments: '' }))

    expect(normalizeFormCPayload({ formType: 'c1', criteria: extra }).criteria).toHaveLength(4)
  })
})
