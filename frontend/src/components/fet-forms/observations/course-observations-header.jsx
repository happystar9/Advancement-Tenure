import SectionTitleHeader from '../section-title-header.jsx'
import ReviewSamplesButton from '../faculty-review/review-samples-button.jsx'
import { COURSE_OBSERVATION_SAMPLES } from '../../../lib/fet-forms/review-sample-list.js'
import { FORM_C_TYPE_INFO } from '../../../lib/fet-forms/form-c-types.js'
import FormStartActions from '../form-start-actions.jsx'

const OBSERVATIONS_INFO = {
  label: 'About teaching modalities',
  title: 'Course observation modalities',
  text: FORM_C_TYPE_INFO,
}

function CourseObservationsHeader({
  dueDate,
  isDueOverdue = false,
  showTitle = true,
  isOnline,
  isCompleted = false,
  canWrite,
  isWorking,
  onStartOnline,
  onUpload,
  onOpenSample,
}) {
  const actions = (
    <FormStartActions
      showFill={canWrite && !isOnline}
      showUpload={canWrite && !isCompleted}
      isWorking={isWorking}
      onFill={onStartOnline}
      onUpload={onUpload}
      className="flex flex-wrap items-center gap-3"
    >
      <ReviewSamplesButton
        title="Course observation samples"
        samples={COURSE_OBSERVATION_SAMPLES}
        onOpen={onOpenSample}
      />
    </FormStartActions>
  )

  return (
    <SectionTitleHeader
      title="Course Observations"
      info={OBSERVATIONS_INFO}
      dueDate={dueDate}
      isDueOverdue={isDueOverdue}
      isDone={isCompleted}
      showTitle={showTitle}
      actions={actions}
    />
  )
}

export default CourseObservationsHeader
