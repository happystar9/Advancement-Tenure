import { formatDate } from '../../format-date.js'

function shareWarning(editDue, needsAaReview = false) {
  if (needsAaReview) {
    return 'Sending gives your dossier to Academic Affairs for a completeness review. You cannot edit it while they review it. Once they approve it, your Faculty Evaluation Team can see it. If anything is missing, they will send it back with a note.'
  }

  const dueLabel = formatDate(editDue)
  const until = dueLabel && dueLabel !== '—' ? `until ${dueLabel}` : 'until the dossier due date'

  return `Sharing lets your Faculty Evaluation Team see this dossier. You can keep updating files ${until}.`
}

export { shareWarning }
