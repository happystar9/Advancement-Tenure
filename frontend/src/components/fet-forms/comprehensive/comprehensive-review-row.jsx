import InlineActions from '../../inline-actions.jsx'
import FormStatusPill from '../form-landing/form-status-pill.jsx'
import { TEXT_BUTTON } from '../../button-styles.js'

const BUTTON_ACTION =
  'cursor-pointer rounded-xl bg-badger-700 px-3 py-1.5 text-sm font-semibold text-white hover:bg-badger-800 disabled:opacity-50'

function ComprehensiveReviewRow({ record, busy, actionLabel, onAction, onDeleteFile, onUploadNew, onReopenReview }) {
  const submitted = record.status === 'submitted'
  const meta = record.source === 'file' ? 'Uploaded document' : 'Online form'
  const isEditAction = actionLabel === 'Edit draft'

  return (
    <div className="bg-white px-3 py-1.5">
      <ul aria-label="Comprehensive reviews">
        <li className="flex min-h-12 items-center justify-between gap-4 text-sm">
          <span className="min-w-0">
            <span className="block truncate text-sm font-medium text-badger-800">
              Comprehensive Review (Form D)
            </span>
            <span className="mt-0.5 block text-xs text-gray-500">{meta}</span>
          </span>
          <div className="flex shrink-0 items-center gap-4">
            <FormStatusPill record={record} />
            {submitted ? (
              <InlineActions
                label="Comprehensive review actions"
                isDisabled={busy}
                actions={[
                  onAction && { label: 'View review', onClick: onAction },
                  onUploadNew && { label: 'Upload new', onClick: onUploadNew },
                  onReopenReview && { label: 'Unlock for editing', onClick: onReopenReview },
                ]}
              />
            ) : <button
              type="button"
              disabled={busy}
              onClick={onAction}
              className={isEditAction ? BUTTON_ACTION : TEXT_BUTTON}
            >
              {actionLabel}
            </button>}
            {onDeleteFile ? (
              <button
                type="button"
                disabled={busy}
                onClick={onDeleteFile}
                className="cursor-pointer text-xs font-medium text-gray-500 underline hover:text-badger-700 disabled:opacity-50"
              >
                Delete PDF
              </button>
            ) : null}
          </div>
        </li>
      </ul>
    </div>
  )
}

export default ComprehensiveReviewRow
