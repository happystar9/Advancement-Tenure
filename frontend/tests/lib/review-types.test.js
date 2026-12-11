import { describe, expect, it } from 'vitest'
import {
  ADVANCEMENT_KEYS,
  ADVANCEMENT_TRACKS,
  FET_REVIEW_TYPES,
  FET_TYPE_LIST,
  REVIEW_LABELS,
  reviewTypeKey,
} from '../../src/lib/review-types.js'
import { defaultTrack, isAdvancementTrack, isFetTrack } from '../../src/lib/fet-create/fet-review-track.js'

describe('reviewTypeKey', () => {
  it('normalizes case, spaces, dashes, and ampersands', () => {
    expect(reviewTypeKey(' Advancement & Tenure ')).toBe('advancement_and_tenure')
    expect(reviewTypeKey('Advancement + Interim')).toBe('advancement_+_interim')
    expect(reviewTypeKey('advancement-tenure')).toBe('advancement_tenure')
    expect(reviewTypeKey(null)).toBe('')
  })
})

describe('review type sets', () => {
  it('keeps the FET type list in the order the table query sends it', () => {
    expect(FET_TYPE_LIST.join(',')).toBe('advancement,tenure,interim,advancement_+_tenure,advancement_+_interim')
  })

  it('counts "and" spellings as FET types but not bare underscore spellings', () => {
    expect(FET_REVIEW_TYPES.has('advancement_and_tenure')).toBe(true)
    expect(FET_REVIEW_TYPES.has('advancement_tenure')).toBe(false)
    expect(FET_REVIEW_TYPES.has('annual')).toBe(false)
  })

  it('treats every advancement track as an advancement key', () => {
    ADVANCEMENT_TRACKS.forEach((key) => expect(ADVANCEMENT_KEYS.has(key)).toBe(true))
    expect(ADVANCEMENT_KEYS.has('advancement_interim')).toBe(true)
  })

  it('labels each spelling of a combined review the same', () => {
    expect(REVIEW_LABELS['advancement_+_tenure']).toBe('Advancement + Tenure')
    expect(REVIEW_LABELS.advancement_and_tenure).toBe('Advancement + Tenure')
    expect(REVIEW_LABELS.advancement_interim).toBe('Advancement + Interim')
  })
})

describe('FET tracks', () => {
  it('maps a review type to its track label', () => {
    expect(isFetTrack('Advancement & Interim')).toBe(true)
    expect(isFetTrack('annual')).toBe(false)
    expect(defaultTrack('advancement_and_tenure')).toBe('Advancement + Tenure')
    expect(defaultTrack('annual')).toBe('Advancement')
    expect(defaultTrack('advancement', false)).toBe('Tenure')
    expect(isAdvancementTrack('Advancement + Tenure')).toBe(true)
  })
})
