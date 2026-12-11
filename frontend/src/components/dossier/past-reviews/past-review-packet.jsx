import { useState } from 'react'
import useComprehensiveReview from '../../../hooks/fet-forms/forms/use-comprehensive-review.js'
import useLetterResponses from '../../../hooks/fet-forms/letter/use-letter-responses.js'
import useObservations from '../../../hooks/fet-forms/observation/use-observations.js'
import useDocActions from '../../../hooks/docs/use-doc-actions.js'
import useViewer from '../../../hooks/login/use-viewer.js'
import LetterPanel from '../../fet-forms/letter/letter-panel.jsx'
import PacketOfficeResponses from '../../fet-forms/faculty-review/packet-office-responses.jsx'
import { renderTask } from '../../fet-forms/workflow/render-task.jsx'
import { FACULTY_PAGE_CLASS } from '../../landing/faculty-overview-back.jsx'
import LandingBackButton from '../../landing/landing-back-button.jsx'
import SectionTabs from '../../section-tabs.jsx'
import DecisionBadge from './decision-badge.jsx'
import DossierCopyWizard from '../copy/dossier-copy-wizard.jsx'
import DossierExplorer from '../explorer/dossier-explorer.jsx'
import { formatSubmittedAt } from '../../../lib/dossier/copy/past-dossier-copy.js'
import PastReviewHeader from './past-review-header.jsx'
import { reviewYear } from '../../../lib/dossier/past-reviews/past-review-docs.js'
import { finalDecision } from '../../../lib/dossier/past-reviews/past-review-outcome.js'
import { reviewLabel } from '../../../lib/dossier/review-label.js'
import { SECONDARY_BUTTON } from '../../button-styles.js'
import ProgressBar from '../../progress-bar.jsx'

const TABS = [
  { id: 'dossier', label: 'Dossier' },
  { id: 'comprehensive', label: 'Comprehensive review' },
  { id: 'observations', label: 'Observations' },
  { id: 'letter', label: 'FET letter and responses' },
]

function FinalDecision({ pastDossier }) {
  const decision = finalDecision(pastDossier)

  if (!decision) {
    return null
  }

  return (
    <p className="flex items-center gap-2 text-sm text-gray-600">
      Final decision
      <DecisionBadge decision={decision} />
    </p>
  )
}

function DossierTab({ facultyId, dossier, isLoading }) {
  const [isCopyOpen, setIsCopyOpen] = useState(false)

  if (isLoading) {
    return (
      <div>
        <p className="text-sm text-gray-500">Loading dossier...</p>
        <ProgressBar isActive label="Loading dossier" className="mt-2 w-full" />
      </div>
    )
  }

  if (!dossier) {
    return <p className="text-sm text-gray-500">The dossier for this review is not available.</p>
  }

  return (
    <div className="grid gap-4">
      <button
        type="button"
        onClick={() => setIsCopyOpen(true)}
        className={`${SECONDARY_BUTTON} w-fit`}
      >
        Copy files to current dossier
      </button>
      {isCopyOpen ? (
        <DossierCopyWizard
          facultyId={facultyId}
          initialDossierId={dossier.dossierId}
          title="Copy to current dossier"
          onClose={() => setIsCopyOpen(false)}
        />
      ) : null}
      <DossierExplorer
        categories={dossier.categories ?? []}
        isSubmitted
        canAdd={false}
        isReadOnly
        onAdd={null}
        onDeleteDoc={null}
        onDeleteFolder={null}
        onShare={null}
      />
    </div>
  )
}

function LetterResponsesFooter({ reviewId, viewer, onViewFile }) {
  const responses = useLetterResponses(reviewId, viewer)

  return (
    <div className="mt-6 border-t border-badger-100 pt-4">
      <h2 className="text-base font-semibold text-badger-800">Responses</h2>
      <div className="mt-3">
        {responses.isLoading ? <p className="text-sm text-gray-500">Loading responses...</p> : null}
        {responses.hasError ? <p className="text-sm text-red-700">Could not load letter responses.</p> : null}
        {!responses.isLoading && !responses.hasError ? (
          <PacketOfficeResponses responses={responses.responses} people={responses.people} onViewFile={onViewFile} />
        ) : null}
      </div>
    </div>
  )
}

function FormTab({ form, review, facultyName, viewer, previewDoc }) {
  const observations = useObservations(review.id, viewer)
  const comprehensive = useComprehensiveReview(review.id, viewer)

  return renderTask({
    activeForm: form,
    facultyName,
    reviewerName: '',
    viewerFacultyId: viewer.facultyId,
    roleName: viewer.roleName,
    reviewType: review.type,
    team: null,
    observations,
    comprehensive,
    previewDoc,
    dueDate: review.dateDue,
    description: form === 'observation' ? 'Submitted course observations for this review.' : '',
    observationBackLabel: 'Back to Course Observations',
  })
}

function TabBody({ tab, review, dossier, isLoadingDossier, facultyId, facultyName, viewer, previewDoc }) {
  if (tab === 'dossier') {
    return <DossierTab facultyId={facultyId} dossier={dossier} isLoading={isLoadingDossier} />
  }

  if (tab === 'comprehensive' || tab === 'observations') {
    return (
      <FormTab
        form={tab === 'comprehensive' ? 'comprehensive' : 'observation'}
        review={review}
        facultyName={facultyName}
        viewer={viewer}
        previewDoc={previewDoc}
      />
    )
  }

  return (
    <LetterPanel
      isReadOnly
      reviewId={review.id}
      viewer={viewer}
      facultyName={facultyName}
      dueDate={review.dateDue}
      onViewFile={previewDoc}
      showShare={false}
      footer={<LetterResponsesFooter reviewId={review.id} viewer={viewer} onViewFile={previewDoc} />}
    />
  )
}

function PastReviewPacket({ review, pastDossier, dossier, isLoadingDossier, facultyId, facultyName, onBack }) {
  const viewer = useViewer()
  const { previewDoc } = useDocActions()
  const [tab, setTab] = useState('dossier')

  return (
    <div className={FACULTY_PAGE_CLASS}>
      <LandingBackButton onClick={onBack} label="Back to past reviews" />

      <PastReviewHeader
        title={`${reviewLabel(review.type, review.targetRank)} review ${reviewYear(review)}`}
        subtitle={pastDossier?.submittedAt ? `Submitted ${formatSubmittedAt(pastDossier.submittedAt)}` : null}
        aside={<FinalDecision pastDossier={pastDossier} />}
      />

      <div>
        <SectionTabs tabs={TABS} activeId={tab} onChange={setTab} />
        <div className="mt-6">
          <TabBody
            tab={tab}
            review={review}
            dossier={dossier}
            isLoadingDossier={isLoadingDossier}
            facultyId={facultyId}
            facultyName={facultyName}
            viewer={viewer}
            previewDoc={previewDoc}
          />
        </div>
      </div>
    </div>
  )
}

export default PastReviewPacket
