import { describe, expect, it } from 'vitest'
import isTeamPacketClosed from '../../src/lib/fet-forms/shared/packet-closed.js'
import { canChangeLetterFiles, toLetterView } from '../../src/lib/fet-forms/letter/recommendation-letter.js'

describe('packet closed', () => {
  it('closes once the packet goes to A&T or the review is ended early', () => {
    expect(isTeamPacketClosed({ isFetForward: false, endedEarlyAt: null })).toBe(false)
    expect(isTeamPacketClosed({ isFetForward: true, endedEarlyAt: null })).toBe(true)
    expect(isTeamPacketClosed({ isFetForward: false, endedEarlyAt: '2026-11-19T18:00:00Z' })).toBe(true)
    expect(isTeamPacketClosed(null)).toBe(false)
  })

  it('locks letter files when the letter payload says the packet is closed', () => {
    const ended = toLetterView({ isPacketSubmitted: false, isPacketClosed: true })

    expect(ended.isPacketClosed).toBe(true)
    expect(canChangeLetterFiles(ended)).toBe(false)
    expect(canChangeLetterFiles(toLetterView({ isPacketClosed: false }))).toBe(true)
  })
})
