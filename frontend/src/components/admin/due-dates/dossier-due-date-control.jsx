import { useState } from 'react'
import useDossierApproval from '../../../hooks/admin/use-dossier-approval.js'
import DueDateForm from './due-date-form.jsx'
import DueInButton from './due-in-button.jsx'
import { currentDossierDue } from '../../../lib/admin/due-dates/due-date-text.js'

function DossierDueDateControl({ row, viewer }) {
  const { extend } = useDossierApproval(row.facultyId, viewer)
  const [isOpen, setIsOpen] = useState(false)
  const due = currentDossierDue(row)
  const isExtended = Boolean(row.dueExtendedTo)

  return (
    <div className="grid gap-2">
      <DueInButton title="Dossier Submission" due={due} isExtended={isExtended} isDisabled={extend.isPending}
        onClick={() => setIsOpen(true)} />
      {isOpen ? (
        <DueDateForm label="dossier submission" due={due} isExtended={isExtended} isBusy={extend.isPending}
          onCancel={() => setIsOpen(false)}
          onSave={(value) => extend.mutate(value, { onSuccess: () => setIsOpen(false) })}
          note="Extending the date reopens a past-due dossier for editing." />
      ) : null}
      {extend.isError ? <p role="alert" className="text-sm text-red-700">{extend.error.message}</p> : null}
    </div>
  )
}

export default DossierDueDateControl
