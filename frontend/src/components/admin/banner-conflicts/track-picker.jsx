import { useState } from 'react'
import useFacultyTrack from '../../../hooks/admin/use-faculty-track.js'
import { SECONDARY_BUTTON } from '../../../lib/admin/banner-conflicts/banner-conflict-format.js'

const SELECT_CLASS = 'cursor-pointer rounded-lg border border-gray-300 p-1 text-sm font-normal'

function TrackPicker({ facultyId, personName, currentTrack, trackChoices }) {
  const [track, setTrack] = useState(currentTrack)
  const save = useFacultyTrack()
  const isUnchanged = track === currentTrack

  if (!facultyId || trackChoices.length === 0) {
    return null
  }

  return (
    <div className="grid gap-1">
      <div className="flex flex-wrap items-center gap-2">
        <label className="flex items-center gap-2 text-xs font-medium text-gray-700">
          Track
          <select
            aria-label={`Track for ${personName}`}
            value={track}
            onChange={(event) => setTrack(event.target.value)}
            className={SELECT_CLASS}
          >
            {!currentTrack && <option value="">No track</option>}
            {trackChoices.map((choice) => <option key={choice} value={choice}>{choice}</option>)}
          </select>
        </label>
        <button
          type="button"
          disabled={!track || isUnchanged || save.isPending}
          onClick={() => save.mutate({ facultyId, tenureStatus: track })}
          className={SECONDARY_BUTTON}
        >
          {save.isPending ? 'Saving...' : 'Save track'}
        </button>
      </div>
      {save.isError && <p role="alert" className="text-xs text-red-700">{save.error.message}</p>}
    </div>
  )
}

export default TrackPicker
