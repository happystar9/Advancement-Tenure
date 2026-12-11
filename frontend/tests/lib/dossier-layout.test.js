import { describe, expect, it } from 'vitest'
import {
  ALL_FACULTY_LAYOUT,
  NEEDS_LAYOUT,
  shouldSwitchToAllFaculty,
  startingDossierLayout,
} from '../../src/lib/admin/dossiers/dossier-layout.js'

describe('startingDossierLayout', () => {
  it('opens on dossiers needing approval when some are waiting', () => {
    expect(startingDossierLayout(3)).toBe(NEEDS_LAYOUT)
  })

  it('opens on all faculty when none are waiting', () => {
    expect(startingDossierLayout(0)).toBe(ALL_FACULTY_LAYOUT)
  })
})

describe('shouldSwitchToAllFaculty', () => {
  const emptied = { layout: NEEDS_LAYOUT, hadNeeds: true, needsCount: 0, isFetching: false, isDetailOpen: false }

  it('switches once the last waiting dossier is approved', () => {
    expect(shouldSwitchToAllFaculty(emptied)).toBe(true)
  })

  it('waits while the approved dossier is still open', () => {
    expect(shouldSwitchToAllFaculty({ ...emptied, isDetailOpen: true })).toBe(false)
  })

  it('waits until the count has refreshed', () => {
    expect(shouldSwitchToAllFaculty({ ...emptied, isFetching: true })).toBe(false)
  })

  it('stays put when the admin picks needs approval on an empty list', () => {
    expect(shouldSwitchToAllFaculty({ ...emptied, hadNeeds: false })).toBe(false)
  })

  it('stays put while dossiers are still waiting', () => {
    expect(shouldSwitchToAllFaculty({ ...emptied, needsCount: 2 })).toBe(false)
  })
})
