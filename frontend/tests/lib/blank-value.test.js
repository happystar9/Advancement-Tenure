import { describe, expect, it } from 'vitest'
import { isBlank, orFallback, orNotOnFile } from '../../src/lib/blank-value.js'

describe('isBlank', () => {
  it('treats empty values and the dash placeholder as blank', () => {
    expect(isBlank('')).toBe(true)
    expect(isBlank(null)).toBe(true)
    expect(isBlank('—')).toBe(true)
    expect(isBlank('Ana Cruz')).toBe(false)
  })
})

describe('orFallback', () => {
  it('returns trimmed text or the fallback', () => {
    expect(orFallback('  History ', 'None')).toBe('History')
    expect(orFallback(' — ', 'None')).toBe('None')
    expect(orFallback(undefined, 'None')).toBe('None')
    expect(orNotOnFile('')).toBe('Not on file')
  })
})
