import { useState } from 'react'
import { displayReviewType } from '../../lib/dossier/review-label.js'
import useRowDetail from '../../hooks/row-detail/use-row-detail.js'
import AdminDossierReview from '../admin/admin-dossier-review.jsx'
import AdminForwardDetail from '../atc/admin-forward-detail.jsx'
import AtcReviewBody from '../atc/atc-review-body.jsx'
import AtcLetterResponse from '../atc/atc-letter-response.jsx'
import { profileTeam } from '../../lib/table/row-detail.js'
import { audienceForRole } from '../dossier/dossier-item-copy/index.js'
import FetFacultyInfo from '../fet-forms/faculty-review/fet-faculty-info.jsx'
import OpenFolderButton from '../docs/open-folder-button.jsx'
import { atcReviewSteps, currentAtcStep } from '../../lib/atc/atc-review-steps.js'
import { isAwaitingFet } from '../../lib/admin/aa-upload/aa-review-status.js'
import FacultyRecordSheet from '../admin/faculty-record/faculty-record-sheet.jsx'
import FacultyViewToggle from '../admin/faculty-record/faculty-view-toggle.jsx'
import LetterResponsePanel from '../fet-forms/letter/letter-response-panel.jsx'
import WorkflowPath from '../landing/workflow-path.jsx'
import FetRosterChips from './fet-roster-chips.jsx'
import RowDetailBody from './row-detail-body.jsx'
import { adminOpeningTab, currentTabFor, reviewSteps } from '../../lib/row-detail/row-detail-steps.js'

function fetTeamLine(row) {
  const lead = row.fetLead && row.fetLead !== '—' ? row.fetLead : 'None assigned'
  const members = row.fetTeam && row.fetTeam !== '—' ? row.fetTeam : 'None assigned'

  return `FET lead: ${lead} · Members: ${members}`
}

// The chair and dean only respond to the FET letter, so they get the same page the candidate responds on.
const LETTER_RESPONDER_ROLES = new Set(['department_chair', 'division_dean'])

// The Provost and President can open the review's SharePoint folder once the packet reaches them.
function canOpenReviewFolder(roleName, row) {
  return (roleName === 'provost' || roleName === 'president') && row.isAtForward
}

function RowDetail({ row, onClose, hasFacultyRecord = false, initialFacultyView = 'dossier', isForwarding = false }) {
  const detail = useRowDetail(row, adminOpeningTab(row))
  const [facultyView, setFacultyView] = useState(initialFacultyView)
  const showPacket = detail.roleName === 'admin'
  const [chosenAtcStep, setChosenAtcStep] = useState(null)

  if (detail.roleName === 'atc' && detail.reviewId) {
    return (
      <section>
        <LetterResponsePanel
          reviewId={detail.reviewId}
          viewer={detail.viewer}
          row={row}
          facultyName={detail.facultyName}
          onViewFile={detail.previewDoc}
          dueDate={row.due}
          isDueOverdue={Boolean(row.isDueOverdue)}
          title="A&T Interview and Letter"
          description="Read the FET letter and its responses before the interview, then add the optional A&T letter. An admin records the committee recommendation."
          composer={(
            <AtcLetterResponse row={row} reviewId={detail.reviewId} viewer={detail.viewer} onViewFile={detail.previewDoc} />
          )}
          dossier={(
            <FetFacultyInfo facultyId={row.facultyId ?? row.id} team={profileTeam(detail.team, row)}
              audience={audienceForRole(detail.roleName)} />
          )}
        />
      </section>
    )
  }

  if (detail.roleName === 'atc' || detail.roleName === 'provost' || detail.roleName === 'president') {
    const atcSteps = atcReviewSteps({ row, detail })
    const currentStep = currentAtcStep(atcSteps)
    const atcView = chosenAtcStep ?? currentStep

    return (
      <section>
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div><h1 className="text-lg font-semibold text-badger-800">{detail.facultyName}</h1>
            <p className="mt-1 text-sm text-gray-500">{displayReviewType(row) || 'Faculty review'}</p>
            <FetRosterChips row={row} /></div>
          {canOpenReviewFolder(detail.roleName, row) ? (
            <OpenFolderButton reviewId={detail.reviewId} viewer={detail.viewer} kind="review" />
          ) : null}
        </div>
        <WorkflowPath
          steps={atcSteps}
          activeId={atcView}
          onSelect={setChosenAtcStep}
          currentStepId={currentStep}
        />
        <div className="mt-8"><AtcReviewBody row={row} step={atcView} {...detail} /></div>
      </section>
    )
  }

  if (LETTER_RESPONDER_ROLES.has(detail.roleName) && detail.reviewId) {
    return (
      <section>
        <LetterResponsePanel
          reviewId={detail.reviewId}
          viewer={detail.viewer}
          row={row}
          facultyName={detail.facultyName}
          onViewFile={detail.previewDoc}
          dossier={(
            <FetFacultyInfo facultyId={row.facultyId ?? row.id} team={profileTeam(detail.team, row)}
              audience={audienceForRole(detail.roleName)} />
          )}
        />
      </section>
    )
  }

  if (detail.roleName === 'admin' && isForwarding) {
    return (
      <AdminForwardDetail row={row} detail={detail} fetTeamLine={fetTeamLine(row)} onClose={onClose}
        hasFacultyRecord={hasFacultyRecord} />
    )
  }

  if (detail.roleName === 'admin' && isAwaitingFet(row)) {
    return (
      <AdminDossierReview row={row} team={detail.team} viewer={detail.viewer} onDone={onClose}
        hasFacultyRecord={hasFacultyRecord} initialView={initialFacultyView} />
    )
  }

  return (
    <section>
      <div className="min-w-0">
        <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
          <h1 className="text-lg font-semibold text-badger-800">{detail.facultyName}</h1>
          {hasFacultyRecord ? <FacultyViewToggle view={facultyView} onChange={setFacultyView} /> : null}
        </div>
        <p className="mt-1 text-sm text-gray-500">{displayReviewType(row) || 'Faculty review'}</p>
      </div>
      {facultyView === 'record' ? (
        <div className="mt-5">
          <FacultyRecordSheet facultyId={row.facultyId ?? row.id} facultyName={detail.facultyName} viewer={detail.viewer} />
        </div>
      ) : (
        <>
          <WorkflowPath
            steps={reviewSteps({ row, isAdmin: detail.roleName === 'admin', showPacket, detail })}
            activeId={detail.activeTab}
            onSelect={detail.setActiveTab}
            currentStepId={currentTabFor(row, showPacket)}
          />
          <RowDetailBody
            row={row}
            {...detail}
          />
        </>
      )}
    </section>
  )
}

export default RowDetail
