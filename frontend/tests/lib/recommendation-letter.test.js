import { describe, expect, it } from 'vitest'
import { toLetterView } from '../../src/lib/fet-forms/letter/recommendation-letter.js'

describe('toLetterView', () => {
  it('lets the viewer write the letter only when the backend allows it', () => {
    expect(toLetterView({ canWriteLetter: true }).canWrite).toBe(true)
    expect(toLetterView({ canWriteLetter: false }).canWrite).toBe(false)
    expect(toLetterView(null).canWrite).toBe(false)
  })
})
