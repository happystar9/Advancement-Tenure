import { useState } from 'react'
import FetDetailCard from '../fet-detail-card.jsx'
import DueStamp from '../due-stamp.jsx'
import LetterResponseSection from './letter-response-section.jsx'
import CandidateResponsePreview from './candidate-response-preview.jsx'
import { ReviewMaterials } from './candidate-response-materials.jsx'
import { PREVIEW_SECTIONS, openMaterialPreview } from '../../../lib/fet-forms/letter/candidate-response-navigation.js'
import LandingBackButton from '../../landing/landing-back-button.jsx'

const DEFAULT_TITLE = 'Respond to FET Letter of Recommendation'
const DEFAULT_DESCRIPTION =
  'Respond to the Faculty Evaluation Team recommendation. You may save a draft, attach supporting material, and submit when ready.'

// The candidate, chair, and dean all respond to the FET letter here. A&T reads it here before its interview.
// The candidate opens review materials in a new tab; the chair and dean open them in place.
function LetterResponseWorkspace({
  letter,
  responses,
  reviewObservations,
  reviewComprehensive,
  additionalReviews = [],
  facultyName,
  reviewType,
  onViewFile,
  initialSection = '',
  initialObservationId = '',
  viewer,
  eyebrow = '',
  dueDate,
  isDueOverdue = false,
  roles,
  variant,
  roleLabel,
  canRespond,
  shouldOpenMaterialsInNewTab = false,
  title = DEFAULT_TITLE,
  description = DEFAULT_DESCRIPTION,
  composer = null,
  dossier = null,
}) {
  const [inlinePreview, setInlinePreview] = useState(null)
  const preview = PREVIEW_SECTIONS.has(initialSection)
    ? { section: initialSection, itemId: initialObservationId }
    : inlinePreview

  function openPreview(section, itemId = '') {
    if (shouldOpenMaterialsInNewTab) {
      openMaterialPreview(section, itemId)
      return
    }

    setInlinePreview({ section, itemId })
  }

  if (preview?.section === 'dossier') {
    return (
      <div className="mt-8 grid gap-4">
        <LandingBackButton onClick={() => setInlinePreview(null)} label="Back to letter" />
        {dossier}
      </div>
    )
  }

  if (preview) {
    return (
      <div className="mt-8 grid gap-4">
        {inlinePreview ? (
          <LandingBackButton onClick={() => setInlinePreview(null)} label="Back to letter" />
        ) : null}
        <CandidateResponsePreview
          section={preview.section}
          observationId={preview.itemId}
          reviewObservations={reviewObservations}
          reviewComprehensive={reviewComprehensive}
          additionalReviews={additionalReviews}
          responses={responses}
          facultyName={facultyName}
          reviewType={reviewType}
          onViewFile={onViewFile}
          onBack={inlinePreview ? () => setInlinePreview(null) : undefined}
        />
      </div>
    )
  }

  return (
    <div className="mt-8 grid gap-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div className="min-w-0 flex-1">
          {eyebrow ? <p className="text-xs font-semibold text-gray-500">{eyebrow}</p> : null}
          <h1 className="text-2xl font-semibold text-badger-800">{title}</h1>
          <p className="mt-1 max-w-2xl text-sm text-gray-600">{description}</p>
        </div>
        <ReviewMaterials
          observations={reviewObservations}
          comprehensive={reviewComprehensive}
          additionalReviews={additionalReviews}
          onViewFile={onViewFile}
          onOpenPreview={openPreview}
          hasDossier={Boolean(dossier)}
        />
      </div>

      <FetDetailCard>
        <div className="grid gap-4 px-4 py-4">
          {dueDate ? (
            <DueStamp value={dueDate} isDone={Boolean(responses?.hasSubmitted)} isOverdue={isDueOverdue} />
          ) : null}
          <LetterResponseSection
            letter={letter}
            responses={responses}
            viewer={viewer}
            roles={roles}
            variant={variant}
            roleLabel={roleLabel}
            canRespond={canRespond}
            onViewFile={onViewFile}
            composer={composer} />
        </div>
      </FetDetailCard>
    </div>
  )
}

export default LetterResponseWorkspace
