import { withRemovedLabel } from '../../../lib/fet-forms/shared/form-review-helpers.js'
import FetDetailCard from '../fet-detail-card.jsx'
import OnlineForm from '../online-form/online-form.jsx'
import { TEXT_BUTTON } from '../../button-styles.js'

function ReviewBlock({
  record,
  facultyName,
  reviewType,
  heading,
  showReviewerName = true,
  onViewFile,
  onBack,
}) {
  if (record.source === 'file' && record.docId) {
    return (
      <FetDetailCard>
        <div className="px-4 py-4">
          {heading ? (
            <p className="mb-2 text-sm font-medium text-badger-800">{heading}</p>
          ) : null}
          <p className="text-sm text-gray-600">This review is an uploaded file.</p>
          <button
            type="button"
            onClick={() => onViewFile(record.docId)}
            className={`${TEXT_BUTTON} mt-3`}
          >
            View file
          </button>
        </div>
      </FetDetailCard>
    )
  }

  return (
    <div>
      {heading ? (
        <p className="mb-2 text-sm font-medium text-badger-800">{heading}</p>
      ) : null}
      <OnlineForm
        facultyName={facultyName || 'this faculty member'}
        reviewerName={record.ownerName || ''}
        showReviewerName={showReviewerName}
        undergoing={reviewType}
        payload={record.payload}
        isSubmitted={record.status === 'submitted'}
        submittedAt={record.submittedAt}
        isReadOnly
        hideBack
        onBack={onBack}
      />
    </div>
  )
}

function ComprehensivePreview({
  record,
  additionalReviews = [],
  facultyName,
  reviewType,
  onViewFile,
  onBack,
}) {
  if (!record && additionalReviews.length === 0) {
    return (
      <FetDetailCard>
        <p className="px-4 py-4 text-sm text-gray-500">No comprehensive review is on file.</p>
      </FetDetailCard>
    )
  }

  return (
    <div className="grid gap-5">
      {record ? (
        <ReviewBlock
          record={record}
          facultyName={facultyName}
          reviewType={reviewType}
          heading={additionalReviews.length ? 'Group comprehensive review' : ''}
          showReviewerName={false}
          onViewFile={onViewFile}
          onBack={onBack}
        />
      ) : null}
      {additionalReviews.map((row) => (
        <ReviewBlock
          key={row.id || row.ownerFacultyId}
          record={row}
          facultyName={facultyName}
          reviewType={reviewType}
          heading={`Additional review · ${withRemovedLabel(row.ownerName || 'FET member', row.isOwnerRemoved)}`}
          onViewFile={onViewFile}
          onBack={onBack}
        />
      ))}
    </div>
  )
}

export default ComprehensivePreview
