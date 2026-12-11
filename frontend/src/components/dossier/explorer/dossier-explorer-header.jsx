import InfoButton from '../../info-button.jsx'
import DueStamp from '../../fet-forms/due-stamp.jsx'
import { shareWarning } from '../../../lib/dossier/explorer/share-warning.js'
import { PRIMARY_BUTTON, SECONDARY_BUTTON } from '../../button-styles.js'
import { AA_STATUS } from '../../../lib/review-status.js'

function shareButtonClass(isDisabled) {
  if (isDisabled) {
    return 'cursor-not-allowed rounded-xl border border-badger-200 bg-white px-4 py-2 text-sm font-semibold text-gray-400'
  }

  return PRIMARY_BUTTON
}

function approvedStatus(hasFetTeam) {
  return hasFetTeam ? 'Approved and shared with FET' : 'Approved. Waiting for a FET'
}

function sendLabels(isSubmitted, needsAaReview, aaStatus, hasFetTeam) {
  if (!needsAaReview) {
    return {
      status: 'Shared with FET',
      button: isSubmitted ? 'Shared with FET' : 'Share with FET',
      title: 'Share with FET',
    }
  }

  return {
    status: aaStatus === AA_STATUS.approved ? approvedStatus(hasFetTeam) : 'With Academic Affairs',
    button: isSubmitted ? 'Sent to Academic Affairs' : 'Send to Academic Affairs',
    title: 'Send to Academic Affairs',
  }
}

function ShareAction({ showShareButton, isShareDisabled, isSubmitted, onShare, labels, editDue, needsAaReview }) {
  if (!showShareButton) {
    return <p role="status" className="text-sm font-semibold text-red-700">Not due for a FET review</p>
  }

  return (
    <span className="flex items-center gap-2">
      <button
        type="button"
        disabled={isShareDisabled}
        onClick={onShare}
        className={shareButtonClass(isShareDisabled)}
      >
        {labels.button}
      </button>
      <InfoButton
        label={`About: ${labels.title}`}
        title={labels.title}
        text={shareWarning(editDue, needsAaReview)}
        panelClassName="w-72"
      />
      {isSubmitted ? <p className="text-xs font-medium text-green-700">{labels.status}</p> : null}
    </span>
  )
}

function ExplorerEditHeader({
  isReadOnly,
  isSubmitted,
  needsAaReview = false,
  aaStatus = null,
  hasFetTeam = false,
  editDue,
  isEditOverdue = false,
  showCopy,
  showShareButton,
  isShareDisabled,
  onShare,
  onCopy,
  onCourses,
  onHelp,
}) {
  if (isReadOnly) {
    return null
  }

  const labels = sendLabels(isSubmitted, needsAaReview, aaStatus, hasFetTeam)

  return (
    <div className="px-1">
      <div className="min-w-0">
        {isReadOnly ? null : (
          <div className="flex flex-wrap items-center gap-3">
            <h1 className="text-2xl font-semibold text-badger-800">
              Compile and Maintain Dossier
            </h1>
            <div className="flex flex-wrap items-center gap-2">
              <ShareAction
                showShareButton={showShareButton}
                isShareDisabled={isShareDisabled}
                isSubmitted={isSubmitted}
                onShare={onShare}
                labels={labels}
                editDue={editDue}
                needsAaReview={needsAaReview}
              />
              <button
                type="button"
                onClick={onHelp}
                className={SECONDARY_BUTTON}
              >
                Learn about Dossier
              </button>
              {showCopy ? (
                <button
                  type="button"
                  onClick={onCopy}
                  className={SECONDARY_BUTTON}
                >
                  Copy from a past dossier
                </button>
              ) : null}
              {onCourses ? (
                <button
                  type="button"
                  onClick={onCourses}
                  className={SECONDARY_BUTTON}
                >
                  Courses taught
                </button>
              ) : null}
            </div>
          </div>
        )}
        {editDue ? <DueStamp value={editDue} isDone={isSubmitted} isOverdue={isEditOverdue} className="mt-1" /> : null}
      </div>
    </div>
  )
}

export default ExplorerEditHeader
