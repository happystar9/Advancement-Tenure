import Spinner from '../spinner.jsx'
import { AA_STATUS } from '../../lib/review-status.js'

const AA_STATUS_TEXT = {
  [AA_STATUS.pending]: 'is waiting for Academic Affairs to review it',
  [AA_STATUS.returned]: 'was returned to the faculty member',
}

function AwaitingAaNote({ aaStatus }) {
  const reason = AA_STATUS_TEXT[aaStatus] || 'has not been submitted to Academic Affairs yet'

  return (
    <p className="rounded-lg bg-orange-50 p-3 text-sm text-orange-900">
      Academic Affairs has not approved this dossier. It {reason}. The dates below are saved, but no one on
      the team can open the dossier, in the app or in SharePoint, until it is approved. Sharing starts on its own
      once Academic Affairs approves it.
    </p>
  )
}

function ShareProblem({ review, retry }) {
  const isThisRetry = retry.isPending && retry.variables?.reviewId === review.reviewId

  return (
    <div className="grid gap-2 rounded-lg bg-red-50 p-3">
      {review.lastError && <p role="alert" className="text-sm text-red-700">{review.lastError}</p>}
      {review.canRetry && (
        <button
          type="button"
          disabled={retry.isPending}
          onClick={() => retry.mutate({ reviewId: review.reviewId })}
          className="inline-flex cursor-pointer items-center gap-2 justify-self-start rounded-lg px-3 py-1.5 text-sm font-semibold text-red-800 ring-1 ring-red-300 disabled:cursor-not-allowed disabled:opacity-50"
        >
          <Spinner isActive={isThisRetry} />
          {isThisRetry ? 'Retrying...' : 'Retry sharing'}
        </button>
      )}
      {retry.isError && retry.variables?.reviewId === review.reviewId && (
        <p role="alert" className="text-sm text-red-700">{retry.error.message}</p>
      )}
    </div>
  )
}

export { AwaitingAaNote, ShareProblem }
