const DAY_MS = 24 * 60 * 60 * 1000
const MONTH_DAYS = 30.44

function daysUntil(value) {
  const match = String(value ?? '').match(/^(\d{4})-(\d{2})-(\d{2})/)

  if (!match) {
    return null
  }

  const due = new Date(Number(match[1]), Number(match[2]) - 1, Number(match[3]))
  const now = new Date()
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())

  return Math.round((due - today) / DAY_MS)
}

function dayLabel(count) {
  return count === 1 ? '1 day' : `${count} days`
}

function countdownNote(days, isOverdue) {
  if (isOverdue) {
    return `${dayLabel(Math.max(-days, 1))} overdue`
  }

  if (days <= 0) {
    return 'Today'
  }

  if (days < 31) {
    return dayLabel(days)
  }

  return `${Math.round(days / MONTH_DAYS)} mo`
}

// The server decides whether a review is overdue; this only words the countdown.
// A past date the server does not call overdue reads as today.
function dueCountdown(value, isOverdue = false) {
  const days = daysUntil(value)

  if (days === null) {
    return { isScheduled: false, isOverdue: false, note: '' }
  }

  return {
    isScheduled: true,
    isOverdue: Boolean(isOverdue),
    note: countdownNote(days, Boolean(isOverdue)),
  }
}

export { dayLabel, daysUntil }

export default dueCountdown
