import { useMemo, useState } from 'react'
import { formCTypeLabel } from '../../../lib/fet-forms/form-c-types.js'
import { observationFormType } from '../../../lib/fet-forms/forms/form-c-payload.js'

function ResourcePill({ children, onClick, caption = '', disabled = false }) {
  return (
    <button
      type="button"
      disabled={disabled}
      onClick={onClick}
      className={`flex min-h-14 min-w-36 flex-col items-start justify-center rounded-2xl border-2 px-4 py-2 text-left shadow-sm transition focus:outline-none focus:ring-2 focus:ring-orange-400 ${disabled ? 'cursor-not-allowed border-gray-200 bg-gray-100 text-gray-400' : 'cursor-pointer border-badger-200 bg-white hover:border-badger-400 hover:bg-badger-50'}`}
    >
      <span className={`text-sm font-semibold ${disabled ? 'text-gray-400' : 'text-badger-800'}`}>{children}</span>
      {caption ? <span className={`mt-0.5 text-xs ${disabled ? 'text-gray-400' : 'text-gray-500'}`}>{caption}</span> : null}
    </button>
  )
}

function ObservationPicker({ observations, onSelect }) {
  const [selectedId, setSelectedId] = useState('')
  const options = useMemo(
    () => observations.map((item, index) => ({
      id: String(item.id),
      label: `${item.courseObserved || `Observation ${index + 1}`} · ${formCTypeLabel(observationFormType(item))}`,
    })),
    [observations],
  )

  return (
    <label className={`relative flex min-h-14 min-w-48 items-center rounded-2xl border-2 px-4 shadow-sm transition focus-within:ring-2 focus-within:ring-orange-400 ${options.length ? 'border-badger-200 bg-white hover:border-badger-400 hover:bg-badger-50' : 'cursor-not-allowed border-gray-200 bg-gray-100'}`}>
      <span className="sr-only">Choose a course observation</span>
      <span className="pointer-events-none absolute left-4 top-2 text-sm font-semibold text-badger-800">
        Course Observations
      </span>
      <select
        aria-label="Choose a course observation"
        value={selectedId}
        disabled={!options.length}
        onChange={(event) => {
          if (event.target.value) {
            const id = event.target.value
            setSelectedId('')
            onSelect(id)
          }
        }}
        className={`w-full appearance-none bg-transparent pt-4 pr-5 text-xs outline-none ${options.length ? 'cursor-pointer text-gray-500' : 'cursor-not-allowed text-gray-400'}`}
      >
        <option value="">{options.length ? 'Choose an observation' : 'None on file'}</option>
        {options.map((option) => (
          <option key={option.id} value={option.id}>{option.label}</option>
        ))}
      </select>
      <span className={`pointer-events-none absolute right-4 top-1/2 -translate-y-1/2 ${options.length ? 'text-badger-600' : 'text-gray-400'}`} aria-hidden="true">⌄</span>
    </label>
  )
}

function ReviewMaterials({
  observations,
  comprehensive,
  additionalReviews = [],
  onViewFile,
  onOpenPreview,
  hasDossier = false,
}) {
  return (
    <div aria-label="Review materials" className="flex flex-wrap items-stretch gap-3">
      {hasDossier ? (
        <ResourcePill caption="Faculty dossier" onClick={() => onOpenPreview('dossier')}>
          Dossier
        </ResourcePill>
      ) : null}
      <ObservationPicker
        observations={observations}
        onSelect={(id) => {
          const observation = observations.find((item) => String(item.id) === String(id))

          if (observation?.source === 'file' && observation.docId) {
            onViewFile(observation.docId)
            return
          }

          onOpenPreview('observation', id)
        }}
      />
      <ResourcePill
        disabled={!comprehensive}
        caption={comprehensive ? 'On file' : 'None on file'}
        onClick={() => {
          if (comprehensive?.source === 'file' && comprehensive.docId && additionalReviews.length === 0) {
            onViewFile(comprehensive.docId)
            return
          }

          onOpenPreview('comprehensive')
        }}
      >
        Comprehensive Review
      </ResourcePill>
      {additionalReviews.map((row) => (
        <ResourcePill
          key={row.id || row.ownerFacultyId}
          caption="On file"
          onClick={() => {
            if (row.source === 'file' && row.docId) {
              onViewFile(row.docId)
              return
            }

            onOpenPreview('comprehensive')
          }}
        >
          Additional review
          {row.ownerName ? ` · ${row.ownerName}` : ''}
        </ResourcePill>
      ))}
    </div>
  )
}

export {
  ReviewMaterials,
}
