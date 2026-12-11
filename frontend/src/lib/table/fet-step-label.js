// The Current step column: the step the backend marked current, in its column wording.
// With no current step the review is finished or ended, and the row's own step says which.
function fetStepLabel(items, fallback) {
  const current = (items ?? []).find((item) => item.isCurrent)

  if (current) {
    return current.currentLabel || current.label
  }

  return fallback || 'Complete'
}

export default fetStepLabel
