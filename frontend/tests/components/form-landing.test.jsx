import { afterEach, describe, expect, it } from 'vitest'
import { cleanup, render, screen } from '@testing-library/react'
import FormLanding from '../../src/components/fet-forms/form-landing/form-landing.jsx'

const LEAD = { roleName: 'fet_lead', canWrite: true, canSubmit: true }
const MEMBER = { roleName: 'fet_member', canWrite: true, canSubmit: false }
const READER = { roleName: 'department_chair', canWrite: false, canSubmit: false }

const DRAFT = { id: 1, status: 'draft', source: 'form', acknowledgments: [] }
const SUBMITTED = { ...DRAFT, status: 'submitted' }

function onSubmitReview() {
}

function onModeChange() {
}

afterEach(() => {
  cleanup()
})

function renderAs(person, record) {
  render(
    <FormLanding
      kind="comprehensive"
      facultyName="Pat Doe"
      canWrite={person.canWrite}
      canSubmit={person.canSubmit}
      record={record}
      viewer={{ roleName: person.roleName, facultyId: 10 }}
      onSubmitReview={onSubmitReview}
      onModeChange={onModeChange}
    />,
  )
}

function submitButton() {
  return screen.queryByRole('button', { name: 'Submit review' })
}

function continueButton() {
  return screen.queryByRole('button', { name: 'Continue online' })
}

describe('comprehensive review landing', () => {
  it('lets the FET lead submit a draft', () => {
    renderAs(LEAD, DRAFT)

    expect(submitButton()).toBeTruthy()
    expect(continueButton()).toBeTruthy()
  })

  it('lets a FET member edit a draft but never submit it', () => {
    renderAs(MEMBER, DRAFT)

    expect(continueButton()).toBeTruthy()
    expect(submitButton()).toBeNull()
  })

  it('shows no edit or submit buttons when the backend allows neither', () => {
    renderAs(READER, DRAFT)

    expect(continueButton()).toBeNull()
    expect(submitButton()).toBeNull()
  })

  it('shows no edit or submit buttons once the review is submitted', () => {
    renderAs(LEAD, SUBMITTED)

    expect(continueButton()).toBeNull()
    expect(submitButton()).toBeNull()
  })

  it('offers no submit button before a draft exists', () => {
    renderAs(LEAD, null)

    expect(screen.getByRole('button', { name: 'Fill out online' })).toBeTruthy()
    expect(submitButton()).toBeNull()
  })
})
