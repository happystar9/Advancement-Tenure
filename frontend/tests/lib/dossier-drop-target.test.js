import { afterEach, describe, expect, it, vi } from 'vitest'
import {
  STALE_DRAG_MS,
  claimDropEvent,
  clearActiveDropKey,
  getActiveDropKey,
  isLeavingWindow,
  setActiveDropKey,
  subscribeDropTarget,
} from '../../src/lib/dossier/explorer/dossier-drop-target.js'
import { headingSummary } from '../../src/lib/dossier/explorer/dossier-tree-nest.js'

afterEach(() => {
  clearActiveDropKey()
  vi.useRealTimers()
})

describe('active drop key', () => {
  it('keeps only one folder highlighted at a time', () => {
    setActiveDropKey('letter')
    setActiveDropKey('syllabi')

    expect(getActiveDropKey()).toBe('syllabi')
  })

  it('tells subscribers only when the key changes', () => {
    const listener = vi.fn()
    const unsubscribe = subscribeDropTarget(listener)

    setActiveDropKey('letter')
    setActiveDropKey('letter')
    clearActiveDropKey()
    unsubscribe()

    expect(listener).toHaveBeenCalledTimes(2)
  })

  it('clears a highlight left over from a cancelled drag', () => {
    vi.useFakeTimers()
    setActiveDropKey('letter')

    vi.advanceTimersByTime(STALE_DRAG_MS - 1)
    expect(getActiveDropKey()).toBe('letter')

    vi.advanceTimersByTime(1)
    expect(getActiveDropKey()).toBeNull()
  })

  it('keeps the highlight while dragover keeps arriving', () => {
    vi.useFakeTimers()
    setActiveDropKey('letter')

    vi.advanceTimersByTime(STALE_DRAG_MS - 100)
    setActiveDropKey('letter')
    vi.advanceTimersByTime(STALE_DRAG_MS - 100)

    expect(getActiveDropKey()).toBe('letter')
  })

  it('clears the highlight when the window sees a dragover no folder claimed', () => {
    const unsubscribe = subscribeDropTarget(() => {})
    setActiveDropKey('letter')

    window.dispatchEvent(new Event('dragover'))
    unsubscribe()

    expect(getActiveDropKey()).toBeNull()
  })
})

describe('claimDropEvent', () => {
  it('lets only the innermost folder claim a dragover', () => {
    const event = {}

    expect(claimDropEvent(event)).toBe(true)
    expect(claimDropEvent(event)).toBe(false)
  })
})

describe('isLeavingWindow', () => {
  it('is true when the pointer leaves the viewport with nothing to enter', () => {
    expect(isLeavingWindow({ relatedTarget: null, clientX: 0, clientY: 300 }, 1000, 800)).toBe(true)
    expect(isLeavingWindow({ relatedTarget: null, clientX: 500, clientY: 800 }, 1000, 800)).toBe(true)
  })

  it('is false while the pointer moves between elements on the page', () => {
    expect(isLeavingWindow({ relatedTarget: {}, clientX: 0, clientY: 0 }, 1000, 800)).toBe(false)
    expect(isLeavingWindow({ relatedTarget: null, clientX: 500, clientY: 300 }, 1000, 800)).toBe(false)
  })
})

describe('headingSummary', () => {
  it('keeps the folder description while nothing is uploading', () => {
    expect(headingSummary({ isUploading: false, uploadCount: 0, fallback: 'Add your CV' })).toBe('Add your CV')
  })

  it('shows upload progress after a drop', () => {
    expect(headingSummary({ isUploading: true, uploadCount: 2, fallback: 'Add your CV' })).toBe('Uploading 2 files...')
  })
})
