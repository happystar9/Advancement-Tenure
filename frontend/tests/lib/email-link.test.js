import { beforeEach, describe, expect, it } from 'vitest'
import { readEmailLink, safePath, savePendingLink, takePendingLink } from '../../src/lib/email-link/email-link.js'

describe('email links', () => {
  beforeEach(() => {
    sessionStorage.clear()
  })

  it('reads the role, review and destination', () => {
    const link = readEmailLink('?as=fet_lead&review=12&to=%2Fhome%3Fview%3Dletter')

    expect(link).toEqual({ roleName: 'fet_lead', reviewId: 12, path: '/home?view=letter' })
  })

  it('ignores a review id that is not a positive whole number', () => {
    expect(readEmailLink('?as=admin&review=abc&to=/home').reviewId).toBeNull()
    expect(readEmailLink('?as=admin&review=-3&to=/home').reviewId).toBeNull()
  })

  it('only opens paths inside the app', () => {
    expect(safePath('/home?view=dossiers')).toBe('/home?view=dossiers')
    expect(safePath('https://example.com')).toBe('/home')
    expect(safePath('//example.com')).toBe('/home')
    expect(safePath('/\\example.com')).toBe('/home')
    expect(safePath('/open?to=/home')).toBe('/home')
    expect(safePath('')).toBe('/home')
  })

  it('remembers an email link across sign-in, once', () => {
    savePendingLink('/open?as=admin&to=/home')

    expect(takePendingLink()).toBe('/open?as=admin&to=/home')
    expect(takePendingLink()).toBeNull()
  })

  it('never hands back a remembered path that is not an email link', () => {
    sessionStorage.setItem('snow-pending-link', 'https://example.com')

    expect(takePendingLink()).toBeNull()
  })
})
