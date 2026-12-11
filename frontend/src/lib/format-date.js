const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

const LONG_MONTHS = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December',
]

const PLACEHOLDER = '—'

function padTwo(value) {
  return String(value).padStart(2, '0')
}

function formatDate(value, { empty = PLACEHOLDER, invalid, isLong = false } = {}) {
  if (!value || value === PLACEHOLDER) {
    return empty
  }

  const text = String(value)
  const date = new Date(text.includes('T') ? text : `${text}T00:00:00`)

  if (Number.isNaN(date.getTime())) {
    return invalid ?? text
  }

  const months = isLong ? LONG_MONTHS : MONTHS

  return `${months[date.getMonth()]} ${date.getDate()}, ${date.getFullYear()}`
}

function formatDateTime(value, { empty = PLACEHOLDER } = {}) {
  if (!value) {
    return empty
  }

  const date = new Date(value)

  if (Number.isNaN(date.getTime())) {
    return empty
  }

  const hours = date.getHours()
  const hour12 = hours % 12 || 12
  const meridiem = hours >= 12 ? 'PM' : 'AM'
  const day = `${MONTHS[date.getMonth()]} ${date.getDate()}, ${date.getFullYear()}`

  return `${day} at ${hour12}:${padTwo(date.getMinutes())} ${meridiem}`
}

function toIsoDate(value = new Date()) {
  if (!value || value === PLACEHOLDER) {
    return ''
  }

  if (typeof value === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(value)) {
    return value
  }

  const date = new Date(value)

  if (Number.isNaN(date.getTime())) {
    return ''
  }

  return `${date.getFullYear()}-${padTwo(date.getMonth() + 1)}-${padTwo(date.getDate())}`
}

function todayIso() {
  return toIsoDate(new Date())
}

export { formatDate, formatDateTime, todayIso, toIsoDate }
