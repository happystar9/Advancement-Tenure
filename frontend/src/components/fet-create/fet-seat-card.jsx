import PersonCombobox from '../person-combobox/person-combobox.jsx'
import { CheckIcon, CrossIcon } from './fet-icons.jsx'
import { teamCountLabel } from '../../lib/fet-create/fet-team-count.js'

function SeatBadge({ number, isFilled }) {
  if (isFilled) {
    return (
      <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-green-700 text-white">
        <CheckIcon />
      </span>
    )
  }

  return (
    <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-badger-100 text-xs font-semibold text-badger-700">
      {number}
    </span>
  )
}

function FetSeatCard({ inputId, number, label, hint, options, value, onChange, onRemove, rosterIds, groupFor = null, subgroupFor = null }) {
  const isFilled = Boolean(value)
  const selectedPerson = options.find((person) => String(person.id) === String(value))
  const isRequired = number !== undefined
  const cardTone = isRequired && isFilled
    ? 'border-green-300 bg-green-50'
    : 'border-badger-200 bg-white'

  return (
    <div className={`flex items-center gap-3 rounded-xl border p-3 ${cardTone}`}>
      {isRequired ? <SeatBadge number={number} isFilled={isFilled} /> : null}

      <div className="min-w-0 flex-1">
        <label htmlFor={inputId} className="mb-1 flex flex-wrap items-baseline gap-x-1.5 text-sm">
          <span className="font-semibold text-badger-800">{label}</span>
          {hint ? (
            <span className={`text-xs ${isFilled ? 'text-green-700' : 'text-gray-500'}`}>{hint}</span>
          ) : null}
        </label>
        <PersonCombobox
          inputId={inputId}
          options={options}
          valueId={value}
          onChange={onChange}
          placeholder="Type a name, department, or division"
          groupFor={groupFor}
          subgroupFor={subgroupFor}
          renderMeta={(person) => (
            <span className="shrink-0 text-xs text-gray-500">{teamCountLabel(person, rosterIds)}</span>
          )}
        />
        {selectedPerson ? (
          <p className="mt-1 text-xs text-gray-500">{teamCountLabel(selectedPerson, rosterIds)}</p>
        ) : null}
      </div>

      {onRemove ? (
        <button
          type="button"
          onClick={onRemove}
          aria-label={`Remove ${label.toLowerCase()}`}
          className="mt-5 shrink-0 cursor-pointer rounded-lg p-1.5 text-gray-500 hover:bg-badger-50 hover:text-badger-800"
        >
          <CrossIcon className="h-4 w-4" />
        </button>
      ) : null}
    </div>
  )
}

export default FetSeatCard
