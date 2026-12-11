import { useState } from 'react'
import { formatDateTime } from '../../../lib/format-date.js'

function sentLine(message) {
  const sentAt = formatDateTime(message.sentAt)

  return message.sentBy ? `${sentAt} by ${message.sentBy}` : sentAt
}

function buttonClass(isSelected) {
  const base = 'cursor-pointer rounded-lg border px-3 py-1 text-xs font-semibold'

  return isSelected
    ? `${base} border-red-700 bg-red-700 text-white`
    : `${base} border-red-200 bg-white text-red-800 hover:bg-red-100`
}

function MessageButtons({ count, shown, onSelect }) {
  const numbers = Array.from({ length: count }, (_, index) => index + 1)

  return (
    <div role="group" aria-label="Returned dossier messages" className="mb-2 flex flex-wrap gap-2">
      {numbers.map((number) => (
        <button
          key={number}
          type="button"
          aria-pressed={number === shown}
          onClick={() => onSelect(number)}
          className={buttonClass(number === shown)}
        >
          {number === count ? `${number} Latest` : number}
        </button>
      ))}
    </div>
  )
}

function ReturnMessageList({ messages = [], className = '' }) {
  const [selected, setSelected] = useState(null)
  const count = messages.length

  if (!count) {
    return null
  }

  const shown = selected && selected <= count ? selected : count
  const message = messages[count - shown]

  return (
    <div className={className}>
      {count > 1 ? <MessageButtons count={count} shown={shown} onSelect={setSelected} /> : null}
      <div className="max-h-64 overflow-y-auto rounded-lg border border-red-200 bg-white px-3 py-2">
        <p className="text-xs text-gray-500">{sentLine(message)}</p>
        <p className="mt-1 whitespace-pre-line break-words text-sm text-gray-800">{message.note}</p>
      </div>
    </div>
  )
}

export default ReturnMessageList
