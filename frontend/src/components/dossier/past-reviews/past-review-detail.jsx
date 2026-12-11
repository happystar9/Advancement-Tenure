import { formatDate } from '../../../lib/format-date.js'
import { FACULTY_PAGE_CLASS } from '../../landing/faculty-overview-back.jsx'
import LandingBackButton from '../../landing/landing-back-button.jsx'
import { DossierFileRow } from '../explorer/dossier-file-row.jsx'
import { countSectionItems, isAnnualReview, pastReviewsNewestFirst, reviewSections, reviewYear } from '../../../lib/dossier/past-reviews/past-review-docs.js'
import { reviewLabel } from '../../../lib/dossier/review-label.js'
import PastReviewHeader from './past-review-header.jsx'

const STEP_CLASS =
  'inline-flex cursor-pointer items-center gap-2 rounded-full border border-badger-200 bg-white px-4 py-2 text-sm font-semibold text-badger-700 hover:bg-badger-50 disabled:cursor-not-allowed disabled:opacity-40'

function StepButton({ review, direction, onOpen }) {
  const label = direction === 'older' ? 'Older' : 'Newer'
  const year = review ? reviewYear(review) : ''

  return (
    <button
      type="button"
      disabled={!review}
      onClick={() => onOpen(review)}
      aria-label={review ? `${label} review, ${year}` : `No ${label.toLowerCase()} review`}
      className={STEP_CLASS}
    >
      {direction === 'older' ? <StepArrow path="M15 18l-6-6 6-6" /> : null}
      {review ? year : label}
      {direction === 'newer' ? <StepArrow path="M9 6l6 6-6 6" /> : null}
    </button>
  )
}

function StepArrow({ path }) {
  return (
    <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
      <path d={path} />
    </svg>
  )
}

function SummaryStat({ label, value }) {
  return (
    <div className="flex flex-col gap-1 border-badger-100 px-5 py-4 not-first:border-t sm:not-first:border-t-0 sm:not-first:border-l">
      <p className="text-xs font-semibold tracking-wide text-gray-600 uppercase">{label}</p>
      <p className="text-lg font-bold text-badger-800">{value}</p>
    </div>
  )
}

function ReviewSection({ section }) {
  return (
    <section className="flex flex-col gap-2">
      <h2 className="text-xs font-semibold tracking-wide text-gray-600 uppercase">{section.name}</h2>
      <ul className="overflow-hidden rounded-2xl border border-badger-100 bg-white shadow-sm">
        {section.items.map((item, index) => (
          <DossierFileRow key={item.id} item={item} isFirst={index === 0} />
        ))}
      </ul>
    </section>
  )
}

function PastReviewDetail({ reviewId, reviews, categories, isLoadingFiles, onBack, onOpenReview }) {
  const past = pastReviewsNewestFirst(reviews).filter(isAnnualReview)
  const index = past.findIndex((review) => String(review.id) === String(reviewId))
  const review = past[index]

  if (!review) {
    return (
      <div className={FACULTY_PAGE_CLASS}>
        <LandingBackButton onClick={onBack} label="Back to past reviews" />
        <p className="text-sm text-gray-500">This review is not available.</p>
      </div>
    )
  }

  const sections = reviewSections(review, reviews, categories)
  const label = reviewLabel(review.type, review.targetRank)

  return (
    <div className={FACULTY_PAGE_CLASS}>
      <LandingBackButton onClick={onBack} label="Back to past reviews" />

      <PastReviewHeader
        title={`${label} review ${reviewYear(review)}`}
        aside={(
          <div className="flex gap-2">
            <StepButton review={past[index + 1]} direction="older" onOpen={onOpenReview} />
            <StepButton review={past[index - 1]} direction="newer" onOpen={onOpenReview} />
          </div>
        )}
      />

      <div className="grid overflow-hidden rounded-2xl border border-badger-100 bg-white shadow-sm sm:grid-cols-3">
        <SummaryStat label="Started" value={formatDate(review.dateStarted)} />
        <SummaryStat label="Due" value={formatDate(review.dateDue)} />
        <SummaryStat label="Documents" value={isLoadingFiles ? '-' : countSectionItems(sections)} />
      </div>

      {isLoadingFiles ? <p className="text-sm text-gray-500">Loading documents...</p> : null}
      {!isLoadingFiles && sections.length === 0 ? (
        <p className="text-sm text-gray-500">No documents were found for this review.</p>
      ) : null}
      {!isLoadingFiles && sections.length > 0 ? (
        <div className="grid gap-6 md:grid-cols-2">
          {sections.map((section) => (
            <ReviewSection key={section.id} section={section} />
          ))}
        </div>
      ) : null}
    </div>
  )
}

export default PastReviewDetail
