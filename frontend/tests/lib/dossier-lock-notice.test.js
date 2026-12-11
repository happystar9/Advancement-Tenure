import { describe, expect, it } from 'vitest'
import dossierLockNotice from '../../src/lib/landing/dossier-lock-notice.js'

describe('dossierLockNotice', () => {
  it('warns that uploads are locked while Academic Affairs reviews the dossier', () => {
    const notice = dossierLockNotice({ needsAaReview: true, aaStatus: 'pending' })

    expect(notice).toBe('Uploads are locked while Academic Affairs reviews your dossier.')
  })

  it('warns that uploads are locked once the dossier is approved', () => {
    const notice = dossierLockNotice({ needsAaReview: true, aaStatus: 'approved' })

    expect(notice).toBe('Academic Affairs approved your dossier. Uploads are locked during this review.')
  })

  it('asks for changes by the due date when the dossier is returned', () => {
    const notice = dossierLockNotice({ needsAaReview: true, aaStatus: 'returned', editDue: '2026-12-07' })

    expect(notice).toBe(
      'Academic Affairs returned your dossier. Please make the changes and send it back by Dec 7, 2026.',
    )
  })

  it('leaves out the date when a returned dossier has none', () => {
    const notice = dossierLockNotice({ needsAaReview: true, aaStatus: 'returned', editDue: '' })

    expect(notice).toBe('Academic Affairs returned your dossier. Please make the changes and send it back.')
  })

  it('shows nothing when the dossier has not been sent to Academic Affairs', () => {
    expect(dossierLockNotice({ needsAaReview: true, aaStatus: null })).toBe('')
  })

  it('shows nothing when the review does not go through Academic Affairs', () => {
    expect(dossierLockNotice({ needsAaReview: false, aaStatus: 'pending' })).toBe('')
  })

  it('shows nothing with no dossier', () => {
    expect(dossierLockNotice()).toBe('')
  })
})
