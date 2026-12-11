import { useEffect } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import useDossier from '../hooks/dossier/use-dossier.js'
import useFacultyPerson from '../hooks/people/use-faculty-person.js'
import { hasActionPlanFiles } from '../lib/dossier/dossier-walk-groups.js'
import { pastReviewsNewestFirst } from '../lib/dossier/past-reviews/past-review-docs.js'
import useFacultyLanding from '../hooks/landing/use-faculty-landing.js'
import FacultyLandingCards from '../components/landing/faculty-landing-cards.jsx'
import AdvancementRankPopover from '../components/landing/advancement-rank-popover.jsx'
import FetReviewFlow from '../components/landing/fet-review-flow.jsx'
import SkipTrainingModal from '../components/landing/skip-training-modal.jsx'
import ReturnedDossierDialog from '../components/dossier/walk/returned-dossier-dialog.jsx'
import useReturnedDossierNotice from '../hooks/dossier/use-returned-dossier-notice.js'
import DueStamp from '../components/fet-forms/due-stamp.jsx'
import { PAGE_SHELL_CLASS } from '../components/landing/faculty-overview-back.jsx'
import { SECONDARY_BUTTON } from '../components/button-styles.js'
import { OVERVIEW_TIMELINE, isTimelineOverview } from '../lib/landing/landing-params.js'
import nextDossierDue from '../lib/landing/dossier-due-date.js'
import dossierLockNotice from '../lib/landing/dossier-lock-notice.js'
import { currentReview, currentReviewType, reviewLabel } from '../lib/dossier/review-label.js'
import useViewer from '../hooks/login/use-viewer.js'

function reviewTitle(reviews) {
  const current = currentReview(reviews)

  if (!current?.type) {
    return 'Your Review'
  }

  return `Your ${reviewLabel(current.type, current.targetRank)} Review`
}

function FacultyLandingPage() {
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const viewer = useViewer()
  const facultyId = viewer.facultyId
  const { showTutorial, setShowTutorial, skipModal, openTraining, go, skipTutorial, dismissSkipModal, goToTraining } = useFacultyLanding(navigate, facultyId, searchParams)
  const personQuery = useFacultyPerson(facultyId)
  const person = personQuery.data || null
  const showReviewFlow = isTimelineOverview(searchParams)

  function setShowReviewFlow(shouldShow) {
    const next = new URLSearchParams(searchParams)

    if (shouldShow) {
      next.set('overview', OVERVIEW_TIMELINE)
    } else {
      next.delete('overview')
    }

    setSearchParams(next, { replace: true })
  }

  const dossier = useDossier(facultyId)
  const hasActionPlan = hasActionPlanFiles(dossier.categories)
  const hasPastReviews = pastReviewsNewestFirst(dossier.reviews).length > 0
  const hasActiveReview = Boolean(dossier.hasFet)
  const due = nextDossierDue(person, dossier)
  const returnedNotice = useReturnedDossierNotice(facultyId, dossier)

  function openReturnedDossier() {
    returnedNotice.dismiss()
    go('/home')
  }

  useEffect(() => {
    if (!personQuery.data) {
      return
    }

    setShowTutorial(!personQuery.data.trainingCompleted)
  }, [personQuery.data, setShowTutorial])

  const rank = person?.rank || person?.academicRank
    ? String(person.rank || person.academicRank).replace(/\b\w/g, (letter) => letter.toUpperCase())
    : 'Rank not available'
  const facultyName = [person?.firstName, person?.lastName].filter(Boolean).join(' ') || dossier.facultyName || ''

  return (
    <div className={PAGE_SHELL_CLASS}>
      {dossier.isLoading ? null : (
        <>
          {!showReviewFlow ? <div className="mb-5 flex flex-wrap items-center gap-3">
            <button
              type="button"
              onClick={() => setShowReviewFlow(true)}
              className={SECONDARY_BUTTON}
            >
              View Review Timeline
            </button>
            <div>
              {due.date ? <DueStamp value={due.date} isDone={Boolean(dossier.submittedAt)} isOverdue={due.isOverdue} /> : null}
              {due.label ? <p className="mt-1 text-sm text-gray-600">{due.label}</p> : null}
              {hasActiveReview ? (
                <p className="mt-1 text-sm text-gray-600">Your Faculty Evaluation Team has been assigned.</p>
              ) : null}
            </div>
            <AdvancementRankPopover facultyId={facultyId} rank={rank} />
          </div> : null}
          {showReviewFlow ? (
            <FetReviewFlow
              title={hasActiveReview ? reviewTitle(dossier.reviews) : 'Review timeline'}
              team={{
                faculty: facultyName,
                photoUrl: person?.photoUrl,
                department: person?.department,
                division: person?.division,
                reviewType: currentReviewType(dossier.reviews),
                targetRank: currentReview(dossier.reviews)?.targetRank,
                roster: dossier.fetTeam,
                deadlines: dossier.deadlines,
              }}
              onDashboard={() => setShowReviewFlow(false)}
              isReadOnly={!hasActiveReview}
              steps={dossier.reviewSteps ?? []}
              stepActions={{
                'prepare-dossier': () => go('/home'),
                'respond-lor': () => go('/home?view=fet-letter'),
              }}
              hasActionPlan={hasActionPlan}
              onActionPlan={() => go('/home?view=action-plan')}
              showTutorial={showTutorial}
              onTraining={openTraining}
            />
          ) : (
            <FacultyLandingCards
              showTutorial={showTutorial}
              hasActionPlan={hasActionPlan}
              hasPastReviews={hasPastReviews}
              dossierNotice={dossierLockNotice({
                needsAaReview: dossier.needsAaReview,
                aaStatus: dossier.aaStatus,
                editDue: dossier.walk?.editDue,
              })}
              facultyId={facultyId}
              rank={rank}
              fetReviewTitle={hasActiveReview ? reviewTitle(dossier.reviews) : ''}
              onFetReview={() => setShowReviewFlow(true)}
              onTraining={openTraining}
              onNavigate={go}
            />
          )}
        </>
      )}
      {skipModal ? <SkipTrainingModal onGoToTraining={goToTraining} onSkip={skipTutorial} onClose={dismissSkipModal} /> : null}
      {returnedNotice.isOpen && !skipModal ? (
        <ReturnedDossierDialog
          messages={dossier.aaReturnNotes}
          editDue={dossier.walk?.editDue || ''}
          onClose={returnedNotice.dismiss}
          onOpenDossier={openReturnedDossier}
        />
      ) : null}
    </div>
  )
}

export default FacultyLandingPage
