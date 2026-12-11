import { describe, expect, it } from 'vitest'
import initialsFor from '../../src/lib/initials.js'

describe('initialsFor', () => {
  it('uses the first and last name', () => {
    expect(initialsFor('Hannah Lee Moore')).toBe('HM')
    expect(initialsFor('Priya van Naidoo')).toBe('PN')
  })

  it('handles one name and blanks', () => {
    expect(initialsFor('dana')).toBe('D')
    expect(initialsFor('  ')).toBe('')
    expect(initialsFor('')).toBe('')
    expect(initialsFor(null)).toBe('')
  })
})
