import SectionTitleHeader from '../section-title-header.jsx'
import FormStartActions from '../form-start-actions.jsx'
import { PRIMARY_BUTTON } from '../../button-styles.js'
import { COMPREHENSIVE_INFO_BUTTON } from '../../../lib/fet-forms/comprehensive-info.js'

function ComprehensiveReviewHeader({
  dueDate,
  isDueOverdue = false,
  showTitle = true,
  renderHeader,
  footerActions,
  isOnline = false,
  canWrite = false,
  canSubmit = false,
  hasRecord = false,
  isSubmitted = false,
  isFileRecord = false,
  isWorking = false,
  onStartOnline,
  onUpload,
  onSubmitReview,
}) {
  const showFill = !isOnline && onStartOnline && (
    (canWrite && !isSubmitted && (!hasRecord || isFileRecord))
    || (canSubmit && isSubmitted && isFileRecord)
  )
  const showUpload = canWrite && !isSubmitted && !isOnline
  const showSubmit = canSubmit && hasRecord && !isSubmitted && !isOnline && onSubmitReview

  const actions = (
    <FormStartActions
      showFill={Boolean(showFill)}
      showUpload={showUpload}
      isWorking={isWorking}
      onFill={onStartOnline}
      onUpload={onUpload}
    >
      {showSubmit ? (
        <button type="button" onClick={onSubmitReview} disabled={isWorking} className={PRIMARY_BUTTON}>
          Submit and Lock Review
        </button>
      ) : null}
    </FormStartActions>
  )

  if (renderHeader) {
    return renderHeader({
      actions,
      dueDate: isOnline ? undefined : dueDate,
      isDueOverdue,
      isDone: isSubmitted,
      footerActions,
    })
  }

  return (
    <SectionTitleHeader
      title="Comprehensive Review"
      info={COMPREHENSIVE_INFO_BUTTON}
      dueDate={isOnline ? undefined : dueDate}
      isDueOverdue={isDueOverdue}
      isDone={isSubmitted}
      showTitle={showTitle}
      actions={<>{actions}{footerActions}</>}
      isInline
    />
  )
}

export default ComprehensiveReviewHeader
