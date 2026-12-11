import { formatLetterDate } from '../../../lib/fet-forms/letter/recommendation-letter.js'

function RevisedLetterNotice({ revisedAt, needsNewResponse }) {
  if (!revisedAt) {
    return null
  }

  const date = formatLetterDate(revisedAt)

  return (
    <div role="status" className="rounded-xl border border-orange-200 bg-orange-50 px-4 py-3">
      <p className="text-sm font-semibold text-orange-900">The FET revised this letter on {date}.</p>
      <p className="mt-1 text-sm text-orange-900">
        {needsNewResponse
          ? 'Your earlier response was cleared. Read the revised letter and submit a new response. You can still open your previous response below to copy from it.'
          : 'Responses to the earlier version were cleared. The responses shown here are to the revised letter.'}
      </p>
    </div>
  )
}

export default RevisedLetterNotice
