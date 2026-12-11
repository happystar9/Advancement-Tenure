import { useState } from 'react'
import FetFacultyInfo from '../fet-forms/faculty-review/fet-faculty-info.jsx'
import { profileTeam } from '../../lib/table/row-detail.js'
import { needsAaReview } from '../../lib/admin/aa-upload/aa-review-status.js'
import FetDetailCard from '../fet-forms/fet-detail-card.jsx'
import DossierApprovalActions from './dossier-approval-actions.jsx'
import FacultyRecordSheet from './faculty-record/faculty-record-sheet.jsx'
import FacultyViewToggle from './faculty-record/faculty-view-toggle.jsx'
import { AA_UPLOAD_SECTIONS } from '../../lib/admin/aa-upload/aa-upload-sections.js'
import AaUploadButton from './aa-upload/aa-upload-button.jsx'
import { SECONDARY_BUTTON } from '../button-styles.js'
import { dossierDueCopy } from '../../lib/admin/due-dates/due-date-text.js'

function MissingMouNotice({ row, viewer, onUploaded }) {
  return (
    <div className="mb-3 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-orange-300 bg-orange-50 p-4">
      <div>
        <p className="text-sm font-semibold text-orange-800">No MOU/LOA attached</p>
        <p className="text-sm text-orange-700">This dossier has no MOU/LOA yet. Upload one here before approving it.</p>
      </div>
      <AaUploadButton section={AA_UPLOAD_SECTIONS.mou} row={row} viewer={viewer} onUploaded={onUploaded} />
    </div>
  )
}

// Annual Evaluations and MOUs/LOAs are Academic Affairs sections, so they upload through their own dialogs.
function AdminUploadButtons({ row, viewer, onUploaded }) {
  return (
    <>
      <AaUploadButton section={AA_UPLOAD_SECTIONS.annual} row={row} viewer={viewer} onUploaded={onUploaded}
        className={SECONDARY_BUTTON} />
      <AaUploadButton section={AA_UPLOAD_SECTIONS.mou} row={row} viewer={viewer} onUploaded={onUploaded}
        className={SECONDARY_BUTTON} />
    </>
  )
}

function AdminDossierReview({ row, team, viewer, onDone, hasFacultyRecord = false, initialView = 'dossier' }) {
  const [uploadCount, setUploadCount] = useState(0)
  const [view, setView] = useState(initialView)
  const facultyId = row.facultyId ?? row.id
  const isMissingMou = row.hasMou === false && uploadCount === 0
  const countUpload = () => setUploadCount((count) => count + 1)
  const mouNotice = isMissingMou ? <MissingMouNotice row={row} viewer={viewer} onUploaded={countUpload} /> : null
  const viewToggle = hasFacultyRecord ? <FacultyViewToggle view={view} onChange={setView} /> : null

  return (
    <section>
      {needsAaReview(row) ? null : mouNotice}
      <FetDetailCard className="mt-4">
        <div className="px-4 py-3">
          <DossierApprovalActions row={row} viewer={viewer} onDone={onDone} notice={mouNotice}
            extraActions={<AdminUploadButtons row={row} viewer={viewer} onUploaded={countUpload} />} />
        </div>
      </FetDetailCard>
      <div className="mt-5">
        {view === 'record' ? (
          <FacultyRecordSheet facultyId={facultyId} facultyName={row.name} viewer={viewer} nameExtra={viewToggle} />
        ) : (
          <FetFacultyInfo
            key={`${facultyId}-${uploadCount}`}
            layout="page"
            hasProfileInDossier
            canEdit
            dossierNote={<p className="text-sm text-gray-600">{dossierDueCopy(row)}</p>}
            nameExtra={viewToggle}
            facultyId={facultyId}
            team={profileTeam(team, row)}
            audience="admin"
          />
        )}
      </div>
    </section>
  )
}

export default AdminDossierReview
