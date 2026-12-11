import CriterionCard from './criterion-card.jsx'
import { REVIEW_SECTIONS } from '../../../lib/fet-forms/shared/form-data.js'
import { patchReviewCriterion, reviewCriterionId } from '../../../lib/fet-forms/forms/online-form-state.js'

function ratedCount(items) {
  return items.filter((item) => item?.impression).length
}

function FormSections({ form, isReadOnly, warnings, onChange }) {
  return (
    <div className="mt-5 grid gap-5">
      <p className="text-xs text-red-700">Fields marked with * are required to submit.</p>
      {REVIEW_SECTIONS.map((section) => {
        const items = form?.criteria?.[section.id] || []
        const total = section.items.length
        const rated = ratedCount(items)

        return (
          <div key={section.id} id={`review-section-${section.id}`} className="scroll-mt-32">
            <h2 className="mb-4 text-center text-sm font-semibold text-badger-800">
              {section.title}
              <span className="ml-2 font-medium text-gray-500">
                {rated} of {total} rated
              </span>
            </h2>
            <div className="grid gap-4">
              {section.items.map((title, index) => (
                <CriterionCard
                  key={title}
                  number={index + 1}
                  title={title}
                  evidence={items[index]?.evidence}
                  comments={items[index]?.comments}
                  rating={items[index]?.impression}
                  isReadOnly={isReadOnly}
                  isRequired
                  isInvalid={Boolean(warnings?.[section.id]?.[index]?.rating)}
                  isEvidenceInvalid={Boolean(warnings?.[section.id]?.[index]?.evidence)}
                  cardId={reviewCriterionId(section.id, index)}
                  evidenceId={`review-criterion-${section.id}-${index}-evidence`}
                  onChange={(next) =>
                    onChange((current) =>
                      patchReviewCriterion(current, section.id, index, next),
                    )
                  }
                />
              ))}
            </div>
          </div>
        )
      })}
    </div>
  )
}

export default FormSections
