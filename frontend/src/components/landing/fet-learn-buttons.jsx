import LearnFetButton from './learn-fet-button.jsx'

function FetLearnButtons({ isLead = false, onOpen }) {
  return (
    <>
      {isLead ? (
        <LearnFetButton
          label="Learn about FET Lead"
          onOpen={() => onOpen('fet-lead')}
          isCompact
          className="w-fit"
        />
      ) : null}
      <LearnFetButton
        label="Learn about FET Member"
        onOpen={() => onOpen('fet-member')}
        isCompact
        className="w-fit"
      />
    </>
  )
}

export default FetLearnButtons
