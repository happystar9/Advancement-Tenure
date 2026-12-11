import OverviewCard from '../../admin/overview/overview-card.jsx'
import { formatDate } from '../../../lib/format-date.js'
import { FacultyDrillIn } from '../../landing/faculty-overview-back.jsx'
import { isAnnualReview, pastReviewsNewestFirst, reviewYear } from '../../../lib/dossier/past-reviews/past-review-docs.js'
import { finalDecision, pastDossierForReview } from '../../../lib/dossier/past-reviews/past-review-outcome.js'
import { reviewLabel } from '../../../lib/dossier/review-label.js'
import DecisionBadge from './decision-badge.jsx'

function DecisionRow({ decision }) {
  return (
    <span className="mt-4 flex w-full items-center justify-between gap-3 border-t border-badger-100 pt-3">
      <span className="text-xs text-gray-600">Final decision</span>
      <DecisionBadge decision={decision} />
    </span>
  )
}

function LetterTags({ pastDossier }) {
  if (!pastDossier?.hasLetter && !pastDossier?.hasDissent) {
    return null
  }

  return (
    <span className="mt-3 flex flex-wrap gap-2 text-xs text-gray-600">
      {pastDossier.hasLetter ? <span className="rounded-lg bg-badger-50 px-2 py-1">Letter of recommendation</span> : null}
      {pastDossier.hasDissent ? <span className="rounded-lg bg-badger-50 px-2 py-1">Letter of dissent</span> : null}
    </span>
  )
}

function PastReviewCard({ review, pastDossiers, onOpen }) {
  const pastDossier = isAnnualReview(review) ? null : pastDossierForReview(review, pastDossiers)
  const decision = finalDecision(pastDossier)

  return (
    <OverviewCard
      title={`${reviewLabel(review.type, review.targetRank)} ${reviewYear(review)}`.trim()}
      text={`Started ${formatDate(review.dateStarted)}`}
      actionLabel="View review"
      onClick={() => onOpen(review)}
    >
      <LetterTags pastDossier={pastDossier} />
      {decision ? <DecisionRow decision={decision} /> : null}
    </OverviewCard>
  )
}

function DossierPastReviews({ reviews, pastDossiers, onOpenReview }) {
  const past = pastReviewsNewestFirst(reviews)

  return (
    <FacultyDrillIn>
      <h1 className="text-lg font-semibold text-badger-800">Past reviews</h1>
      <p className="mt-1 text-sm text-gray-600">Every review you have completed, newest first.</p>
      {past.length === 0 ? (
        <p className="mt-6 text-sm text-gray-500">No past reviews yet.</p>
      ) : (
        <div className="mt-6 grid auto-rows-fr gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {past.map((review) => (
            <PastReviewCard key={review.id} review={review} pastDossiers={pastDossiers} onOpen={onOpenReview} />
          ))}
        </div>
      )}
    </FacultyDrillIn>
  )
}

export default DossierPastReviews
