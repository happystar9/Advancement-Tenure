import { REVIEW_SECTIONS } from '../../../lib/fet-forms/shared/form-data.js'
import useActiveReviewCriterion from '../../../hooks/fet-forms/forms/use-active-review-criterion.js'
import {
  criterionProgress,
  reviewCriterionId,
  scrollToCriterion,
  scrollToSection,
  sectionProgress,
} from '../../../lib/fet-forms/forms/online-form-state.js'

const CRITERION_TONE = {
  complete: 'bg-green-500 text-white hover:bg-green-600',
  partial: 'bg-orange-400 text-white hover:bg-orange-500',
  idle: 'bg-white text-badger-700 hover:bg-badger-50',
}

function sectionSurfaceClass(isCurrent) {
  return isCurrent ? 'bg-blue-50' : 'bg-white'
}

function sectionLabelClass(isCurrent) {
  if (isCurrent) return 'text-blue-700'

  return 'text-badger-800'
}

function progressLabel(status) {
  if (status === 'complete') return 'complete'
  if (status === 'partial') return 'in progress'

  return 'not started'
}

function CriterionMark({ sectionId, sectionTitle, index, title, status, isActive }) {
  return (
    <button
      type="button"
      title={title}
      aria-current={isActive ? 'location' : undefined}
      aria-label={`${sectionTitle} criterion ${index + 1}, ${progressLabel(status)}`}
      onClick={() => scrollToCriterion(sectionId, index)}
      className={`relative h-4 min-w-0 flex-1 cursor-pointer text-[10px] font-semibold focus-visible:z-10 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-badger-500 ${CRITERION_TONE[status]} ${
        isActive ? 'z-10 ring-2 ring-inset ring-blue-500' : ''
      }`}
    >
      {index + 1}
    </button>
  )
}

function ReviewSectionGroup({ section, items, activeId }) {
  const status = sectionProgress(items)
  const isCurrent = items.some((_, index) => activeId === reviewCriterionId(section.id, index))
  const completeCount = items.filter((item) => criterionProgress(item) === 'complete').length

  return (
    <div
      style={{ flex: items.length }}
      className={`flex min-w-0 flex-col ${sectionSurfaceClass(isCurrent)}`}
    >
      <button
        type="button"
        onClick={() => scrollToSection(section.id)}
        className={`cursor-pointer px-1 pt-0.5 pb-0.5 text-center text-[10px] leading-none font-semibold focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-badger-500 ${sectionLabelClass(isCurrent)}`}
      >
        {section.title}
        <span className="sr-only">
          {`, ${isCurrent ? 'current section, ' : ''}${progressLabel(status)}, ${completeCount} of ${items.length} complete`}
        </span>
      </button>
      <div className="flex divide-x divide-black/10 border-t border-badger-200">
        {section.items.map((title, index) => (
          <CriterionMark
            key={title}
            sectionId={section.id}
            sectionTitle={section.title}
            index={index}
            title={title}
            status={criterionProgress(items[index])}
            isActive={activeId === reviewCriterionId(section.id, index)}
          />
        ))}
      </div>
    </div>
  )
}

function ReviewSectionNav({ form }) {
  const activeId = useActiveReviewCriterion()

  return (
    <nav aria-label="Comprehensive review sections">
      <div className="flex overflow-hidden rounded-lg border border-badger-300 bg-white divide-x-2 divide-badger-300">
        {REVIEW_SECTIONS.map((section) => (
          <ReviewSectionGroup
            key={section.id}
            section={section}
            items={form?.criteria?.[section.id] || []}
            activeId={activeId}
          />
        ))}
      </div>
    </nav>
  )
}

export default ReviewSectionNav
