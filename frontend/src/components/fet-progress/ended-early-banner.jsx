import { formatDate } from '../../lib/format-date.js'

// Shown on a review an admin ended early. Only admins get the reason from the server.
function EndedEarlyBanner({ team }) {
  if (!team?.endedEarlyAt) {
    return null
  }

  return (
    <div role="status" className="rounded-xl border border-gray-300 bg-gray-50 px-4 py-3 text-sm text-gray-700">
      <p className="font-semibold text-badger-800">
        Ended early by admin on {formatDate(team.endedEarlyAt)}
      </p>
      {team.endedEarlyReason ? <p className="mt-1">Reason: {team.endedEarlyReason}</p> : null}
      <p className="mt-1 text-xs text-gray-500">No more steps can be completed. The work done so far is kept.</p>
    </div>
  )
}

export default EndedEarlyBanner
