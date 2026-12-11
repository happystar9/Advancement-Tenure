import useComprehensiveReview from '../forms/use-comprehensive-review.js'
import useLetterResponses from '../letter/use-letter-responses.js'
import useObservations from '../observation/use-observations.js'
import useFetWorkflow from './use-fet-workflow.js'
import { findLead } from '../../../lib/table/fet-roster.js'

function leadIdOf(team) {
  const lead = findLead(team)

  return lead ? String(lead.id) : ''
}

// Loads one team's FET work as its lead sees it, for deans and admins who are not on the team.
function useFetTeamProgress(team, viewer) {
  const reviewId = team ? String(team.reviewId) : ''
  const leadId = leadIdOf(team)
  const observations = useObservations(reviewId, viewer)
  const comprehensive = useComprehensiveReview(reviewId, viewer)
  const letterResponses = useLetterResponses(reviewId, viewer)
  const progress = useFetWorkflow(reviewId, leadId, viewer)

  return {
    currentStepId: leadId ? progress.workflow?.currentStepId ?? '' : '',
    workflow: progress.workflow,
    observations: observations.observations,
    comprehensive: comprehensive.record,
    responses: letterResponses.responses,
    responsePeople: letterResponses.people,
    isLoading: Boolean(reviewId) && (progress.isLoading || observations.isLoading || comprehensive.isLoading),
    hasError: observations.hasError || comprehensive.hasError || progress.hasError,
  }
}

export default useFetTeamProgress
