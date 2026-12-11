import useAdvancementPreference from '../../../hooks/dossier/use-advancement-preference.js'
import InfoButton from '../../info-button.jsx'

function AdvancementOptIn({ facultyId }) {
  const { isOwnDossier, preference, save } = useAdvancementPreference(facultyId)
  if (!isOwnDossier) return null
  if (preference.isPending) {
    return <p className="py-2 text-xs text-gray-500">Checking eligibility...</p>
  }
  if (preference.isError) {
    return (
      <div className="w-64 max-w-full text-xs">
        <p role="alert" className="text-red-700">Could not load your rank advancement preference.</p>
        <button type="button" onClick={() => preference.refetch()} className="mt-1 cursor-pointer text-badger-700 underline">Try again</button>
      </div>
    )
  }
  if (preference.data.isInReview || !preference.data.isEligible) return null

  const wantsAdvancement = preference.data.wantsAdvancement
  const status = wantsAdvancement === true
    ? 'Opted in for your next review'
    : wantsAdvancement === false ? 'Not applying at this time' : 'Choose for your next review'

  return (
    <section aria-labelledby="advancement-opt-in-title" className="max-w-full rounded-xl border border-badger-200 bg-white px-3 py-1">
      <div className="flex flex-wrap items-center gap-2">
        <label id="advancement-opt-in-title" htmlFor="advancement-preference" className="text-sm font-semibold text-badger-800">Rank advancement</label>
        <select
          id="advancement-preference"
          value={wantsAdvancement === true ? 'apply' : wantsAdvancement === false ? 'decline' : ''}
          disabled={save.isPending}
          onChange={(event) => save.mutate(event.target.value === 'apply')}
          className="h-7 cursor-pointer rounded-lg border border-badger-200 bg-white px-2 text-xs text-badger-800 focus:border-orange-500 focus:outline-none disabled:cursor-not-allowed disabled:opacity-50"
        >
          <option value="" disabled>Choose...</option>
          <option value="apply">I wish to apply</option>
          <option value="decline">Not at this time</option>
        </select>
        <InfoButton
          label="About rank advancement"
          title="Apply for rank advancement"
          text="Rank advancement is voluntary. Let your dean know whether you wish to apply for your next review. Your dean will confirm eligibility and arrange the review. You can change this choice until a review starts."
          panelClassName="w-64"
        />
      </div>
      <p role="status" className="sr-only">{save.isPending ? 'Saving preference...' : status}</p>
      {save.isError ? <p role="alert" className="mt-2 text-xs text-red-700">{save.error.message}</p> : null}
    </section>
  )
}

export default AdvancementOptIn
