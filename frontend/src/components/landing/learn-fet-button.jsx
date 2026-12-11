import LearnButton from './learn-button.jsx'

function LearnFetButton({ onOpen, label = 'Learn about FET', isCompact = false, className = '' }) {
  return (
    <LearnButton
      title={label}
      text="What the Faculty Evaluation Team does, and how a member differs from a lead."
      isCompact={isCompact}
      onClick={onOpen}
      className={className}
    />
  )
}

export default LearnFetButton
