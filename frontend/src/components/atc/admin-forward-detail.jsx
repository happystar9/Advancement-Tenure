import { useState } from 'react'
import { displayReviewType } from '../../lib/dossier/review-label.js'
import FacultyRecordSheet from '../admin/faculty-record/faculty-record-sheet.jsx'
import FacultyViewToggle from '../admin/faculty-record/faculty-view-toggle.jsx'
import WorkflowPath from '../landing/workflow-path.jsx'
import AdminAtActions from './admin-at-actions.jsx'
import AtcReviewBody from './atc-review-body.jsx'
import { adminForwardSteps } from '../../lib/atc/atc-review-steps.js'

function ForwardCard({ row, detail, onClose }) {
  return (
    <div className="rounded-2xl border border-badger-100 bg-white px-5 py-5 shadow-sm">
      <h2 className="text-lg font-semibold text-badger-800">Record A&amp;T Recommendation and Forward to Provost</h2>
      <p className="mt-2 text-sm text-gray-600">
        Record the recommendation the A&amp;T committee made in its meeting. The packet goes to the Provost and
        President with it, whether it is recommend or don&rsquo;t recommend.
      </p>
      <AdminAtActions row={row} reviewId={detail.reviewId} viewer={detail.viewer} onDone={onClose} />
    </div>
  )
}

// Admins read the full packet the way A&T sees it, then record the A&T recommendation and forward it from the last step.
function AdminForwardDetail({ row, detail, fetTeamLine, onClose, hasFacultyRecord = false }) {
  const [activeStep, setActiveStep] = useState('forward')
  const [facultyView, setFacultyView] = useState('dossier')
  const steps = adminForwardSteps({ row, detail })

  return (
    <section>
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
        <h1 className="text-lg font-semibold text-badger-800">{detail.facultyName}</h1>
        {hasFacultyRecord ? <FacultyViewToggle view={facultyView} onChange={setFacultyView} firstLabel="Packet" /> : null}
      </div>
      <p className="mt-1 text-sm text-gray-500">{displayReviewType(row) || 'Faculty review'}</p>
      <p className="mt-1 text-sm text-gray-500">{fetTeamLine}</p>
      {facultyView === 'record' ? (
        <div className="mt-5">
          <FacultyRecordSheet facultyId={row.facultyId ?? row.id} facultyName={detail.facultyName} viewer={detail.viewer} />
        </div>
      ) : (
        <>
          <WorkflowPath
            steps={steps}
            activeId={activeStep}
            onSelect={setActiveStep}
            currentStepId={row.isAtForward ? '' : 'forward'}
          />
          <div className="mt-8">
            {activeStep === 'forward'
              ? <ForwardCard row={row} detail={detail} onClose={onClose} />
              : <AtcReviewBody row={row} step={activeStep} {...detail} />}
          </div>
        </>
      )}
    </section>
  )
}

export default AdminForwardDetail
