import { useState } from 'react'
import useStepDueDateChanges from '../../../hooks/admin/use-step-due-date-changes.js'
import DueDateForm from './due-date-form.jsx'
import { readableDate } from '../../../lib/admin/due-dates/due-date-text.js'
import DueInButton from './due-in-button.jsx'
import { STEP_DUE_DATES } from '../../../lib/admin/due-dates/step-due-dates.js'
import { SECONDARY_BUTTON } from '../../button-styles.js'

function dueCopy(due, isExtended) {
  if (!due) {
    return 'No due date set'
  }

  return `Due ${readableDate(due)}${isExtended ? ' (extended)' : ''}`
}

function StepDueDateControl({ row, reviewId, viewer, stepId, showDue = true, isDueInButton = false }) {
  const step = STEP_DUE_DATES[stepId]
  const change = useStepDueDateChanges(reviewId, viewer)
  const [isOpen, setIsOpen] = useState(false)
  const due = row.fetDeadlines?.[step.deadline] ?? ''
  const isExtended = Boolean(row.fetDueExtensions?.[step.deadline])

  return (
    <div className="grid gap-2">
      {isDueInButton ? (
        <DueInButton title={step.title} due={due} isExtended={isExtended} isDisabled={change.isPending}
          onClick={() => setIsOpen(true)} />
      ) : (
        <div className="flex flex-wrap items-center justify-end gap-x-3 gap-y-2">
          {showDue ? <p className="text-sm text-gray-700">{dueCopy(due, isExtended)}</p> : null}
          <button type="button" disabled={change.isPending} onClick={() => setIsOpen(true)} className={SECONDARY_BUTTON}>
            Change {step.title} due date
          </button>
        </div>
      )}
      {isOpen ? (
        <DueDateForm label={step.label} due={due} isExtended={isExtended} isBusy={change.isPending}
          onCancel={() => setIsOpen(false)}
          onSave={(value) => change.mutate([{ stepId, dueExtendedTo: value }], { onSuccess: () => setIsOpen(false) })} />
      ) : null}
      {change.isError ? <p role="alert" className="text-sm text-red-700">{change.error.message}</p> : null}
    </div>
  )
}

export default StepDueDateControl
