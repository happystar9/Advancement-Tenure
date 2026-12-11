import OverviewCard from '../admin/overview/overview-card.jsx'
import OverviewGroup from '../admin/overview/overview-group.jsx'

function ChairOverviewCards({ counts, onNavigate }) {
  return (
    <div className="grid gap-10">
      <OverviewGroup title="Respond">
        <OverviewCard
          title="FET Letters Awaiting Your Response"
          text="FET letters of recommendation waiting for your response."
          count={counts.lettersAwaiting}
          onClick={() => onNavigate('letters', { scope: 'needs-action' })}
        />
      </OverviewGroup>

      <OverviewGroup title="Monitor Faculty">
        <OverviewCard
          title="Department Faculty"
          text="Every faculty member in your department with their rank, track, and last review."
          count={counts.faculty}
          onClick={() => onNavigate('faculty')}
        />

        <OverviewCard
          title="Upload Action plans"
          text="Upload action plans for faculty in your department."
          onClick={() => onNavigate('action-plans')}
        />
      </OverviewGroup>
    </div>
  )
}

export default ChairOverviewCards
