import LearnButton from './learn-button.jsx'

function LearnReviewsButton({ showTutorial, onTraining, isCompact = false, className = '' }) {
  return (
    <LearnButton
      title="Learn about reviews"
      text="Understand the review process and what to expect."
      badge={showTutorial ? 'Start training' : ''}
      isHighlighted={Boolean(showTutorial)}
      isCompact={isCompact}
      onClick={onTraining}
      className={className}
    />
  )
}

export default LearnReviewsButton
