import { useState } from 'react'
import { readableDate, todayIso } from '../../../lib/admin/due-dates/due-date-text.js'
import { PRIMARY_BUTTON, SECONDARY_BUTTON } from '../../button-styles.js'

const FIELD_CLASS =
  'rounded-lg border border-badger-200 px-3 py-2 text-sm text-gray-800 focus:border-badger-500 focus:outline-none'

function DueDateForm({ label, due, isExtended, isBusy, onCancel, onSave, note = '' }) {
  const [value, setValue] = useState(due)

  return (
    <div className="mt-4 flex flex-wrap items-end gap-2 rounded-xl border border-badger-100 bg-badger-50/60 p-4">
      <p className="w-full text-sm text-gray-700">
        <span className="font-medium text-badger-800">Current due date: </span>
        {due ? `${readableDate(due)}${isExtended ? ' (extended)' : ''}` : 'None set'}
      </p>
      <label className="text-sm font-medium text-badger-800">
        New {label} due date
        <input type="date" min={todayIso()} value={value}
          onChange={(event) => setValue(event.target.value)} className={`mt-1 block ${FIELD_CLASS}`} />
      </label>
      <button type="button" disabled={isBusy || !value} onClick={() => onSave(value)} className={PRIMARY_BUTTON}>
        Save
      </button>
      {isExtended ? (
        <button type="button" disabled={isBusy} onClick={() => onSave(null)} className={SECONDARY_BUTTON}>
          Remove extension
        </button>
      ) : null}
      <button type="button" disabled={isBusy} onClick={onCancel} className={SECONDARY_BUTTON}>Cancel</button>
      {note ? <p className="w-full text-xs text-gray-500">{note}</p> : null}
    </div>
  )
}

export default DueDateForm
