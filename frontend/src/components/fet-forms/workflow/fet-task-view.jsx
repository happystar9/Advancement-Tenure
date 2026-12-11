import LandingBackButton from '../../landing/landing-back-button.jsx'
import { FACULTY_PAGE_CLASS } from '../../landing/faculty-overview-back.jsx'
import CandidateReviewHeader from '../faculty-review/candidate-review-header.jsx'
import FetReviewHeading from './fet-review-heading.jsx'
import FetTaskPage from './fet-task-page.jsx'
import { displayReviewType } from '../../../lib/dossier/review-label.js'

function FetTaskView({ view, team, viewer, paths, reviewerName, observations, comprehensive, previewDoc, onBack }) {
  const facultyName = team.faculty || 'Assigned review'
  const reviewTypeLabel = displayReviewType(team)

  return (
    <div className={FACULTY_PAGE_CLASS}>
      <LandingBackButton onClick={onBack} label="Back to review steps" />
      {view === 'letter' ? (
        <CandidateReviewHeader
          page="letter"
          facultyName={facultyName}
          reviewType={reviewTypeLabel}
          department={team.department}
          division={team.division}
        />
      ) : view !== 'comprehensive' ? (
        <FetReviewHeading
          facultyName={facultyName}
          reviewType={reviewTypeLabel}
          team={team}
        />
      ) : null}
      <FetTaskPage
        activeTile={view}
        facultyName={facultyName}
        reviewType={team.reviewType || ''}
        roleName={viewer.roleName}
        viewerFacultyId={viewer.facultyId}
        dossierPath={view === 'faculty' ? paths.observationPreparePath : paths.comprehensivePreparePath}
        observationsPath={paths.observationReviewPath}
        nextStepPath={view === 'faculty' ? paths.observationPath : paths.comprehensivePath}
        reviewerName={reviewerName}
        team={team}
        observations={observations}
        comprehensive={comprehensive}
        previewDoc={previewDoc}
      />
    </div>
  )
}

export default FetTaskView
