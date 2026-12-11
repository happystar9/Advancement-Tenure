import FetDetailCard from '../fet-detail-card.jsx'
import LetterResponseCard from './letter-response-card.jsx'
import ComprehensivePreview from '../comprehensive/comprehensive-preview.jsx'
import FORM_C_COMPONENTS from '../form-c/form-c-components.js'
import { findLetterResponse, responseHeading } from '../../../lib/fet-forms/letter/office-letter-sections.js'
import { observationFormType } from '../../../lib/fet-forms/forms/form-c-payload.js'
import { closeMaterialPreview } from '../../../lib/fet-forms/letter/candidate-response-navigation.js'
import { TEXT_BUTTON } from '../../button-styles.js'

function CandidateResponsePreview({
  section,
  observationId,
  reviewObservations,
  reviewComprehensive,
  additionalReviews = [],
  responses,
  facultyName,
  reviewType,
  onViewFile,
  onBack = closeMaterialPreview,
}) {
  const observation = reviewObservations.find((item) => String(item.id) === String(observationId))
  const title = section === 'observation'
    ? 'Course Observations'
    : section === 'comprehensive'
      ? 'Comprehensive Review'
      : responseHeading(section, responses.people?.[section])

  let content

  if (section === 'observation') {
    if (!observation) {
      content = <FetDetailCard><p className="px-4 py-4 text-sm text-gray-500">No course observation is on file.</p></FetDetailCard>
    } else if (observation.source === 'file' && observation.docId) {
      content = (
        <FetDetailCard>
          <div className="px-4 py-4">
            <p className="text-sm text-gray-600">This observation is an uploaded file.</p>
            <button type="button" onClick={() => onViewFile(observation.docId)} className={`${TEXT_BUTTON} mt-3`}>View file</button>
          </div>
        </FetDetailCard>
      )
    } else {
      const FormC = FORM_C_COMPONENTS[observationFormType(observation)]
      content = (
        <FormC
          facultyName={facultyName || 'this faculty member'}
          reviewerName={observation.observerName || ''}
          payload={observation.payload}
          isReadOnly
          hideBack
          onBack={onBack}
        />
      )
    }
  } else if (section === 'comprehensive') {
    content = (
      <ComprehensivePreview
        record={reviewComprehensive}
        additionalReviews={additionalReviews}
        facultyName={facultyName}
        reviewType={reviewType}
        onViewFile={onViewFile}
        onBack={onBack}
      />
    )
  } else {
    const item = findLetterResponse(responses.responses, section)
    content = (
      <LetterResponseCard role={section} item={item} personName={responses.people?.[section] || ''} onViewFile={onViewFile} />
    )
  }

  return (
    <div className="grid gap-5">
      <div>
        <h1 className="whitespace-pre-line text-2xl font-semibold text-badger-800">{title}</h1>
        <p className="mt-1 text-sm text-gray-500">Preview shared materials for this review.</p>
      </div>
      {content}
    </div>
  )
}

export default CandidateResponsePreview
