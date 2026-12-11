import { toIsoDate } from '../format-date.js'

// Matches the backend fallback in semester_sequence.py for springs Banner has not published.
const FALLBACK_SPRING_END = { month: 5, day: 15 }

function fallbackSpringEnd(year) {
  const month = String(FALLBACK_SPRING_END.month).padStart(2, '0')
  const day = String(FALLBACK_SPRING_END.day).padStart(2, '0')

  return `${year}-${month}-${day}`
}

// The last day of the next spring semester that has not ended yet: Banner's date, else May 15.
function springSemesterEnd(terms = [], today = new Date()) {
  const todayIso = toIsoDate(today)
  const bannerEnd = terms
    .filter((term) => term.term === 'spring' && term.endsOn && term.endsOn >= todayIso)
    .map((term) => term.endsOn)
    .sort()[0]

  if (bannerEnd) {
    return bannerEnd
  }

  const thisYear = fallbackSpringEnd(today.getFullYear())

  return thisYear >= todayIso ? thisYear : fallbackSpringEnd(today.getFullYear() + 1)
}

export { springSemesterEnd }
export default springSemesterEnd
