import { useState } from 'react'
import { reviewIdFromRow } from '../../lib/fet-forms/shared/form-review-helpers.js'
import useComprehensiveReview from '../fet-forms/forms/use-comprehensive-review.js'
import useObservations from '../fet-forms/observation/use-observations.js'
import useLetterResponses from '../fet-forms/letter/use-letter-responses.js'
import useRecommendationLetter from '../fet-forms/letter/use-recommendation-letter.js'
import useAssignedReviews from '../fet-forms/page/use-assigned-reviews.js'
import useDocActions from '../docs/use-doc-actions.js'
import useViewer from '../login/use-viewer.js'
import useReviewTeam from './use-review-team.js'
import useFetWorkflow from '../fet-forms/page/use-fet-workflow.js'
import useTabAudit from '../table/use-tab-audit.js'
import {
  caseTabLabel,
  isLetterResponseRole,
  rowDetailReviewerName,
  teamForReview,
} from '../../lib/table/row-detail.js'

function initialTab(roleName, adminTab) {
  if (roleName === 'admin') {
    return adminTab
  }

  return isLetterResponseRole(roleName) ? 'letter' : 'faculty'
}

function useRowDetail(row, adminTab = 'faculty') {
  const viewer = useViewer()
  const { roleName, facultyId } = viewer
  const [activeTab, setActiveTab] = useState(() => initialTab(roleName, adminTab))
  const reviewId = reviewIdFromRow(row)
  const observations = useObservations(reviewId, viewer)
  const comprehensive = useComprehensiveReview(reviewId, viewer)
  const letter = useRecommendationLetter(reviewId, viewer)
  const letterResponses = useLetterResponses(reviewId, viewer)
  const assigned = useAssignedReviews(facultyId)
  const reviewTeam = useReviewTeam(reviewId, viewer)
  const { workflow } = useFetWorkflow(reviewId, '', viewer)
  const { previewDoc } = useDocActions()

  useTabAudit(activeTab, caseTabLabel(activeTab), { shouldSkipFirst: false })

  return {
    viewer,
    roleName,
    facultyId,
    activeTab,
    setActiveTab,
    reviewId,
    observations,
    comprehensive,
    memberChecks: workflow?.memberChecks ?? null,
    letterDocId: letter.record?.docId ?? null,
    letterResponses: letterResponses.responses ?? [],
    responsePeople: letterResponses.people,
    previewDoc,
    reviewType: row.reviewType || '',
    reviewTypeLabel: row.reviewTypeLabel || '',
    targetRank: row.targetRank || '',
    facultyName: row.name ?? 'Record',
    reviewerName: rowDetailReviewerName({
      assignedName: assigned.viewer?.name,
      roleName,
      row,
    }),
    team: reviewTeam ?? teamForReview(assigned.allTeams, reviewId),
    isResponseRole: isLetterResponseRole(roleName),
  }
}

export default useRowDetail
