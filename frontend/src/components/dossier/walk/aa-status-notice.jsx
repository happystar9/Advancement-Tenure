import { formatDate } from '../../../lib/format-date.js'
import ReturnMessageList from './return-message-list.jsx'
import { AA_STATUS } from '../../../lib/review-status.js'

function dueLine(editDue) {
  const label = formatDate(editDue, { empty: '' })

  if (!label) {
    return 'Make the changes and send it back to Academic Affairs.'
  }

  return `Make the changes and send it back to Academic Affairs by ${label}.`
}

function PreviousMessages({ messages }) {
  if (!messages.length) {
    return null
  }

  return (
    <details className="mt-3">
      <summary className="cursor-pointer text-sm font-medium text-badger-700 hover:text-badger-900">
        Previous messages from Academic Affairs ({messages.length})
      </summary>
      <ReturnMessageList messages={messages} className="mt-2" />
    </details>
  )
}

function approvedMessage(hasFetTeam) {
  if (hasFetTeam) {
    return 'Academic Affairs approved your dossier and shared it with your Faculty Evaluation Team.'
  }

  return 'Academic Affairs approved your dossier. Your Faculty Evaluation Team will see it once one is assigned to you.'
}

function AaStatusNotice({ needsAaReview, aaStatus, aaReturnNotes = [], editDue, hasFetTeam = false }) {
  if (!needsAaReview || !aaStatus) {
    return null
  }

  if (aaStatus === AA_STATUS.returned) {
    return (
      <section role="status" className="mb-4 rounded-2xl border border-red-200 bg-red-50 px-5 py-4">
        <h2 className="text-sm font-semibold text-red-800">Academic Affairs returned your dossier</h2>
        <ReturnMessageList messages={aaReturnNotes} className="mt-2" />
        <p className="mt-2 text-xs text-gray-600">{dueLine(editDue)}</p>
      </section>
    )
  }

  const message = aaStatus === AA_STATUS.approved
    ? approvedMessage(hasFetTeam)
    : 'Your dossier is with Academic Affairs for a completeness review. You cannot edit it while they review it.'

  return (
    <section role="status" className="mb-4 rounded-2xl border border-badger-100 bg-badger-50/70 px-5 py-4">
      <p className="text-sm text-badger-800">{message}</p>
      <PreviousMessages messages={aaReturnNotes} />
    </section>
  )
}

export default AaStatusNotice
