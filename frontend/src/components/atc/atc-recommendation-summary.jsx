import useReviewSynopsis from '../../hooks/atc/use-review-synopsis.js'
import { formatDateTime } from '../../lib/format-date.js'
import { atRecommendationLabel } from '../../lib/table/at-recommendation-label.js'

function AtcLetter({ synopsis, onViewFile }) {
  if (synopsis.isLoading) {
    return <p className="text-sm text-gray-500">Loading the A&amp;T letter...</p>
  }

  if (synopsis.hasError) {
    return <p role="alert" className="text-sm text-red-700">Could not load the A&amp;T letter.</p>
  }

  if (!synopsis.text && !synopsis.file) {
    return <p className="text-sm text-gray-500">No A&amp;T Letter uploaded</p>
  }

  return (
    <div className="grid gap-4">
      {synopsis.text ? (
        <p className="whitespace-pre-wrap rounded-lg bg-badger-50 px-4 py-3 text-sm text-gray-800">{synopsis.text}</p>
      ) : null}
      {synopsis.file ? (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-badger-100 px-4 py-3">
          <div className="min-w-0">
            <p className="truncate text-sm font-medium text-badger-800">{synopsis.file.name}</p>
            <p className="mt-1 text-xs text-gray-500">
              Uploaded by {synopsis.file.uploadedBy} · {formatDateTime(synopsis.file.uploadedAt)}
            </p>
          </div>
          <button type="button" onClick={() => onViewFile(synopsis.file.id)}
            className="cursor-pointer text-sm font-medium text-badger-700 underline hover:text-orange-700">
            View in SharePoint
          </button>
        </div>
      ) : null}
    </div>
  )
}

function AtcRecommendationSummary({ row, reviewId, viewer, onViewFile }) {
  const synopsis = useReviewSynopsis(reviewId, viewer)
  const recorded = atRecommendationLabel(row)

  return (
    <section className="rounded-2xl border border-badger-100 bg-white px-5 py-5 shadow-sm">
      <h2 className="text-lg font-semibold text-badger-800">Advancement &amp; Tenure Committee Recommendation</h2>
      <p className="mt-4 text-sm font-semibold text-badger-800">
        {recorded ? `Recorded: ${recorded}` : 'The recommendation is recorded when an admin sends the packet to the Provost.'}
      </p>
      <div className="mt-4 border-t border-badger-100 pt-4">
        <h3 className="mb-3 text-sm font-semibold text-badger-800">A&amp;T Letter</h3>
        <AtcLetter synopsis={synopsis} onViewFile={onViewFile} />
      </div>
    </section>
  )
}

export { AtcLetter }

export default AtcRecommendationSummary
