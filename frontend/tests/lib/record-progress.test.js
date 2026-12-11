import { describe, expect, it } from 'vitest'
import { recordingLabel, recordPercent } from '../../src/lib/packets/record-progress.js'

describe('recordPercent', () => {
  it('fills as packets finish', () => {
    expect(recordPercent(0, 4)).toBe(0)
    expect(recordPercent(1, 4)).toBe(25)
    expect(recordPercent(4, 4)).toBe(100)
  })

  it('stays between 0 and 100', () => {
    expect(recordPercent(-1, 4)).toBe(0)
    expect(recordPercent(9, 4)).toBe(100)
    expect(recordPercent(0, 0)).toBe(0)
  })
})

describe('recordingLabel', () => {
  it('counts the packet being recorded now', () => {
    expect(recordingLabel(0, 10)).toBe('Recording 1 of 10...')
    expect(recordingLabel(2, 10)).toBe('Recording 3 of 10...')
  })

  it('never counts past the total', () => {
    expect(recordingLabel(10, 10)).toBe('Recording 10 of 10...')
  })

  it('skips the count for a single packet', () => {
    expect(recordingLabel(0, 1)).toBe('Recording...')
  })
})
