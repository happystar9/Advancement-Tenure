import { useState } from 'react'
import useDossierApproval from '../../hooks/admin/use-dossier-approval.js'
import useStepDueDateChanges from '../../hooks/admin/use-step-due-date-changes.js'
import { todayIso } from '../../lib/admin/due-dates/due-date-text.js'
import { STEP_DUE_DATES } from '../../lib/admin/due-dates/step-due-dates.js'
import { CARD_DUE_STEPS, isStepExtended, stepDue } from '../../lib/fet-progress/progress-due-steps.js'
import { SMALL_PRIMARY_BUTTON, XS_SECONDARY_BUTTON } from '../button-styles.js'

const FIELD_CLASS =
  'mt-1 block w-full rounded-lg border border-badger-200 px-2 py-1.5 text-sm text-gray-800 focus:border-badger-500 focus:outline-none'

function EditDueDateButton({ isOpen, onClick, label = 'Edit Due Date' }) {
  return (
    <button type="button" aria-expanded={isOpen} onClick={onClick} className={XS_SECONDARY_BUTTON}>
      {label}
    </button>
  )
}

function DueField({ title, value, isExtended, isBusy, onChange, onRemoveExtension }) {
  return (
    <div className="grid gap-1">
      <label className="text-xs font-medium text-badger-800">
        {title} due date{isExtended ? ' (extended)' : ''}
        <input type="date" min={todayIso()} value={value} onChange={(event) => onChange(event.target.value)}
          className={FIELD_CLASS} />
      </label>
      {isExtended ? (
        <button type="button" disabled={isBusy} onClick={onRemoveExtension} className={`${XS_SECONDARY_BUTTON} justify-self-start`}>
          Remove extension
        </button>
      ) : null}
    </div>
  )
}

function ProgressDueForm({ team, viewer, cardId, onClose }) {
  const stepIds = CARD_DUE_STEPS[cardId]
  const change = useStepDueDateChanges(String(team.reviewId), viewer)
  const [values, setValues] = useState(() => Object.fromEntries(stepIds.map((id) => [id, stepDue(team, id)])))

  const edits = stepIds
    .filter((id) => values[id] && values[id] !== stepDue(team, id))
    .map((id) => ({ stepId: id, dueExtendedTo: values[id] }))

  function save(changes) {
    change.mutate(changes, { onSuccess: onClose })
  }

  return (
    <div className="grid gap-3 rounded-xl border border-badger-100 bg-badger-50/60 p-3">
      {stepIds.map((stepId) => (
        <DueField key={stepId} title={STEP_DUE_DATES[stepId].title} value={values[stepId]} isExtended={isStepExtended(team, stepId)}
          isBusy={change.isPending}
          onChange={(value) => setValues({ ...values, [stepId]: value })}
          onRemoveExtension={() => save([{ stepId, dueExtendedTo: null }])} />
      ))}

      <div className="flex flex-wrap gap-2">
        <button type="button" disabled={change.isPending || !edits.length} onClick={() => save(edits)} className={SMALL_PRIMARY_BUTTON}>
          Save
        </button>
        <button type="button" disabled={change.isPending} onClick={onClose} className={XS_SECONDARY_BUTTON}>Cancel</button>
      </div>

      {change.isError ? <p role="alert" className="text-xs text-red-700">{change.error.message}</p> : null}
    </div>
  )
}

// Saves the same dossier extension the admin table's Dossier Submission control uses.
function DossierDueForm({ team, viewer, onClose }) {
  const { extend } = useDossierApproval(team.facultyId, viewer)
  const currentDue = team.deadlines?.dossierDue ?? ''
  const [value, setValue] = useState(currentDue)

  function save(dueExtendedTo) {
    extend.mutate(dueExtendedTo, { onSuccess: onClose })
  }

  return (
    <div className="grid gap-3 rounded-xl border border-badger-100 bg-badger-50/60 p-3">
      <DueField title="Dossier" value={value} isExtended={team.isDossierDueExtended} isBusy={extend.isPending}
        onChange={setValue} onRemoveExtension={() => save(null)} />

      <div className="flex flex-wrap gap-2">
        <button type="button" disabled={extend.isPending || !value || value === currentDue} onClick={() => save(value)}
          className={SMALL_PRIMARY_BUTTON}>
          Save
        </button>
        <button type="button" disabled={extend.isPending} onClick={onClose} className={XS_SECONDARY_BUTTON}>Cancel</button>
      </div>

      <p className="text-xs text-gray-500">Extending the date reopens a past-due dossier for editing.</p>
      {extend.isError ? <p role="alert" className="text-xs text-red-700">{extend.error.message}</p> : null}
    </div>
  )
}

export { DossierDueForm, EditDueDateButton, ProgressDueForm }
