import { describe, expect, it } from 'vitest'
import masqueradeTabRoles from '../../src/lib/sidebar/masquerade-tab-roles.js'

describe('masqueradeTabRoles', () => {
  it('lists every role the person holds, like their own login', () => {
    expect(masqueradeTabRoles('faculty_member', ['faculty_member', 'atc'])).toEqual(['faculty_member', 'atc', 'fet_lead'])
  })

  it('keeps the old single-role tabs when the session has no role list', () => {
    expect(masqueradeTabRoles('department_chair')).toEqual(['department_chair', 'fet_lead'])
    expect(masqueradeTabRoles('provost', undefined)).toEqual(['provost'])
  })

  it('never adds an Admin tab from the role list', () => {
    expect(masqueradeTabRoles('provost', ['provost', 'admin'])).toEqual(['provost'])
  })

  it('adds a Board tab when the person is on the Board of Trustees', () => {
    expect(masqueradeTabRoles('provost', ['provost', 'board_of_trustees'])).toEqual(['provost', 'board_of_trustees'])
    expect(masqueradeTabRoles('faculty_member', ['faculty_member', 'board_of_trustees']))
      .toEqual(['faculty_member', 'board_of_trustees', 'fet_lead'])
  })
})
