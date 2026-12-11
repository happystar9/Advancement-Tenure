import { formatDate } from '../format-date.js'

const DAY_PREFIX = /^\d{4}-\d{2}-\d{2}/

function formatTableDate(value) {
  if (!value || value === '—') {
    return '—'
  }

  const day = String(value).match(DAY_PREFIX)?.[0]

  return day ? formatDate(day) : value
}

export default formatTableDate
