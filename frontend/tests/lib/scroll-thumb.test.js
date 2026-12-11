import { describe, expect, it } from 'vitest'
import { MIN_THUMB_PX, scrollPerThumbPixel, thumbGeometry } from '../../src/lib/scroll-thumb.js'

describe('thumbGeometry', () => {
  it('sizes the thumb to the share of the list on screen and places it by scroll position', () => {
    expect(thumbGeometry({ scrollTop: 0, scrollHeight: 1000, clientHeight: 250 })).toEqual({ top: 0, height: 62.5, isScrollable: true })
    expect(thumbGeometry({ scrollTop: 750, scrollHeight: 1000, clientHeight: 250 }).top).toBe(187.5)
  })

  it('keeps a long list thumb big enough to grab', () => {
    expect(thumbGeometry({ scrollTop: 0, scrollHeight: 100000, clientHeight: 250 }).height).toBe(MIN_THUMB_PX)
  })

  it('shows no thumb when everything fits', () => {
    expect(thumbGeometry({ scrollTop: 0, scrollHeight: 250, clientHeight: 250 }).isScrollable).toBe(false)
  })
})

describe('scrollPerThumbPixel', () => {
  it('moves the list the same share as the thumb', () => {
    expect(scrollPerThumbPixel({ scrollHeight: 1000, clientHeight: 250 }, 62.5)).toBe(4)
  })
})
