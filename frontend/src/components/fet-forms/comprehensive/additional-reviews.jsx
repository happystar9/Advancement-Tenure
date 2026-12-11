import useConfirmAction from '../../../hooks/use-confirm-action.js'
import ConfirmDialog from '../../confirm-dialog.jsx'
import InfoButton from '../../info-button.jsx'
import { viewerFacultyId } from '../../../lib/fet-forms/forms/form-d-acknowledgment.js'
import { withRemovedLabel } from '../../../lib/fet-forms/shared/form-review-helpers.js'
import FormRecordRow from '../form-landing/form-record-row.jsx'
import { openRecord } from '../../../lib/fet-forms/open-record.js'

const ADDITIONAL_INFO =
  'If you disagree with the group comprehensive review, you can fill out or upload your own. The group Form D still stands. Disagreeing with the group review unlocks this option. Dissenting reviews are included in the packet.'

function ownAdditionalReview(reviews, viewer) {
  const viewerId = viewerFacultyId(viewer)

  if (!viewerId) {
    return null
  }

  return reviews.find((row) => String(row.ownerFacultyId) === viewerId) || null
}

function AdditionalReviewRow({
  row,
  isSelf,
  canManage,
  onView,
  onViewFile,
  onDelete,
}) {
  const deleteConfirm = useConfirmAction(onDelete, 'Could not delete this dissenting review.')
  const isDraft = row.status !== 'submitted'
  const actionLabel = isDraft && isSelf && canManage ? 'Edit' : 'View'
  const canDelete = isSelf && canManage && Boolean(onDelete)

  const deleteDialog = deleteConfirm.isOpen ? (
    <ConfirmDialog
      title="Delete dissenting review"
      message="Delete your submitted dissenting review? It will be removed from the FET packet. You can create a new one before the packet is submitted."
      confirmLabel="Delete"
      pendingLabel="Deleting..."
      tone="danger"
      isPending={deleteConfirm.isPending}
      errorMessage={deleteConfirm.errorMessage}
      onClose={deleteConfirm.close}
      onConfirm={() => deleteConfirm.confirm()}
    />
  ) : null

  return (
    <FormRecordRow
      as="li"
      className="flex items-center justify-between gap-3 rounded-xl border border-badger-100 bg-white px-4 py-3 text-sm"
      title={`Dissenting review · ${withRemovedLabel(row.ownerName || 'FET member', row.isOwnerRemoved)}`}
      meta={row.source === 'file' ? 'Uploaded PDF' : 'Online form'}
      record={row}
      actionLabel={actionLabel}
      onAction={() => openRecord(row, onView, onViewFile)}
      actions={canDelete ? (
        <>
          <button
            type="button"
            onClick={isDraft ? onDelete : deleteConfirm.open}
            className="cursor-pointer text-xs font-medium text-gray-500 underline hover:text-badger-700"
          >
            Delete
          </button>
          {deleteDialog}
        </>
      ) : null}
    />
  )
}

function AdditionalStartActions({ mine, onStartOnline, onStartUpload, disabled = false, className = '' }) {
  return (
    <div className={`flex flex-wrap items-center gap-2 ${className}`}>
      <button
        type="button"
        disabled={disabled}
        onClick={onStartOnline}
        className="cursor-pointer rounded-xl bg-white px-4 py-2 text-sm font-semibold text-badger-700 ring-1 ring-badger-200 hover:bg-badger-50 disabled:cursor-not-allowed disabled:opacity-40"
      >
        {mine ? 'Continue dissenting review' : 'Create dissenting review'}
      </button>
      <InfoButton
        label="About dissenting comprehensive review"
        title="Dissenting comprehensive review"
        text={ADDITIONAL_INFO}
        opensRight
      />
      {!mine ? (
        <button
          type="button"
          disabled={disabled}
          onClick={onStartUpload}
          className="cursor-pointer rounded-xl bg-white px-4 py-2 text-sm font-semibold text-badger-700 ring-1 ring-badger-200 hover:bg-badger-50 disabled:cursor-not-allowed disabled:opacity-40"
        >
          Upload dissenting PDF
        </button>
      ) : null}
    </div>
  )
}

function AdditionalReviews({
  reviews = [],
  viewer,
  canWrite = false,
  isReady = true,
  isPacketClosed = false,
  onStartOnline,
  onStartUpload,
  onView,
  onViewFile,
  onDelete,
}) {
  const mine = ownAdditionalReview(reviews, viewer)
  const canManage = canWrite && !isPacketClosed && isReady
  const canStart = canWrite && !isPacketClosed && (!mine || (mine.status !== 'submitted' && mine.source !== 'file'))
  const hasCards = reviews.length > 0
  const startActions = canStart ? (
    <AdditionalStartActions
      mine={mine}
      onStartOnline={onStartOnline}
      onStartUpload={onStartUpload}
      disabled={!isReady}
      className={hasCards ? 'mt-3' : ''}
    />
  ) : null

  return (
    <div className="mt-4">
      {hasCards ? (
        <ul className="grid gap-2">
          {reviews.map((row) => (
            <AdditionalReviewRow
              key={row.id || row.ownerFacultyId}
              row={row}
              isSelf={String(row.ownerFacultyId) === viewerFacultyId(viewer)}
              canManage={canManage}
              onView={onView}
              onViewFile={onViewFile}
              onDelete={onDelete}
            />
          ))}
        </ul>
      ) : null}
      {startActions}
    </div>
  )
}

export default AdditionalReviews
