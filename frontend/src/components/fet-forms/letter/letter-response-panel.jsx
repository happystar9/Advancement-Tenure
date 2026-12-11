import useRecommendationLetter from '../../../hooks/fet-forms/letter/use-recommendation-letter.js'
import useLetterResponses from '../../../hooks/fet-forms/letter/use-letter-responses.js'
import useComprehensiveReview from '../../../hooks/fet-forms/forms/use-comprehensive-review.js'
import useObservations from '../../../hooks/fet-forms/observation/use-observations.js'
import {
  RESPONSE_ROLES,
  otherResponseRoles,
  ownAuthorRole,
  responseRoleName,
} from '../../../lib/fet-forms/letter/office-letter-sections.js'
import LetterResponseWorkspace from './letter-response-workspace.jsx'
import { displayReviewType, reviewLabel } from '../../../lib/dossier/review-label.js'
import { responseDueOverdue } from '../../../lib/fet-forms/letter/letter-response.js'

function submittedObservations(observations) {
  return (observations ?? []).filter(function isSubmitted(item) {
    return item.status === 'submitted'
  })
}

function submittedComprehensive(record) {
  if (record?.status === 'submitted') {
    return record
  }

  return null
}

function LetterResponsePanel({
  reviewId,
  viewer,
  row,
  onViewFile,
  facultyName = '',
  reviewType = '',
  targetRank = '',
  isReadOnly = false,
  initialSection = '',
  initialObservationId = '',
  dueDate = '',
  isDueOverdue = false,
  title,
  description,
  composer = null,
  dossier = null,
}) {
  const letter = useRecommendationLetter(reviewId, viewer)
  const responses = useLetterResponses(reviewId, viewer)
  const observations = useObservations(reviewId, viewer)
  const comprehensive = useComprehensiveReview(reviewId, viewer)
  const isCandidate = viewer.roleName === 'faculty_member'
  const ownRole = ownAuthorRole(viewer.roleName)
  const canRespond = Boolean(ownRole) && !isReadOnly
  const typeLabel = displayReviewType(row) || reviewLabel(reviewType, targetRank)

  return (
    <LetterResponseWorkspace
      letter={letter}
      responses={responses}
      reviewObservations={submittedObservations(observations.observations)}
      reviewComprehensive={submittedComprehensive(comprehensive.record)}
      additionalReviews={(comprehensive.additionalReviews ?? []).filter((item) => item.status === 'submitted')}
      facultyName={facultyName}
      reviewType={typeLabel}
      onViewFile={onViewFile}
      initialSection={initialSection}
      initialObservationId={initialObservationId}
      viewer={viewer}
      eyebrow={isCandidate ? '' : [facultyName, typeLabel].filter(Boolean).join(' · ')}
      dueDate={dueDate || responses.dueAt || row?.due}
      isDueOverdue={responseDueOverdue({ dueDate, isDueOverdue, responses, row })}
      roles={canRespond ? otherResponseRoles(ownRole) : RESPONSE_ROLES}
      variant={isCandidate ? 'faculty' : 'office'}
      roleLabel={responseRoleName(ownRole)}
      canRespond={canRespond}
      shouldOpenMaterialsInNewTab={isCandidate}
      title={title}
      description={description}
      composer={composer}
      dossier={dossier}
    />
  )
}

export default LetterResponsePanel
