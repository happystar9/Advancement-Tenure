import { OBSERVATION_PREPARE_NOTICE } from '../../../lib/dossier/observation-prepare.js'

function ObservationPrepareNotice({ message = OBSERVATION_PREPARE_NOTICE }) {
  if (!message) {
    return null
  }

  return (
    <aside className="rounded-2xl bg-orange-50 px-4 py-3 text-sm text-badger-800 ring-1 ring-orange-200">
      <p>{message}</p>
    </aside>
  )
}

export default ObservationPrepareNotice
