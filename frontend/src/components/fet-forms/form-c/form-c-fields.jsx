import ShortPrompt from './short-prompt.jsx'
import CriterionCard from '../online-form/criterion-card.jsx'
import FormCHeader from './form-c-header.jsx'
import { patchObservationCriterion } from '../../../lib/fet-forms/forms/online-form-state.js'
import { pickObservedCourse } from '../../../lib/fet-forms/observation/observed-course-options.js'

function FormCFields({
  content,
  form,
  reviewerName,
  isReadOnly,
  warnings,
  courseOptions = [],
  onChange,
  evidence = [],
  onAddEvidence,
  onRemoveEvidence,
  onViewEvidence,
}) {
  return (
    <>
      <p className="my-5 text-xs leading-5 text-gray-600">{content.intro}</p>
      <FormCHeader
        variant={content.headerVariant}
        values={form}
        reviewerName={reviewerName}
        isReadOnly={isReadOnly}
        warnings={warnings}
        courseOptions={courseOptions}
        onChange={(field, value) => onChange((current) => ({ ...current, [field]: value }))}
        onCourseChange={(value) => onChange((current) =>
          pickObservedCourse(current, value, courseOptions, content.headerVariant === 'class'))}
      />
      <div className="mt-5 grid gap-5">
        {content.criteria.map((item, index) => (
          <CriterionCard
            key={item.number}
            number={item.number}
            title={item.title}
            observation
            evidenceLabel={content.evidenceLabel}
            evidence={form.criteria[index].moments}
            comments={form.criteria[index].comments}
            rating={form.criteria[index].rating}
            isReadOnly={isReadOnly}
            isRequired
            isInvalid={Boolean(warnings?.ratings?.[index])}
            isEvidenceInvalid={Boolean(warnings?.moments?.[index])}
            cardId={`criterion-${index}`}
            evidenceId={`criterion-${index}-evidence`}
            evidenceFiles={evidence.filter((file) => file.criterionIndex === index)}
            onAddEvidence={onAddEvidence ? (file) => onAddEvidence(index, file) : undefined}
            onRemoveEvidence={onRemoveEvidence}
            onViewEvidence={onViewEvidence}
            onChange={(next) =>
              onChange((current) => patchObservationCriterion(current, index, next))
            }
          />
        ))}
      </div>
      <div className="mt-5 grid gap-5">
        {content.prompts.map((prompt) => (
          <ShortPrompt
            key={prompt.key}
            title={prompt.title}
            value={form[prompt.key]}
            isReadOnly={isReadOnly}
            isRequired={prompt.key !== 'additionalComments'}
            isInvalid={Boolean(warnings?.prompts?.[prompt.key])}
            inputId={`prompt-${prompt.key}`}
            onChange={(value) =>
              onChange((current) => ({ ...current, [prompt.key]: value }))
            }
          />
        ))}
      </div>
    </>
  )
}

export default FormCFields
