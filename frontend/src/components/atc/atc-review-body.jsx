import { useEffect, useRef, useState } from 'react'
import { profileTeam } from '../../lib/table/row-detail.js'
import { audienceForRole } from '../dossier/dossier-item-copy/index.js'
import FetFacultyInfo from '../fet-forms/faculty-review/fet-faculty-info.jsx'
import LetterPanel from '../fet-forms/letter/letter-panel.jsx'
import { renderTask } from '../fet-forms/workflow/render-task.jsx'
import useLetterResponses from '../../hooks/fet-forms/letter/use-letter-responses.js'
import PacketOfficeResponses from '../fet-forms/faculty-review/packet-office-responses.jsx'
import AtcLetterResponse from './atc-letter-response.jsx'
import AtcRecommendationSummary from './atc-recommendation-summary.jsx'
import PacketDecisionActions from './packet-decision-actions.jsx'

function LetterResponses({ reviewId, viewer, onViewFile }) {
  const responses = useLetterResponses(reviewId, viewer)

  return (
    <div className="mt-6 border-t border-badger-100 pt-4">
      <h2 className="text-base font-semibold text-badger-800">Responses</h2>
      <div className="mt-3">
        {responses.isLoading ? <p className="text-sm text-gray-500">Loading responses...</p> : null}
        {responses.hasError ? <p className="text-sm text-red-700">Could not load letter responses.</p> : null}
        {!responses.isLoading && !responses.hasError ? (
          <PacketOfficeResponses responses={responses.responses} people={responses.people} onViewFile={onViewFile} />
        ) : null}
      </div>
    </div>
  )
}

function formTask(activeForm, props) {
  return renderTask({
    activeForm,
    facultyName: props.facultyName,
    reviewerName: props.reviewerName,
    viewerFacultyId: props.facultyId,
    roleName: props.roleName,
    reviewType: props.reviewType,
    team: props.team,
    observations: props.observations,
    comprehensive: props.comprehensive,
    previewDoc: props.previewDoc,
    dueDate: props.row.due,
    isDueOverdue: Boolean(props.row.isDueOverdue),
    description: activeForm === 'observation' ? 'Submitted course observations for this review.' : '',
    onObservationOpenChange: props.onObservationOpenChange,
    observationBackLabel: 'Back to Course Observations',
  })
}

// Opening an observation takes over the tile, the same way the comprehensive review fills the page.
function FormsStep(props) {
  const [isObservationOpen, setIsObservationOpen] = useState(false)
  const topRef = useRef(null)

  useEffect(() => {
    if (isObservationOpen) {
      topRef.current?.scrollIntoView({ block: 'start' })
    }
  }, [isObservationOpen])

  return (
    <div ref={topRef} className="grid gap-6">
      {isObservationOpen ? null : formTask('comprehensive', props)}
      {formTask('observation', { ...props, onObservationOpenChange: setIsObservationOpen })}
    </div>
  )
}

function AtcReviewBody(props) {
  const { row, step, reviewId, viewer, team, facultyName, previewDoc, roleName } = props
  const facultyId = row.facultyId ?? row.id

  if (step === 'dossier') {
    return <FetFacultyInfo facultyId={facultyId} team={profileTeam(team, row)} audience={audienceForRole(roleName)} />
  }

  if (step === 'forms') {
    return <FormsStep {...props} />
  }

  if (step === 'letter') {
    return (
      <LetterPanel isReadOnly reviewId={reviewId} viewer={viewer} facultyName={facultyName} dueDate={row.due}
        isDueOverdue={Boolean(row.isDueOverdue)}
        onViewFile={previewDoc} showShare={false}
        footer={<LetterResponses reviewId={reviewId} viewer={viewer} onViewFile={previewDoc} />} />
    )
  }

  if (step === 'atc-recommendation') {
    return <AtcRecommendationSummary row={row} reviewId={reviewId} viewer={viewer} onViewFile={previewDoc} />
  }

  if (roleName === 'provost' || roleName === 'president') {
    return <PacketDecisionActions row={row} reviewId={reviewId} viewer={viewer} roleName={roleName} />
  }

  return (
    <section className="rounded-2xl border border-badger-100 bg-white px-5 py-5 shadow-sm">
      <AtcLetterResponse row={row} reviewId={reviewId} viewer={viewer} onViewFile={previewDoc} />
      <p className="mt-4 border-t border-badger-100 pt-4 text-sm text-gray-500">
        An admin records the committee recommendation when sending the packet to the Provost.
      </p>
    </section>
  )
}

export default AtcReviewBody
