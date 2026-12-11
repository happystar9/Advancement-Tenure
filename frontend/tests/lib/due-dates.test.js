import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import dueCountdown from '../../src/lib/table/due-countdown.js'
import fetStepDueDates, { doneStepsFrom } from '../../src/lib/fet-forms/page/fet-step-due-dates.js'
import { formatDate, toIsoDate } from '../../src/lib/format-date.js'

beforeEach(() => {
  vi.useFakeTimers()
  vi.setSystemTime(new Date(2026, 2, 10, 23, 30))
})

afterEach(() => {
  vi.useRealTimers()
})

describe('dueCountdown', () => {
  it('shows today when the date is today', () => {
    expect(dueCountdown('2026-03-10', false)).toEqual({
      isScheduled: true,
      isOverdue: false,
      note: 'Today',
    })
  })

  it('counts days ahead with singular and plural labels', () => {
    expect(dueCountdown('2026-03-11').note).toBe('1 day')
    expect(dueCountdown('2026-03-15').note).toBe('5 days')
  })

  it('switches to months after 30 days', () => {
    expect(dueCountdown('2026-04-09').note).toBe('30 days')
    expect(dueCountdown('2026-06-10').note).toBe('3 mo')
  })

  it('marks a past date overdue only when the server says so', () => {
    expect(dueCountdown('2026-03-09', true)).toEqual({
      isScheduled: true,
      isOverdue: true,
      note: '1 day overdue',
    })
  })

  it('never decides overdue from the date alone', () => {
    expect(dueCountdown('2026-03-01').isOverdue).toBe(false)
    expect(dueCountdown('2026-03-01', false).isOverdue).toBe(false)
    expect(dueCountdown('2026-03-01', false).note).toBe('Today')
  })

  it('reads a full timestamp by its date part', () => {
    expect(dueCountdown('2026-03-12T00:00:00Z').note).toBe('2 days')
  })

  it('treats a missing or bad date as not scheduled', () => {
    for (const value of [null, '', 'soon', '03/10/2026']) {
      expect(dueCountdown(value)).toEqual({ isScheduled: false, isOverdue: false, note: '' })
    }
  })
})

describe('fetStepDueDates', () => {
  it('shows a date that is not set', () => {
    const dates = fetStepDueDates()

    expect(dates.letter).toEqual(['Letter due: date not set'])
    expect(dates.packet).toEqual(['Responses due: date not set', 'Packet due: date not set'])
  })

  it('shows the hint text when observation and comprehensive have no date', () => {
    const dates = fetStepDueDates()

    expect(dates.observation).toEqual(['Complete before comprehensive review'])
    expect(dates.comprehensive).toEqual(['Complete before recommendation letter'])
  })

  it('turns set dates into pills and marks extensions', () => {
    const dates = fetStepDueDates(
      {
        observationDue: '2026-03-01',
        comprehensiveDue: '2026-04-15',
        letterDue: '2026-05-01',
        responseDue: '2026-05-10',
        packetDue: '2026-05-20',
      },
      { letterDue: true, packetDue: true },
    )

    expect(dates.observation).toEqual([{ label: '', date: '2026-03-01', isExtended: false, isDone: false, isOverdue: false }])
    expect(dates.comprehensive).toEqual([{ label: '', date: '2026-04-15', isExtended: false, isDone: false, isOverdue: false }])
    expect(dates.letter).toEqual([{ label: 'Letter', date: '2026-05-01', isExtended: true, isDone: false, isOverdue: false }])
    expect(dates.packet).toEqual([
      { label: 'Responses', date: '2026-05-10', isExtended: false, isDone: false, isOverdue: false },
      { label: 'Packet', date: '2026-05-20', isExtended: true, isDone: false, isOverdue: false },
    ])
  })

  it('shows only the hint on the dossier card when no dossier date is set', () => {
    expect(fetStepDueDates().faculty).toEqual(['Complete before course observations'])
  })

  it('shows the dossier due date under the hint and marks an extension', () => {
    const dates = fetStepDueDates({ dossierDue: '2027-01-22' }, {}, true)

    expect(dates.faculty).toEqual([
      'Complete before course observations',
      { label: 'Dossier to FET', date: '2027-01-22', isExtended: true, isDone: false, isOverdue: false },
    ])
  })

  it('marks finished steps as done', () => {
    const dates = fetStepDueDates(
      { letterDue: '2026-03-01', responseDue: '2026-03-05', packetDue: '2026-03-20' },
      {},
      false,
      { letter: true, responses: true },
    )

    expect(dates.letter[0].isDone).toBe(true)
    expect(dates.packet[0].isDone).toBe(true)
    expect(dates.packet[1].isDone).toBe(false)
  })

  it('marks overdue only from the server flags', () => {
    const deadlines = { dossierDue: '2026-01-09', letterDue: '2026-03-01', packetDue: '2026-03-20' }
    const dates = fetStepDueDates(deadlines, {}, false, {}, { letterDue: true })

    expect(dates.letter[0].isOverdue).toBe(true)
    expect(dates.faculty[1].isOverdue).toBe(false)
    expect(dates.packet[1].isOverdue).toBe(false)
  })
})

describe('doneStepsFrom', () => {
  it('reads done tones from the workflow', () => {
    const done = doneStepsFrom({ faculty: 'done', letter: 'done', packet: 'action' })

    expect(done).toMatchObject({ faculty: true, letter: true, packet: false, responses: false })
  })

  it('counts responses done once every response is in', () => {
    const checks = [{ isChecked: true }, { isChecked: true }]

    expect(doneStepsFrom({}, checks).responses).toBe(true)
    expect(doneStepsFrom({}, [{ isChecked: true }, { isChecked: false }]).responses).toBe(false)
    expect(doneStepsFrom({}, []).responses).toBe(false)
  })

  it('counts responses done once the packet is done', () => {
    expect(doneStepsFrom({ packet: 'done' }).responses).toBe(true)
  })
})

describe('formatDate', () => {
  it('does not shift a plain date to the day before', () => {
    expect(formatDate('2026-03-01')).toBe('Mar 1, 2026')
    expect(formatDate('2026-01-01')).toBe('Jan 1, 2026')
  })

  it('shows the placeholder for an empty date', () => {
    expect(formatDate('')).toBe('—')
    expect(formatDate(null, { empty: 'None' })).toBe('None')
  })

  it('keeps a plain date unchanged when converting to ISO', () => {
    expect(toIsoDate('2026-03-01')).toBe('2026-03-01')
  })
})
