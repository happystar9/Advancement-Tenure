import useFetTeamRow from '../../../hooks/admin/use-fet-team-row.js'
import { reviewIdFromRow } from '../../../lib/fet-forms/shared/form-review-helpers.js'
import DossierDueDateControl from './dossier-due-date-control.jsx'
import StepDueDateControl from './step-due-date-control.jsx'
import { STEP_DUE_DATES } from '../../../lib/admin/due-dates/step-due-dates.js'

function FetDueDatesSection({ tableId, openedRow, viewer }) {
  const row = useFetTeamRow(tableId, openedRow)
  const reviewId = reviewIdFromRow(row)

  return (
    <section className="mx-auto mt-6 grid w-full max-w-2xl gap-4 rounded-2xl bg-white p-6 shadow-sm ring-1 ring-badger-100">
      <div className="grid gap-1">
        <h2 className="text-lg font-semibold text-badger-800">Due dates</h2>
        <p className="text-sm text-gray-600">
          FET step deadlines for {row.name}. Dates come from the academic calendar unless extended here.
        </p>
      </div>

      {row.fetGroup === 'dossier' ? <DossierDueDateControl row={row} viewer={viewer} /> : null}
      {Object.keys(STEP_DUE_DATES).map((stepId) => (
        <StepDueDateControl key={stepId} row={row} reviewId={reviewId} viewer={viewer} stepId={stepId} isDueInButton />
      ))}
    </section>
  )
}

export default FetDueDatesSection
