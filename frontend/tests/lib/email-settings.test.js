import { describe, expect, it } from 'vitest'
import { changedValues, defaultText, draftFrom, groupSettings } from '../../src/lib/email-settings/email-settings.js'

const SETTINGS = [
  { key: 'advancement_email_date', group: 'Dates to pick', value: '', default: '' },
  { key: 'summary_time', group: 'Reminder timing', value: '07:00', default: '07:00' },
  { key: 'overdue_every', group: 'Reminder timing', value: '7', default: '7' },
]

describe('email settings', () => {
  it('keeps groups in the order the settings come in', () => {
    expect(groupSettings(SETTINGS).map((group) => [group.name, group.settings.length])).toEqual([
      ['Dates to pick', 1],
      ['Reminder timing', 2],
    ])
  })

  it('sends only the values that were edited', () => {
    const draft = { ...draftFrom(SETTINGS), overdue_every: '14', summary_time: ' 07:00 ' }

    expect(changedValues(SETTINGS, draft)).toEqual({ overdue_every: '14' })
  })

  it('describes a blank default as not set', () => {
    expect(defaultText(SETTINGS[0])).toBe('Default: not set')
    expect(defaultText(SETTINGS[1])).toBe('Default: 07:00')
  })
})
