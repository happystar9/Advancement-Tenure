import { describe, expect, it } from 'vitest'
import nextDossierDue from '../../src/lib/landing/dossier-due-date.js'

const TENURE_REVIEWS = [{ type: 'tenure', isCurrent: true }]

describe('nextDossierDue', () => {
  it('uses the open review due date and its server overdue flag', () => {
    const dossier = { reviews: TENURE_REVIEWS, walk: { editDue: '2026-09-04', isEditOverdue: true } }

    expect(nextDossierDue({}, dossier)).toEqual({ label: 'Tenure review', date: '2026-09-04', isOverdue: true })
  })

  it('falls back to the scheduled due date', () => {
    const person = { scheduledDossierDue: { label: 'Interim review', date: '2027-01-15' } }

    expect(nextDossierDue(person, {})).toEqual({ label: 'Interim review', date: '2027-01-15', isOverdue: false })
  })

  it('is empty without any due date', () => {
    expect(nextDossierDue(null, null)).toEqual({ label: '', date: '', isOverdue: false })
  })
})
