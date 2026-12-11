import { describe, expect, it } from 'vitest'
import {
  ADMIN_PROGRESS_VIEW,
  PROGRESS_VIEW,
  adminProgressReturnParams,
  fetProgressFromAdminParams,
} from '../../src/lib/fet-progress/fet-team-actions.js'

function adminParams() {
  return new URLSearchParams({ view: ADMIN_PROGRESS_VIEW, team: '12', from: 'past-fet' })
}

describe('FET tile on the administrative progress', () => {
  it('opens the same team in FET progress and remembers to come back', () => {
    const next = fetProgressFromAdminParams(adminParams())

    expect(next.get('view')).toBe(PROGRESS_VIEW)
    expect(next.get('team')).toBe('12')
    expect(next.get('from')).toBe('past-fet')
    expect(next.get('returnTo')).toBe(ADMIN_PROGRESS_VIEW)
  })

  it('goes back to the administrative progress and drops any open step', () => {
    const opened = fetProgressFromAdminParams(adminParams())

    opened.set('step', 'letter')
    opened.set('stepFrom', 'packet')

    const back = adminProgressReturnParams(opened)

    expect(back.toString()).toBe(adminParams().toString())
  })

  it('leaves the usual back behavior when FET progress was opened from a list', () => {
    const fromList = new URLSearchParams({ view: PROGRESS_VIEW, team: '12', from: 'fet-progress' })

    expect(adminProgressReturnParams(fromList)).toBeNull()
  })
})
