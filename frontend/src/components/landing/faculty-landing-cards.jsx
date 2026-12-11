import OverviewCard from '../admin/overview/overview-card.jsx'
import AdvancementEligibilityCard from './advancement-eligibility-card.jsx'
import LearnReviewsButton from './learn-reviews-button.jsx'
import FetsServedCard from './fets-served-card.jsx'
import useAdvancementPreference from '../../hooks/dossier/use-advancement-preference.js'

function FacultyLandingCards({
  showTutorial,
  hasActionPlan,
  hasPastReviews,
  dossierNotice = '',
  facultyId,
  rank,
  fetReviewTitle,
  onFetReview,
  onTraining,
  onNavigate,
}) {
  const { preference } = useAdvancementPreference(facultyId)
  const isHighestRank = Boolean(preference.data?.isHighestRank)

  return (
    <div className="grid auto-rows-fr gap-5 lg:auto-rows-[minmax(20rem,1fr)] sm:grid-cols-2 lg:grid-cols-3">
      <LearnReviewsButton showTutorial={showTutorial} onTraining={onTraining} />

      <OverviewCard
        title="Compile and Maintain Dossier"
        text="Keep your dossier current throughout the year. Add evidence as your work happens, then share it when a review begins."
        onClick={() => onNavigate('/home')}
      >
        {dossierNotice ? (
          <p role="status" className="mt-3 rounded-lg bg-amber-50 px-3 py-2 text-sm text-amber-800 ring-1 ring-amber-200">
            {dossierNotice}
          </p>
        ) : null}
      </OverviewCard>

      {hasActionPlan ? (
        <OverviewCard
          title="Action Plan"
          text="Review your current action plan."
          onClick={() => onNavigate('/home?view=action-plan')}
        />
      ) : null}

      {isHighestRank ? null : <AdvancementEligibilityCard facultyId={facultyId} rank={rank} />}

      {fetReviewTitle ? (
        <OverviewCard
          title="Your FET Review"
          text={fetReviewTitle}
          isHighlighted
          onClick={onFetReview}
        />
      ) : null}

      <FetsServedCard facultyId={facultyId} />

      {hasPastReviews ? (
        <OverviewCard
          title="View past reviews"
          text="See every review you have completed, its documents, and its final decision."
          onClick={() => onNavigate('/home?view=past-reviews')}
        />
      ) : null}
    </div>
  )
}

export default FacultyLandingCards
