import { useState } from 'react'
import FileUploadModal from '../../docs/file-upload-modal.jsx'
import { requireUploadFile } from '../../../lib/upload/file-upload-options.js'
import { formatLetterDate } from '../../../lib/fet-forms/letter/recommendation-letter.js'
import InfoButton from '../../info-button.jsx'
import { LETTER_ALLOWED_TYPES } from '../../../lib/fet-forms/shared/form-data.js'
import ExternalLinkIcon from '../../icons/external-link-icon.jsx'
import ConfirmDialog from '../../confirm-dialog.jsx'
import Pill from '../../pill.jsx'
import useConfirmAction from '../../../hooks/use-confirm-action.js'
import { viewerFacultyId } from '../../../lib/fet-forms/shared/acknowledgment.js'
import { FET_ROLES } from '../../../lib/login/role-path.js'
import { withRemovedLabel } from '../../../lib/fet-forms/shared/form-review-helpers.js'
import { TEXT_BUTTON } from '../../button-styles.js'

const DISSENT_INFO =
  'If you disagree with the letter of recommendation, you can upload your own. The team letter still stands. Disagreeing with the letter unlocks this option. Dissenting letters are included in the packet.'

function canManageDissent(viewer, isPacketClosed, isSent = false) {
  return FET_ROLES.has(viewer?.roleName) && !isPacketClosed && !isSent
}

function dissentOwnerId(row) {
  return String(row?.facultyId ?? row?.faculty_id ?? '').trim()
}

function isDissentOwner(row, viewer) {
  const ownerId = dissentOwnerId(row)
  const viewerId = viewerFacultyId(viewer)

  return Boolean(ownerId) && ownerId === viewerId
}

function ownDissent(dissentLetters, viewer) {
  return dissentLetters.find((row) => isDissentOwner(row, viewer)) || null
}

function DissentRow({ row, isSelf, canManage, onViewFile, onDelete }) {
  const uploadedAt = formatLetterDate(row.uploadedAt)

  return (
    <li className="flex items-center justify-between gap-3 rounded-xl border border-badger-100 bg-white px-4 py-3 text-sm">
      <span className="min-w-0">
        <span className="block truncate text-sm text-badger-800">
          Dissenting letter · {withRemovedLabel(row.name || 'FET member', row.isRemoved)}
        </span>
        <span className="mt-1 block text-[11px] text-gray-500">
          {uploadedAt ? `Uploaded PDF · ${uploadedAt}` : 'Uploaded PDF'}
        </span>
      </span>
      <span className="flex shrink-0 items-center gap-4">
        <Pill tone="greenSoft" size="md">
          Uploaded
        </Pill>
        <button
          type="button"
          onClick={() => onViewFile(row.docId)}
          className={TEXT_BUTTON}
        >
          View
        </button>
        {isSelf && canManage && onDelete ? (
          <button
            type="button"
            onClick={onDelete}
            className="cursor-pointer text-xs font-medium text-gray-500 underline hover:text-badger-700"
          >
            Delete
          </button>
        ) : null}
      </span>
    </li>
  )
}

function dissentBodyClass(includeChrome, isCompact) {
  if (isCompact) {
    return 'flex flex-wrap items-center gap-2'
  }

  return includeChrome ? 'mt-4' : ''
}

function DissentButton({ row, isSelf, canManage, onViewFile, onDelete }) {
  const uploadedAt = formatLetterDate(row.uploadedAt)
  const details = [withRemovedLabel(row.name || 'FET member', row.isRemoved), uploadedAt].filter(Boolean).join(' · ')

  return (
    <li className="flex items-center gap-2">
      <button
        type="button"
        onClick={() => onViewFile(row.docId)}
        className="inline-flex cursor-pointer items-center gap-3 rounded-xl bg-badger-50 px-4 py-2 text-left text-badger-800 ring-1 ring-badger-200 hover:bg-badger-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-orange-400"
      >
        <span>
          <span className="block text-sm font-semibold">Dissenting Letter</span>
          <span className="block text-[11px] text-gray-500">{details}</span>
        </span>
        <ExternalLinkIcon />
      </button>
      {isSelf && canManage && onDelete ? (
        <button
          type="button"
          onClick={onDelete}
          className="cursor-pointer text-xs font-medium text-gray-500 underline hover:text-badger-700"
        >
          Delete
        </button>
      ) : null}
    </li>
  )
}

function DissentStartActions({ onUpload, disabled = false, className = '' }) {
  return (
    <div className={`flex flex-wrap items-center gap-2 ${className}`}>
      <button
        type="button"
        disabled={disabled}
        onClick={onUpload}
        className="cursor-pointer rounded-xl bg-white px-4 py-2 text-sm font-semibold text-badger-700 ring-1 ring-badger-200 hover:bg-badger-50 disabled:cursor-not-allowed disabled:opacity-40"
      >
        Upload dissenting letter
      </button>
      <InfoButton
        label="About dissenting letter"
        title="Dissenting letter"
        text={DISSENT_INFO}
        opensRight
      />
    </div>
  )
}

function LetterDissent({
  dissentLetters = [],
  isPacketClosed = false,
  isSent = false,
  viewer,
  hasLetter = false,
  hasDisagreed = false,
  includeChrome = true,
  isCompact = false,
  onUpload,
  onDelete,
  onViewFile,
  isUploadOpen,
  onOpenUpload,
  onCloseUpload,
}) {
  const [isUploading, setIsUploading] = useState(false)
  const deleteConfirm = useConfirmAction(onDelete, 'Could not delete the letter of dissent.')
  const isWorking = isUploading || deleteConfirm.isPending
  const canWrite = hasDisagreed && canManageDissent(viewer, isPacketClosed, isSent)
  const canManage = canWrite && hasLetter
  const mine = ownDissent(dissentLetters, viewer)
  const canStart = canManage && !mine
  const hasCards = dissentLetters.length > 0
  const DissentItem = isCompact ? DissentButton : DissentRow

  if (!hasCards && !canWrite) {
    return null
  }

  async function handleAdd(payload) {
    setIsUploading(true)

    try {
      await onUpload(requireUploadFile(payload, 'Choose a PDF file.'))
      onCloseUpload()
    } finally {
      setIsUploading(false)
    }
  }

  function closeDelete() {
    if (isWorking) {
      return
    }

    deleteConfirm.close()
  }

  const body = (
    <>
      <div className={dissentBodyClass(includeChrome, isCompact)}>
        {hasCards ? (
          <ul className={isCompact ? 'flex flex-wrap items-center gap-2' : 'grid gap-2'}>
            {dissentLetters.map((row) => (
              <DissentItem
                key={`${row.facultyId}-${row.docId}`}
                row={row}
                isSelf={isDissentOwner(row, viewer)}
                canManage={canManage && isDissentOwner(row, viewer)}
                onViewFile={onViewFile}
                onDelete={deleteConfirm.open}
              />
            ))}
          </ul>
        ) : null}
        {canStart ? (
          <DissentStartActions
            onUpload={onOpenUpload}
            disabled={!hasLetter || isWorking}
            className={hasCards && !isCompact ? 'mt-3' : ''}
          />
        ) : null}
      </div>
      {deleteConfirm.isOpen ? (
        <ConfirmDialog
          title="Delete letter of dissent?"
          message="This removes your letter of dissent from this review."
          confirmLabel="Delete"
          pendingLabel="Deleting..."
          tone="danger"
          isPending={isWorking}
          errorMessage={deleteConfirm.errorMessage}
          onClose={closeDelete}
          onConfirm={() => deleteConfirm.confirm()}
        />
      ) : null}
      {isUploadOpen ? (
        <FileUploadModal
          title={mine ? 'Replace letter of dissent' : 'Upload dissenting letter'}
          description="Only PDF files are allowed. This letter is optional."
          allowedTypes={LETTER_ALLOWED_TYPES}
          onClose={onCloseUpload}
          onAdd={handleAdd}
        />
      ) : null}
    </>
  )

  if (!includeChrome) {
    return body
  }

  return (
    <div className="border-t border-badger-100 px-3 pb-3 pt-3">
      <h3 className="text-sm font-semibold text-badger-800">
        Dissenting letter <span className="font-normal text-gray-500">(optional)</span>
      </h3>
      <p className="mt-2 text-xs leading-relaxed text-gray-500">
        Upload your own letter if you disagree. The team letter of recommendation still stands.
      </p>
      {body}
    </div>
  )
}

export default LetterDissent
