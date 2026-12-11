import { describe, expect, it } from 'vitest'
import {
  acknowledgmentStatusLabel,
  allRowsAcknowledged,
  endedAccessNotice,
  canAcknowledgeRow,
  ownAcknowledgmentStatus,
  visibleAcknowledgmentRows,
} from '../../src/lib/fet-forms/shared/acknowledgment.js'

const ROWS = [
  { facultyId: '10', status: 'agreed' },
  { facultyId: '11', status: 'pending' },
  { facultyId: '12', status: 'disagreed' },
]

function onSave() {
}

describe('visibleAcknowledgmentRows', () => {
  it('shows a FET member only their own row', () => {
    const rows = visibleAcknowledgmentRows(ROWS, { roleName: 'fet_member', facultyId: 11 })

    expect(rows).toEqual([{ facultyId: '11', status: 'pending' }])
  })

  it('shows a FET member with no faculty id nothing', () => {
    expect(visibleAcknowledgmentRows(ROWS, { roleName: 'fet_member', facultyId: null })).toEqual([])
  })

  it('shows every row to the lead, dean, and admin', () => {
    for (const roleName of ['fet_lead', 'dean', 'admin']) {
      expect(visibleAcknowledgmentRows(ROWS, { roleName, facultyId: 11 })).toEqual(ROWS)
    }
  })
})

describe('canAcknowledgeRow', () => {
  const viewer = { facultyId: 11 }
  const ownRow = ROWS[1]

  it('allows the viewer to answer their own row when ready', () => {
    expect(canAcknowledgeRow(ownRow, viewer, true, onSave, false)).toBe(true)
  })

  it('blocks answering someone else\'s row', () => {
    expect(canAcknowledgeRow(ROWS[0], viewer, true, onSave, false)).toBe(false)
  })

  it('blocks answering before the review is ready', () => {
    expect(canAcknowledgeRow(ownRow, viewer, false, onSave, false)).toBe(false)
  })

  it('blocks answering after the packet is submitted', () => {
    expect(canAcknowledgeRow(ownRow, viewer, true, onSave, true)).toBe(false)
  })

  it('blocks answering after the letter is sent', () => {
    expect(canAcknowledgeRow(ownRow, viewer, true, onSave, false, true)).toBe(false)
  })

  it('blocks answering when there is no save handler', () => {
    expect(canAcknowledgeRow(ownRow, viewer, true, undefined, false)).toBe(false)
  })

  it('blocks a viewer with no faculty id', () => {
    expect(canAcknowledgeRow(ownRow, {}, true, onSave, false)).toBe(false)
    expect(canAcknowledgeRow(ownRow, null, true, onSave, false)).toBe(false)
  })

  it('blocks a viewer with no faculty id from answering a blank row', () => {
    expect(canAcknowledgeRow({ facultyId: '' }, {}, true, onSave, false)).toBe(false)
    expect(canAcknowledgeRow({ facultyId: '' }, { facultyId: '' }, true, onSave, false)).toBe(false)
  })
})

describe('allRowsAcknowledged', () => {
  it('is true only when every row agreed or disagreed', () => {
    expect(allRowsAcknowledged(ROWS)).toBe(false)
    expect(allRowsAcknowledged([{ status: 'agreed' }, { status: 'disagreed' }])).toBe(true)
    expect(allRowsAcknowledged([{ status: 'acknowledged' }])).toBe(true)
  })

  it('is false for an empty roster', () => {
    expect(allRowsAcknowledged([])).toBe(false)
  })
})

describe('ownAcknowledgmentStatus', () => {
  it('returns the viewer\'s own status', () => {
    expect(ownAcknowledgmentStatus(ROWS, { facultyId: 12 })).toBe('disagreed')
  })

  it('returns blank when the viewer is not on the list', () => {
    expect(ownAcknowledgmentStatus(ROWS, { facultyId: 99 })).toBe('')
    expect(ownAcknowledgmentStatus(ROWS, null)).toBe('')
  })
})

describe('endedAccessNotice', () => {
  const ended = (name, status = 'pending') => ({ name, status, isAccessEnded: true })

  it('names a pending member whose access has ended and says what to do', () => {
    expect(endedAccessNotice([ended('Jane Doe'), { name: 'Sam Lee', status: 'pending' }])).toBe(
      'Waiting on Jane Doe, whose access has ended. Ask an admin to extend it or remove them from the team.',
    )
  })

  it('lists several ended members together', () => {
    expect(endedAccessNotice([ended('Jane Doe'), ended('Sam Lee')])).toMatch(/^Waiting on Jane Doe and Sam Lee, whose/)
    expect(endedAccessNotice([ended('A One'), ended('B Two'), ended('C Three')])).toMatch(
      /^Waiting on A One, B Two, and C Three, whose/,
    )
  })

  it('says nothing when ended members already marked or the step is not ready', () => {
    expect(endedAccessNotice([ended('Jane Doe', 'agreed')])).toBeNull()
    expect(endedAccessNotice([ended('Jane Doe')], false)).toBeNull()
    expect(endedAccessNotice([])).toBeNull()
  })
})

describe('acknowledgmentStatusLabel', () => {
  it('marks a pending member whose access has ended', () => {
    expect(acknowledgmentStatusLabel('pending', '', true, 'Unready', true)).toBe('Pending, access ended')
    expect(acknowledgmentStatusLabel('pending', '', true, 'Unready')).toBe('Pending')
    expect(acknowledgmentStatusLabel('pending', '', false, 'Unready', true)).toBe('Unready')
  })
})
