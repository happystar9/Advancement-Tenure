import ComprehensiveReviewRow from './comprehensive-review-row.jsx'
import { AcknowledgeAndDissent } from './comprehensive-follow-up.jsx'

function ComprehensiveEmpty({ copy }) {
  return (
    <div className="bg-white px-3 py-1.5">
      <p className="py-2 text-sm text-gray-500">{copy || 'No comprehensive review on file.'}</p>
    </div>
  )
}

function openComprehensiveRecord(record, canEditOnlineDraft, onViewFile, onStartOnline, onViewReview) {
  if (record.source === 'file' && record.docId) {
    onViewFile(record.docId)
    return
  }

  if (canEditOnlineDraft) {
    onStartOnline()
    return
  }

  onViewReview()
}

function ComprehensiveLandingStatus({
  error,
  isLoading,
  record,
  busy,
  actionLabel,
  canEditOnlineDraft,
  emptyCopy,
  submitted,
  isPacketClosed,
  canWriteAdditional,
  additionalReviews,
  rows,
  allMembersAcknowledged,
  viewer,
  onViewFile,
  onStartOnline,
  onViewReview,
  onSaveAcknowledgment,
  onStartAdditionalOnline,
  onStartAdditionalUpload,
  onViewAdditional,
  onDeleteAdditional,
  onAskDelete,
  onUploadNew,
  onReopenReview,
  onAct,
}) {
  return (
    <>
      {error ? (
        <p role="alert" className="mt-3 text-sm text-red-700">{error}</p>
      ) : null}
      {isLoading ? (
        <p className="mt-3 text-sm text-gray-500">Loading comprehensive review...</p>
      ) : (
        <div className="mt-3 overflow-hidden rounded-2xl border border-badger-100 bg-white">
          {record ? (
            <ComprehensiveReviewRow
              record={record}
              busy={busy}
              actionLabel={actionLabel}
              onAction={() => openComprehensiveRecord(
                record,
                canEditOnlineDraft,
                onViewFile,
                onStartOnline,
                onViewReview,
              )}
              onDeleteFile={onAskDelete}
              onUploadNew={onUploadNew}
              onReopenReview={onReopenReview}
            />
          ) : (
            <ComprehensiveEmpty copy={emptyCopy} />
          )}
          <AcknowledgeAndDissent
            submitted={submitted}
            busy={busy}
            isPacketClosed={isPacketClosed}
            canWriteAdditional={canWriteAdditional}
            record={record}
            additionalReviews={additionalReviews}
            rows={rows}
            allMembersAcknowledged={allMembersAcknowledged}
            viewer={viewer}
            onSaveAcknowledgment={
              onSaveAcknowledgment
                ? (payload) => onAct(() => onSaveAcknowledgment(payload))
                : undefined
            }
            onStartAdditionalOnline={onStartAdditionalOnline}
            onStartAdditionalUpload={onStartAdditionalUpload}
            onViewAdditional={onViewAdditional}
            onViewFile={onViewFile}
            onDeleteAdditional={onDeleteAdditional}
          />
        </div>
      )}
    </>
  )
}

export default ComprehensiveLandingStatus
