import SectionTitleHeader from '../section-title-header.jsx'
import FormStartActions from '../form-start-actions.jsx'
import { FORM_C_TYPES } from '../../../lib/fet-forms/form-c-types.js'
import { comprehensiveProcessLine } from '../../../lib/fet-forms/forms/form-d-acknowledgment.js'
import { PRIMARY_BUTTON, SECONDARY_BUTTON } from '../../button-styles.js'
import { COMPREHENSIVE_INFO_BUTTON } from '../../../lib/fet-forms/comprehensive-info.js'

const OBSERVATION_INFO =
  'A course observation (Form C) is a snapshot of one class, not the whole teaching record. Each FET member observes at least one class. Use Form C1 for face-to-face, C2 for online, and C3 for IVC (Interactive Video Class). If the candidate teaches in more than one medium, observe different courses and different mediums. Observations eventually go to the candidate, chair, and dean with Form D and the Letter of Recommendation.'

const OBSERVATION_INFO_BUTTON = {
  label: 'About course observations',
  title: 'Course observations',
  text: OBSERVATION_INFO,
}

function StartActions({ isObservation, record, canSubmitDraft, onModeChange, onSubmitReview }) {
  if (isObservation) {
    return (
      <div className="flex flex-wrap gap-2">
        {FORM_C_TYPES.map((item) => (
          <button
            key={item.id}
            type="button"
            onClick={() => onModeChange(item.id)}
            className={PRIMARY_BUTTON}
          >
            {item.buttonLabel}
          </button>
        ))}
        <button type="button" onClick={() => onModeChange('upload')} className={SECONDARY_BUTTON}>
          Upload PDF
        </button>
      </div>
    )
  }

  return (
    <FormStartActions
      fillLabel={record ? 'Continue online' : 'Fill out online'}
      onFill={() => onModeChange('online')}
      onUpload={() => onModeChange('upload')}
      className="flex flex-wrap gap-2"
    >
      {canSubmitDraft ? (
        <button type="button" onClick={onSubmitReview} className={SECONDARY_BUTTON}>
          Submit review
        </button>
      ) : null}
    </FormStartActions>
  )
}

function FormLandingHeader({
  isObservation,
  description,
  showFetProcess,
  isSubmitted,
  allMembersAcknowledged,
  record,
  dueDate,
  isDueOverdue = false,
  emptyCopy,
  canStart,
  canSubmitDraft,
  onModeChange,
  onSubmitReview,
}) {
  return (
    <div className="grid gap-1">
      <SectionTitleHeader
        title={isObservation ? 'Course Observations' : 'Comprehensive Review (Form D)'}
        info={isObservation ? OBSERVATION_INFO_BUTTON : COMPREHENSIVE_INFO_BUTTON}
        dueDate={dueDate}
        isDueOverdue={isDueOverdue}
        isDone={Boolean(isSubmitted)}
        actions={canStart ? (
          <StartActions
            isObservation={isObservation}
            record={record}
            canSubmitDraft={canSubmitDraft}
            onModeChange={onModeChange}
            onSubmitReview={onSubmitReview}
          />
        ) : null}
        isInline
      />
      {isObservation && description ? (
        <p className="max-w-3xl text-sm leading-relaxed text-gray-600">{description}</p>
      ) : null}
      {showFetProcess ? (
        <p className="max-w-3xl text-xs leading-relaxed text-gray-500">
          {comprehensiveProcessLine({
            isSubmitted,
            allMembersAcknowledged,
          })}
        </p>
      ) : null}
      {!isObservation && !record ? (
        <p className="text-xs text-gray-500">
          {emptyCopy || 'Fill out Form D online, or upload a completed PDF.'}
        </p>
      ) : null}
    </div>
  )
}

export default FormLandingHeader
