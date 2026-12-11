import { useState } from 'react'
import FileUploadModal from '../../docs/file-upload-modal.jsx'
import { requireUploadFile } from '../../../lib/upload/file-upload-options.js'
import useRecommendationLetter from '../../../hooks/fet-forms/letter/use-recommendation-letter.js'
import useComprehensiveReview from '../../../hooks/fet-forms/forms/use-comprehensive-review.js'
import { canChangeLetterFiles } from '../../../lib/fet-forms/letter/recommendation-letter.js'
import {
  COMPREHENSIVE_PENDING_NOTICE,
  isComprehensiveReadyForLetter,
} from '../../../lib/fet-forms/letter/letter-share.js'
import useConfirmAction from '../../../hooks/use-confirm-action.js'
import ConfirmDialog from '../../confirm-dialog.jsx'
import { LETTER_ALLOWED_TYPES } from '../../../lib/fet-forms/shared/form-data.js'
import LetterEmpty from './letter-empty.jsx'
import LetterFeedback from './letter-feedback.jsx'
import LetterHeader from './letter-header.jsx'
import LetterRow from './letter-row.jsx'
import LetterShare from './letter-share.jsx'
import FetDetailCard from '../fet-detail-card.jsx'

function LetterPanel({
  isReadOnly = false,
  reviewId,
  viewer,
  facultyName = '',
  dueDate,
  isDueOverdue = false,
  onViewFile,
  showShare = true,
  showTitle = true,
  headerAction = null,
  footer = null,
}) {
  const letter = useRecommendationLetter(reviewId, viewer)
  const canWrite = !isReadOnly && letter.canWrite
  const [isUploadOpen, setIsUploadOpen] = useState(false)
  const deleteConfirm = useConfirmAction(letter.removeLetter, 'Could not delete the letter.')
  const isLetterWorking = deleteConfirm.isPending
  const canManageLetter = canWrite && canChangeLetterFiles(letter)
  const comprehensive = useComprehensiveReview(reviewId, viewer)
  const hasDissent = letter.dissentLetters.length > 0
  const isShareReady = canWrite && letter.hasLetter && letter.allMembersAcknowledged
  const isComprehensiveReady = letter.hasSent || isComprehensiveReadyForLetter(comprehensive.record)
  let shareControl = null

  if (showShare && isShareReady && isComprehensiveReady) {
    shareControl = (
      <LetterShare
        canSend={canWrite}
        sentAt={letter.sentAt}
        sentTo={letter.sentTo}
        actionError={letter.actionError}
        onSend={letter.sendLetter}
        hasDissent={hasDissent} />
    )
  } else if (showShare && isShareReady && !comprehensive.isLoading) {
    shareControl = <p className="mt-3 text-sm text-amber-800">{COMPREHENSIVE_PENDING_NOTICE}</p>
  }

  function openUpload() {
    setIsUploadOpen(true)
    letter.clearActionError()
  }

  function closeUpload() {
    setIsUploadOpen(false)
    letter.clearActionError()
  }

  async function handleAdd(payload) {
    await letter.uploadFile(requireUploadFile(payload, 'Choose a PDF file.'))
  }

  function openDelete() {
    deleteConfirm.open()
    letter.clearActionError()
  }

  function closeDelete() {
    if (isLetterWorking) {
      return
    }

    deleteConfirm.close()
    letter.clearActionError()
  }

  return (
    <>
      <FetDetailCard>
        <div className="px-4 py-4">
        <LetterHeader
          facultyName={facultyName}
          dueDate={dueDate}
          isDueOverdue={isDueOverdue}
          isDone={Boolean(letter.sentAt)}
          showTitle={showTitle}
          canUpload={canManageLetter && !letter.hasLetter && !letter.isLoading}
          isWorking={isLetterWorking || letter.isLoading}
          onUpload={openUpload}
          action={headerAction}
        />
        {letter.actionError || letter.hasError ? (
          <p role="status" className="mt-3 text-sm text-red-700">
            {letter.actionError || 'Could not load the letter of recommendation.'}
          </p>
        ) : null}
        {letter.isLoading ? (
          <p className="mt-3 text-sm text-gray-500">Loading...</p>
        ) : null}
        {!letter.isLoading ? (
          <>
            <div className="mt-3 overflow-hidden rounded-2xl border border-badger-100 bg-white">
              <LetterRow
                record={letter.record}
                uploadedAt={letter.uploadedAt}
                onViewFile={onViewFile}
                canManage={canManageLetter}
                isWorking={isLetterWorking}
                onReplace={openUpload}
                onDelete={openDelete}
                empty={letter.hasLetter ? null : <LetterEmpty canWrite={canWrite} />}
              />
              <LetterFeedback letter={letter} viewer={viewer} onViewFile={onViewFile} />
            </div>
            {shareControl}
          </>
        ) : null}
        {footer}
        </div>
      </FetDetailCard>
      {deleteConfirm.isOpen ? (
        <ConfirmDialog
          title="Delete letter of recommendation?"
          message="This removes the letter of recommendation from this review."
          confirmLabel="Delete"
          pendingLabel="Deleting..."
          tone="danger"
          isPending={isLetterWorking}
          errorMessage={letter.actionError}
          onClose={closeDelete}
          onConfirm={() => deleteConfirm.confirm()} />
      ) : null}
      {isUploadOpen ? (
        <FileUploadModal
          title={letter.hasLetter ? 'Replace letter of recommendation' : 'Upload letter of recommendation'}
          description="Only PDF files are allowed."
          allowedTypes={LETTER_ALLOWED_TYPES}
          onClose={closeUpload}
          onAdd={handleAdd} />
      ) : null}
    </>
  )
}

export default LetterPanel
