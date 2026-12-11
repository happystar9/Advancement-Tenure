import Pill from '../../pill.jsx'

function decisionTone(decision) {
  if (decision.isEndedEarly) {
    return 'neutral'
  }

  return decision.isApproved ? 'green' : 'red'
}

function DecisionBadge({ decision, className = '' }) {
  return (
    <Pill tone={decisionTone(decision)} size="md" className={className}>
      {decision.label}
    </Pill>
  )
}

export default DecisionBadge
