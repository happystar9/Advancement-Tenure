import { FacultyCard, ReviewingArrow, SideLabel } from '../fet-forms/workflow/fet-team-graphic.jsx'

const REVIEWER_CARD = 'flex h-14 w-36 flex-col justify-center rounded-xl border-2 bg-white px-3 text-center'

function reviewerTone(reviewer) {
  if (reviewer.isCurrent) {
    return 'border-badger-800 text-badger-800'
  }

  if (reviewer.isDone) {
    return 'border-green-300 text-badger-800'
  }

  return 'border-badger-200 text-badger-800'
}

function ChevronIcon() {
  return (
    <svg viewBox="0 0 16 16" className="h-3 w-3 shrink-0 text-gray-400" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M6 4l4 4-4 4" />
    </svg>
  )
}

function ReviewerCard({ reviewer }) {
  return (
    <div className={`${REVIEWER_CARD} ${reviewerTone(reviewer)}`} aria-current={reviewer.isCurrent ? 'step' : undefined}>
      <p className="truncate text-sm font-semibold leading-tight">{reviewer.name}</p>
      <p className={`mt-0.5 truncate text-[11px] font-medium leading-tight ${reviewer.isNegative ? 'text-red-700' : 'text-gray-500'}`}>
        {reviewer.label}
      </p>
    </div>
  )
}

function ReviewerChain({ reviewers }) {
  return (
    <ol className="flex flex-col items-center gap-2 sm:flex-row">
      {reviewers.map(function renderReviewer(reviewer, index) {
        return (
          <li key={reviewer.id} className="flex items-center gap-2">
            {index > 0 ? <ChevronIcon /> : null}
            <ReviewerCard reviewer={reviewer} />
          </li>
        )
      })}
    </ol>
  )
}

function AdminReviewersGraphic({ team, reviewers }) {
  return (
    <figure className="overflow-x-auto px-1">
      <figcaption className="sr-only">Administrative reviewers reviewing {team.faculty || 'a faculty member'}</figcaption>
      <header className="mb-4 text-center">
        <p className="text-lg font-semibold text-badger-800">Administrative review</p>
      </header>
      <div className="flex min-w-min flex-col items-center justify-center gap-4 lg:flex-row lg:items-start lg:gap-8">
        <section className="flex flex-col items-center lg:self-center">
          <SideLabel>Administrative reviewers</SideLabel>
          <ReviewerChain reviewers={reviewers} />
        </section>
        <ReviewingArrow />
        <section className="flex flex-col items-center lg:-ml-8">
          <SideLabel>Under review</SideLabel>
          <FacultyCard name={team.faculty} department={team.department} division={team.division} photoUrl={team.photoUrl} />
        </section>
      </div>
    </figure>
  )
}

export default AdminReviewersGraphic
