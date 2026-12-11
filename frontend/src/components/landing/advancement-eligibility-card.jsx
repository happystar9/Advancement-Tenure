import { useState } from 'react'
import FileDialog from '../docs/file-dialog.jsx'
import { PRIMARY_BUTTON, SECONDARY_BUTTON } from '../button-styles.js'
import AdvancementTimeline from './advancement-timeline.jsx'
import useAdvancementPreference from '../../hooks/dossier/use-advancement-preference.js'

const CARD = {
  eligible: 'border-green-400 bg-green-50',
  pending: 'border-badger-400 bg-orange-50',
  waiting: 'border-gray-100 bg-white',
  unavailable: 'border-gray-100 bg-white',
}

const HEADLINE = {
  eligible: 'Eligible now',
  pending: 'Application submitted',
  waiting: 'Not eligible yet',
  unavailable: 'Not eligible',
}

function AdvancementEligibilityCard({ facultyId, rank }) {
  const { isOwnDossier, preference, save } = useAdvancementPreference(facultyId)
  const [isConfirmOpen, setIsConfirmOpen] = useState(false)

  const data = preference.data
  const isHighestRank = Boolean(data?.isHighestRank)

  function confirmApplication() {
    setIsConfirmOpen(false)
    save.mutate(true)
  }

  if (!isOwnDossier) {
    return null
  }

  const status = data?.status || 'waiting'
  const tone = data ? CARD[status] || CARD.waiting : CARD.waiting
  const titleTone = status === 'eligible' || status === 'pending' || isHighestRank ? 'text-badger-800' : 'text-gray-400'
  const headline = isHighestRank ? 'Highest rank reached' : HEADLINE[status] || 'Eligibility review'
  const rankLabel = data?.currentRankLabel || rank

  return (
    <div className={`rounded-2xl border-2 p-6 shadow-inner ${tone}`}>
      <div className="flex items-center justify-between gap-3">
        <p className="text-sm font-semibold uppercase tracking-wide text-gray-400">
          Advancement eligibility
        </p>
        {preference.isError ? null : <AdvancementTimeline status={status} timeline={data?.timeline} />}
      </div>
      <p className={`mt-2 text-2xl font-semibold ${titleTone}`}>
        {preference.isPending ? 'Checking eligibility' : headline}
      </p>
      <p className="mt-2 text-sm text-gray-500">
        Current rank: <strong className="font-semibold text-gray-700">{rankLabel}</strong>
        {data?.rankSince ? ` since ${data.rankSince}` : null}
      </p>
      {data?.targetRankLabel ? (
        <p className="mt-2 text-sm text-gray-500">
          {status === 'waiting' ? 'Next rank' : 'Applying for'}:{' '}
          <strong className="font-semibold text-gray-700">{data.targetRankLabel}</strong>
        </p>
      ) : null}
      {data?.reason ? (
        <p className="mt-2 text-sm text-gray-600">
          <span className="font-semibold text-gray-700">Why: </span>
          {data.reason}
        </p>
      ) : null}
      <p className="mt-2 text-sm text-gray-600">
        {preference.isError
          ? 'Could not load advancement eligibility.'
          : data?.message || 'Checking how close you are to the next rank.'}
      </p>
      {preference.isError ? (
        <button
          type="button"
          onClick={() => preference.refetch()}
          className="mt-3 cursor-pointer text-sm font-semibold text-badger-700 underline"
        >
          Try again
        </button>
      ) : null}
      {status === 'eligible' ? (
        <button
          type="button"
          onClick={() => setIsConfirmOpen(true)}
          disabled={save.isPending}
          className={`${PRIMARY_BUTTON} mt-4`}
        >
          {save.isPending ? 'Submitting application...' : 'Apply for Advancement'}
        </button>
      ) : null}
      {isConfirmOpen ? (
        <FileDialog title="Apply for advancement" onClose={() => setIsConfirmOpen(false)}>
          <p className="mt-3 text-sm text-gray-600">Are you sure you want to apply for advancement?</p>
          <div className="mt-4 flex justify-end gap-2">
            <button
              type="button"
              onClick={confirmApplication}
              className={PRIMARY_BUTTON}
            >
              Apply
            </button>
            <button
              type="button"
              onClick={() => setIsConfirmOpen(false)}
              className={SECONDARY_BUTTON}
            >
              Cancel
            </button>
          </div>
        </FileDialog>
      ) : null}
      {save.isError ? (
        <p role="alert" className="mt-2 text-sm text-red-700">{save.error.message}</p>
      ) : null}
    </div>
  )
}

export default AdvancementEligibilityCard
