import FetLearnButtons from '../../landing/fet-learn-buttons.jsx'
import LearnReviewsButton from '../../landing/learn-reviews-button.jsx'

function FetLearnLinks({ isLead, onOpenLearnReviews, onOpenLearnFet }) {
  return (
    <>
      <LearnReviewsButton onTraining={onOpenLearnReviews} isCompact className="w-fit" />
      <FetLearnButtons isLead={isLead} onOpen={onOpenLearnFet} />
    </>
  )
}

export default FetLearnLinks
