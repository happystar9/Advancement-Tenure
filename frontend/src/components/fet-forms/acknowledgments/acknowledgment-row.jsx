import { useState } from 'react'
import {
  acknowledgmentStatusLabel,
  acknowledgmentStatusTone,
} from '../../../lib/fet-forms/shared/acknowledgment.js'
import { formatLetterDate } from '../../../lib/fet-forms/letter/recommendation-letter.js'

const SELECTED_AGREE =
  'cursor-pointer rounded-xl bg-badger-500 px-3 py-1 text-xs font-semibold text-white disabled:opacity-100'
const SELECTED_DISAGREE =
  'cursor-pointer rounded-xl bg-red-700 px-3 py-1 text-xs font-semibold text-white disabled:opacity-100'
const OUTLINE =
  'cursor-pointer rounded-xl border border-badger-200 bg-white px-3 py-1 text-xs font-semibold text-badger-700 hover:bg-badger-50 disabled:opacity-50'

const TEXT_BUTTON =
  'cursor-pointer text-xs font-semibold text-badger-600 hover:text-badger-800 hover:underline disabled:opacity-50'

const CHIP_TONES = {
  agreed: 'bg-green-50 text-green-800 ring-green-200',
  disagreed: 'bg-red-50 text-red-800 ring-red-200',
  pending: 'bg-amber-50 text-amber-800 ring-amber-200',
  unready: 'bg-gray-100 text-gray-600 ring-gray-200',
}

function chipTone(status, isReady) {
  if (status === 'agreed' || status === 'acknowledged') {
    return CHIP_TONES.agreed
  }

  if (status === 'disagreed') {
    return CHIP_TONES.disagreed
  }

  return isReady ? CHIP_TONES.pending : CHIP_TONES.unready
}

function hasRespondedStatus(status) {
  return status === 'agreed' || status === 'acknowledged' || status === 'disagreed'
}

function EditStanceButton({ onEdit, isBusy }) {
  return (
    <button
      type="button"
      disabled={isBusy}
      onClick={onEdit}
      className={`ml-2 ${TEXT_BUTTON}`}
    >
      Edit agreement
    </button>
  )
}

function StanceButtons({ onSave, onCancel, isBusy, status, isEditing, className = 'mt-2' }) {
  const isAgreed = status === 'agreed' || status === 'acknowledged'
  const isDisagreed = status === 'disagreed'

  return (
    <div className={`flex flex-wrap items-center gap-2 ${className}`}>
      <button
        type="button"
        disabled={isBusy || isAgreed}
        onClick={() => onSave({ status: 'agreed' })}
        className={isAgreed ? SELECTED_AGREE : OUTLINE}
      >
        Agree
      </button>
      <button
        type="button"
        disabled={isBusy || isDisagreed}
        onClick={() => onSave({ status: 'disagreed' })}
        className={isDisagreed ? SELECTED_DISAGREE : OUTLINE}
      >
        Disagree
      </button>
      {isEditing ? (
        <button type="button" disabled={isBusy} onClick={onCancel} className={TEXT_BUTTON}>
          Cancel
        </button>
      ) : null}
      {isBusy ? <span role="status" className="self-center text-xs text-gray-500">Saving...</span> : null}
    </div>
  )
}

function AcknowledgmentRow({
  row,
  isReady,
  unreadyLabel,
  showAcknowledge,
  onSave,
  isBusy = false,
  isCompact = false,
}) {
  const [isEditing, setIsEditing] = useState(false)
  const decidedAt = formatLetterDate(row.decidedAt)
  const statusLabel = acknowledgmentStatusLabel(row.status, decidedAt, isReady, unreadyLabel, row.isAccessEnded)
  const statusTone = acknowledgmentStatusTone(row.status, isReady)
  const hasResponded = hasRespondedStatus(row.status)
  const shouldShowEdit = showAcknowledge && hasResponded && !isEditing
  const shouldShowButtons = showAcknowledge && (!hasResponded || isEditing)

  function saveStance(payload) {
    setIsEditing(false)
    onSave(payload)
  }

  const editButton = shouldShowEdit ? (
    <EditStanceButton onEdit={() => setIsEditing(true)} isBusy={isBusy} />
  ) : null

  function stanceButtons(className) {
    if (!shouldShowButtons) {
      return null
    }

    return (
      <StanceButtons
        onSave={saveStance}
        onCancel={() => setIsEditing(false)}
        isBusy={isBusy}
        status={row.status}
        isEditing={isEditing}
        className={className}
      />
    )
  }

  if (isCompact) {
    return (
      <li className="flex min-w-0 flex-wrap items-center gap-2">
        <span
          className={`rounded-xl px-3 py-1.5 text-xs leading-tight ring-1 ${chipTone(row.status, isReady)}`}
        >
          <span className="block">
            <span className="font-semibold">{row.name}</span>
            {row.role ? <span className="ml-1 opacity-80">{row.role}</span> : null}
          </span>
          <span className="mt-0.5 block text-[11px]">{statusLabel}</span>
        </span>
        {editButton}
        {stanceButtons('ml-1')}
      </li>
    )
  }

  return (
    <li className="min-w-0">
      <p className="truncate text-sm font-medium text-badger-800">
        {row.name}
        {row.role ? (
          <span className="ml-1 font-normal text-gray-500">{row.role}</span>
        ) : null}
      </p>
      <p className={`mt-0.5 text-xs ${statusTone}`}>
        {statusLabel}
        {editButton}
      </p>
      {stanceButtons('mt-2')}
    </li>
  )
}

export default AcknowledgmentRow
