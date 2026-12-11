import { formatDate, todayIso } from '../../format-date.js'

function readableDate(value) {
  const day = String(value).slice(0, 10)

  return formatDate(day, { empty: day, invalid: String(value), isLong: true })
}

function currentDossierDue(row) {
  return row.dueExtendedTo || row.dossierDue || ''
}

function dossierDueCopy(row) {
  const due = currentDossierDue(row)

  if (!due) {
    return 'No due date set'
  }

  const copy = `Currently due on ${readableDate(due)}`

  return row.dueExtendedTo ? `${copy} (extended)` : copy
}

export { currentDossierDue, dossierDueCopy, readableDate, todayIso }
