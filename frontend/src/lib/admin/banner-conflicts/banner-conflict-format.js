import { matchesAnyText } from '../../table/list-helpers.js'

const CHANGE_KINDS = new Set(['field', 'office'])
const PEOPLE_KINDS = new Set(['new_person', 'email_collision'])
const DEPARTURE_KINDS = new Set(['departed', 'returned'])

export const PRIMARY_BUTTON =
  'cursor-pointer rounded-lg bg-badger-800 px-3 py-1.5 text-sm font-semibold text-white hover:bg-badger-900 disabled:cursor-not-allowed disabled:opacity-50'
export const SECONDARY_BUTTON =
  'cursor-pointer rounded-lg px-3 py-1.5 text-sm text-badger-700 ring-1 ring-badger-200 hover:bg-badger-50 disabled:cursor-not-allowed disabled:opacity-50'

export function formatDate(text) {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(text || '')

  if (!match) {
    return text || ''
  }

  return `${Number(match[2])}/${Number(match[3])}/${match[1]}`
}

export function formatValue(conflict, text) {
  return conflict.valueType === 'date' ? formatDate(text) : text
}

export function splitConflicts(conflicts) {
  return {
    changes: conflicts.filter((conflict) => CHANGE_KINDS.has(conflict.kind)),
    people: conflicts.filter((conflict) => PEOPLE_KINDS.has(conflict.kind)),
    departures: conflicts.filter((conflict) => DEPARTURE_KINDS.has(conflict.kind)),
  }
}

export function groupByPerson(conflicts) {
  const groups = new Map()

  for (const conflict of conflicts) {
    const key = conflict.facultyId ?? conflict.bannerId

    if (!groups.has(key)) {
      groups.set(key, {
        key,
        facultyId: conflict.facultyId,
        personName: conflict.personName,
        bannerId: conflict.bannerId,
        tenureStatus: conflict.tenureStatus,
        conflicts: [],
      })
    }

    groups.get(key).conflicts.push(conflict)
  }

  return [...groups.values()]
}

export function matchesSearch(conflict, search) {
  const row = conflict.bannerRow || {}

  return matchesAnyText([conflict.personName, conflict.bannerName, conflict.bannerId, row.email, row.department], search)
}

export function matchesPersonSearch(person, search) {
  return matchesAnyText([person.personName, person.bannerId, person.email, person.department, person.bannerJobTitle], search)
}

export function resultMessage(result) {
  const saved = result.resolvedIds.length
  const failed = result.failed || []
  const savedText = `Saved ${saved} ${saved === 1 ? 'decision' : 'decisions'}.`

  if (failed.length === 0) {
    return { text: savedText, errors: [] }
  }

  return {
    text: `${savedText} ${failed.length} could not be saved:`,
    errors: [...new Set(failed.map((failure) => failure.error))],
  }
}
