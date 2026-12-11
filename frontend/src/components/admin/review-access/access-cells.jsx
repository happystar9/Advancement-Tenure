import Pill from '../../pill.jsx'
import { ROLE_LABELS } from '../../../lib/admin/review-access/access-labels.js'

function memberLine(member) {
  return `${member.name} (${ROLE_LABELS[member.roleName] || member.roleName})`
}

// Cards cut long text off, so each team member gets their own wrapping line instead.
function TeamText({ review }) {
  if (review.members.length === 0) {
    return '—'
  }

  return (
    <span className="grid whitespace-normal">
      {review.members.map((member) => <span key={member.memberId}>{memberLine(member)}</span>)}
    </span>
  )
}

function ReviewPill({ label }) {
  if (!label) {
    return '—'
  }

  return (
    <Pill tone="orange" shape="rounded-xl" className="inline-block whitespace-normal">
      {label}
    </Pill>
  )
}

// The checkbox stops the click so selecting a row does not also open it.
function SelectBox({ review, selection }) {
  return (
    <input
      type="checkbox"
      aria-label={`Select ${review.candidateName}`}
      className="cursor-pointer accent-orange-600"
      checked={selection.isSelected(review.reviewId)}
      onClick={(event) => event.stopPropagation()}
      onChange={() => selection.toggle(review.reviewId)}
    />
  )
}

export { ReviewPill, SelectBox, TeamText }
