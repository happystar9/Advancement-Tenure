import { readableDate } from '../../lib/admin/due-dates/due-date-text.js'
import InfoButton from '../info-button.jsx'

const HEADING = {
  eligible: 'If you apply',
  waiting: 'Earliest you can apply',
  pending: 'Your review timeline',
}

function TimelineRow({ label, value, detail }) {
  return (
    <div>
      <dt className="text-xs font-semibold uppercase tracking-wide text-gray-400">{label}</dt>
      <dd className="text-xs font-semibold text-gray-700">{value}</dd>
      {detail ? <dd className="text-xs text-gray-500">{detail}</dd> : null}
    </div>
  )
}

function reviewDetail(timeline) {
  const steps = `FET letter by ${readableDate(timeline.letterBy)}; your response is due ${readableDate(timeline.responsesBy)}.`

  return timeline.isWithInterim ? `Reviewed together with your interim review. ${steps}` : steps
}

function AdvancementTimeline({ status, timeline }) {
  if (!timeline || !HEADING[status]) {
    return null
  }

  return (
    <InfoButton label="Advancement timeline" title={HEADING[status]} panelClassName="w-80">
      <dl className="grid gap-3">
        <TimelineRow
          label="Application deadline"
          value={`${readableDate(timeline.applyBy)}, 5:00 p.m.`}
          detail="Submit your dossier and letter of application by this date."
        />
        <TimelineRow
          label="Review starts"
          value={`${timeline.reviewTerm}, Faculty Evaluation Team (FET)`}
          detail={reviewDetail(timeline)}
        />
        <TimelineRow
          label="Committee review"
          value={`${timeline.committeeTerm}, A&T Committee`}
          detail="After the committee votes, the President and Board of Trustees make the final decision."
        />
        <TimelineRow
          label="How long it takes"
          value={`About two semesters, ${timeline.reviewTerm} through ${timeline.committeeTerm}`}
        />
      </dl>
    </InfoButton>
  )
}

export default AdvancementTimeline
