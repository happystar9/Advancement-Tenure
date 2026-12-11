import { formatDate } from '../format-date.js'

// Deadlines become due pills; other dated lines (like when A&T begins) and plain text stay as text.
function dueEntry(line) {
  if (typeof line === 'string') {
    return line
  }

  if (line?.date && line.isDeadline) {
    return { label: '', date: line.date, isDone: Boolean(line.isDone), isExtended: false, isOverdue: Boolean(line.isOverdue) }
  }

  if (line?.date) {
    return `${line.label} ${formatDate(line.date)}`
  }

  return line?.text ?? ''
}

function reviewStepDues(step) {
  return (step.lines ?? []).map(dueEntry).filter(Boolean)
}

function reviewStepChecks(step) {
  return (step.checklist ?? []).map(function toCheck(item) {
    return { id: item.id, label: item.label, isChecked: Boolean(item.isDone) }
  })
}

function reviewStepCaption(step) {
  return step.status === 'Not started' ? '' : step.status ?? ''
}

export { reviewStepCaption, reviewStepChecks, reviewStepDues }
