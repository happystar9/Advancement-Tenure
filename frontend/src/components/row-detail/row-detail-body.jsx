import AdminPacket from '../packets/admin-packet.jsx'
import DossierApprovalActions from '../admin/dossier-approval-actions.jsx'
import StepDueDateControl from '../admin/due-dates/step-due-date-control.jsx'
import FetFacultyInfo from '../fet-forms/faculty-review/fet-faculty-info.jsx'
import LetterPanel from '../fet-forms/letter/letter-panel.jsx'
import LetterResponsePanel from '../fet-forms/letter/letter-response-panel.jsx'
import { profileTeam } from '../../lib/table/row-detail.js'
import { audienceForRole } from '../dossier/dossier-item-copy/index.js'
import { renderTask } from '../fet-forms/workflow/render-task.jsx'
import RowDetailEmpty from './row-detail-empty.jsx'
import { isStepDueOverdue, stepDueDate } from '../../lib/row-detail/row-detail-steps.js'

const FACULTY_SECTION_CLASS = 'mt-8'

function RowDetailBody({
  row,
  activeTab,
  reviewId,
  viewer,
  roleName,
  facultyId,
  facultyName,
  reviewerName,
  reviewType,
  team,
  isResponseRole,
  observations,
  comprehensive,
  previewDoc,
  letterDocId,
  letterResponses,
  responsePeople,
  memberChecks,
}) {
  if (activeTab === 'faculty') {
    const isAdmin = roleName === 'admin'

    return (
      <div className={FACULTY_SECTION_CLASS}>
        <FetFacultyInfo
          facultyId={row.facultyId ?? row.id}
          team={profileTeam(team, row)}
          showHeld={isAdmin}
          audience={audienceForRole(roleName)}
          dossierActions={isAdmin ? <DossierApprovalActions row={row} viewer={viewer} /> : null}
        />
      </div>
    )
  }

  if (!reviewId) {
    return (
      <div className="mt-8">
        <RowDetailEmpty title="No review on file." />
      </div>
    )
  }

  if (activeTab === 'packet') {
    const packet = {
      observations: observations.observations ?? [],
      observationChecks: memberChecks?.observation ?? [],
      comprehensive,
      letterDocId,
      responses: letterResponses,
      responsePeople,
    }

    return (
      <div className="mt-8 grid gap-4">
        <AdminPacket
          row={row}
          reviewId={reviewId}
          viewer={viewer}
          packet={packet}
          onViewFile={previewDoc}
          headerAction={roleName === 'admin'
            ? <StepDueDateControl row={row} reviewId={reviewId} viewer={viewer} stepId="packet" />
            : null}
        />
      </div>
    )
  }

  if (activeTab === 'letter') {
    return (
      <LetterTab
        reviewId={reviewId}
        viewer={viewer}
        row={row}
        isResponseRole={isResponseRole}
        roleName={roleName}
        facultyName={facultyName}
        previewDoc={previewDoc}
      />
    )
  }

  return (
    <div className="mt-8">
      {renderTask({
        activeForm: activeTab,
        facultyName,
        reviewerName,
        viewerFacultyId: facultyId,
        roleName,
        reviewType,
        team,
        observations,
        comprehensive,
        previewDoc,
        dueDate: stepDueDate(row, activeTab),
        isDueOverdue: isStepDueOverdue(row, activeTab),
        description: "",
      })}
    </div>
  )
}

function LetterTab({
  reviewId,
  viewer,
  row,
  isResponseRole,
  roleName,
  facultyName,
  previewDoc,
}) {
  if (!reviewId) {
    return (
      <div className="mt-8">
        <RowDetailEmpty title="No review on file." />
      </div>
    )
  }

  if (isResponseRole) {
    return (
      <LetterResponsePanel
        reviewId={reviewId}
        viewer={viewer}
        row={row}
        facultyName={facultyName}
        onViewFile={previewDoc} />
    )
  }

  return (
    <div className="mt-8">
      <LetterPanel
        reviewId={reviewId}
        viewer={viewer}
        facultyName={facultyName}
        dueDate={stepDueDate(row, 'letter')}
        isDueOverdue={isStepDueOverdue(row, 'letter')}
        onViewFile={previewDoc}
        headerAction={roleName === 'admin'
          ? <StepDueDateControl row={row} reviewId={reviewId} viewer={viewer} stepId="letter" showDue={false} />
          : null} />
    </div>
  )
}

export default RowDetailBody
