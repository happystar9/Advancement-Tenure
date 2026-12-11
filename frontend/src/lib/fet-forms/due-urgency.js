import { dayLabel, daysUntil } from '../table/due-countdown.js'
import { formatDate } from '../format-date.js'

const BOLD_WINDOW_DAYS = 28
const YELLOW_WINDOW_DAYS = 14

function urgencyLevel(days) {
  if (days <= 0) {
    return 'due'
  }

  if (days <= YELLOW_WINDOW_DAYS) {
    return 'close'
  }

  if (days <= BOLD_WINDOW_DAYS) {
    return 'soon'
  }

  return 'later'
}

// Levels: none (no date), done, later (over 4 weeks), soon (4 weeks), close (2 weeks), due (today), overdue.
// Only the server's isOverdue flag makes a date overdue; a past date it does not call overdue reads as due today.
function dueUrgency(value, isDone = false, isOverdue = false) {
  const days = daysUntil(value)

  if (days === null) {
    return { level: 'none', days: null }
  }

  if (isDone) {
    return { level: 'done', days }
  }

  if (isOverdue) {
    return { level: 'overdue', days: Math.min(days, -1) }
  }

  return { level: urgencyLevel(days), days: Math.max(days, 0) }
}

function capitalize(text) {
  return text ? `${text[0].toUpperCase()}${text.slice(1)}` : text
}

function lead(label, word) {
  return label ? `${label} ${word}` : capitalize(word)
}

function timeLeft(days) {
  return days === 0 ? 'today' : `${dayLabel(days)} left`
}

function stampWords(level, label, days, date) {
  if (level === 'overdue') {
    return `${lead(label, 'overdue')} by ${dayLabel(-days)} · ${date}`
  }

  if (level === 'done') {
    return `${lead(label, 'done')} · was due ${date}`
  }

  if (level === 'later') {
    return `${lead(label, 'due')} ${date}`
  }

  return `${lead(label, 'due')} ${date} · ${timeLeft(days)}`
}

// The words on a due pill; empty when there is no usable date.
function dueStampText(value, { label = '', isDone = false, isExtended = false, isOverdue = false } = {}) {
  const { level, days } = dueUrgency(value, isDone, isOverdue)

  if (level === 'none') {
    return ''
  }

  const words = stampWords(level, label, days, formatDate(value))

  return isExtended ? `${words} (extended)` : words
}

function shortStampWords(level, days, date) {
  if (level === 'done') {
    return 'Done'
  }

  if (level === 'overdue') {
    return `${dayLabel(-days)} overdue`
  }

  if (days === 0) {
    return 'Due today'
  }

  if (level === 'later') {
    return date
  }

  return `${dayLabel(days)} left`
}

// The few words that fit a due pill in a narrow table column; the full words go in its tooltip.
function dueStampShortText(value, isDone = false, isOverdue = false) {
  const { level, days } = dueUrgency(value, isDone, isOverdue)

  if (level === 'none') {
    return ''
  }

  return shortStampWords(level, days, formatDate(value))
}

export { BOLD_WINDOW_DAYS, YELLOW_WINDOW_DAYS, dueStampText, dueStampShortText }

export default dueUrgency
