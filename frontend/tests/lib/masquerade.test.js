import { beforeEach, describe, expect, it } from 'vitest'
import { applyActing, isSessionPerson, masqueradePath, sameActing } from '../../src/lib/masquerade/masquerade-acting.js'
import {
  buildMasqueradeSession,
  readMasqueradeSession,
  removeMasqueradeSession,
  writeMasqueradeSession,
} from '../../src/lib/masquerade/masquerade-session.js'

const ACTING = { roleName: 'fet_lead', facultyId: 10, staffId: null, reviewId: 7, dossierId: '' }

const ME = {
  activeRole: 'fet_lead',
  activeFacultyId: '10',
  activeStaffId: '',
  activeReviewId: '7',
  activeDossierId: null,
}

function fakeQueryClient(data) {
  const client = {
    data,
    setQueryData(key, update) {
      client.key = key
      client.data = update(client.data)
    },
  }

  return client
}

describe('sameActing', () => {
  it('matches when every id agrees, treating null and blank as the same', () => {
    expect(sameActing(ME, ACTING)).toBe(true)
  })

  it('does not match when any one field differs', () => {
    const changes = [
      { activeRole: 'fet_member' },
      { activeFacultyId: '11' },
      { activeStaffId: '3' },
      { activeReviewId: '8' },
      { activeDossierId: '1' },
    ]

    for (const change of changes) {
      expect(sameActing({ ...ME, ...change }, ACTING)).toBe(false)
    }
  })

  it('does not match without a signed-in user or acting role', () => {
    expect(sameActing(null, ACTING)).toBe(false)
    expect(sameActing(ME, { ...ACTING, roleName: '' })).toBe(false)
    expect(sameActing(ME, null)).toBe(false)
  })
})

describe('isSessionPerson', () => {
  it('matches the person the session is masquerading as', () => {
    expect(isSessionPerson({ facultyId: 10, staffId: null }, ACTING)).toBe(true)
  })

  it('rejects a history entry left by an earlier person', () => {
    expect(isSessionPerson({ facultyId: 11, staffId: null }, ACTING)).toBe(false)
    expect(isSessionPerson({ facultyId: null, staffId: 10 }, ACTING)).toBe(false)
  })

  it('rejects a missing session or entry', () => {
    expect(isSessionPerson(null, ACTING)).toBe(false)
    expect(isSessionPerson({ facultyId: 10 }, null)).toBe(false)
  })
})

describe('applyActing', () => {
  it('replaces all five active fields and keeps the rest', () => {
    const client = fakeQueryClient({ name: 'Admin', activeRole: 'admin', activeFacultyId: null })

    applyActing(client, ACTING)

    expect(client.key).toEqual(['auth-me'])
    expect(client.data).toEqual({
      name: 'Admin',
      activeRole: 'fet_lead',
      activeFacultyId: 10,
      activeStaffId: null,
      activeReviewId: 7,
      activeDossierId: '',
    })
  })

  it('does nothing when no one is signed in', () => {
    const client = fakeQueryClient(undefined)

    applyActing(client, ACTING)

    expect(client.data).toBeUndefined()
  })
})

describe('masqueradePath', () => {
  it('sends faculty to the faculty landing page', () => {
    expect(masqueradePath({ roleName: 'faculty_member', facultyId: 10 })).toBe('/facultylandingpage')
  })

  it('sends everyone else, and faculty with no id, home', () => {
    expect(masqueradePath({ roleName: 'faculty_member', facultyId: null })).toBe('/home')
    expect(masqueradePath({ roleName: 'dean', facultyId: 10 })).toBe('/home')
  })
})

describe('masquerade session', () => {
  beforeEach(() => {
    sessionStorage.clear()
    window.history.replaceState({ idx: 4 }, '')
  })

  it('reads back what was written', () => {
    writeMasqueradeSession({ label: 'Pat Doe', roleName: 'dean' })

    expect(readMasqueradeSession()).toEqual({ label: 'Pat Doe', roleName: 'dean' })
  })

  it('reads null when nothing is stored or the data is broken', () => {
    expect(readMasqueradeSession()).toBeNull()

    sessionStorage.setItem('snow-masquerade', '{not json')
    expect(readMasqueradeSession()).toBeNull()
  })

  it('removes the session', () => {
    writeMasqueradeSession({ label: 'Pat Doe' })
    removeMasqueradeSession()

    expect(readMasqueradeSession()).toBeNull()
  })

  it('records who is acting and where to return to', () => {
    sessionStorage.setItem('snow-signed-in-name', 'Sam Admin')

    const session = buildMasqueradeSession({ label: 'Pat Doe', facultyId: 10, roleName: 'fet_lead', roleNames: ['faculty_member', 'atc'] }, 'S99')

    expect(session).toEqual({
      label: 'Pat Doe',
      adminName: 'Sam Admin',
      facultyId: 10,
      staffId: null,
      roleName: 'fet_lead',
      roleNames: ['faculty_member', 'atc'],
      actorStaffId: 'S99',
      returnTo: '/home',
      historyFloor: 4,
    })
  })

  it('falls back to a default admin name and null actor', () => {
    const session = buildMasqueradeSession({ label: 'Pat Doe' }, '')

    expect(session.adminName).toBe('Admin')
    expect(session.actorStaffId).toBeNull()
    expect(session.roleName).toBeNull()
  })

  it('keeps where the first masquerade began when switching straight to another person', () => {
    const first = { label: 'Jane Naylor', adminName: 'Sam Admin', actorStaffId: 'S99', returnTo: '/home?view=x', historyFloor: 2 }

    const session = buildMasqueradeSession({ label: 'Pat Doe', staffId: 5, roleName: 'provost' }, 'S99', first)

    expect(session).toEqual({
      label: 'Pat Doe',
      adminName: 'Sam Admin',
      facultyId: null,
      staffId: 5,
      roleName: 'provost',
      roleNames: [],
      actorStaffId: 'S99',
      returnTo: '/home?view=x',
      historyFloor: 2,
    })
  })
})
