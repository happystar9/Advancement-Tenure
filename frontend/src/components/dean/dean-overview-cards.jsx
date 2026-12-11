import FetProgressCard from '../admin/overview/fet-progress-card.jsx'
import OverviewCard from '../admin/overview/overview-card.jsx'
import OverviewGroup from '../admin/overview/overview-group.jsx'

function DeanOverviewCards({ counts, onNavigate }) {
  function open(view, filters) {
    return function openView() {
      onNavigate(view, filters)
    }
  }

  return (
    <div className="grid gap-10">
      <OverviewGroup title="Respond and Assign">
        <OverviewCard
          title="FET Letters Awaiting Your Response"
          text="FET letters of recommendation waiting for your response."
          count={counts.lettersAwaiting}
          onClick={open('letters', { scope: 'needs-action' })}
        />

        <OverviewCard
          title="Faculty Needing a FET"
          text="Faculty upcoming for A&T who need an evaluation team."
          count={counts.needsFet}
          onClick={open('needs-fet')}
        />
      </OverviewGroup>

      <OverviewGroup title="Monitor Faculty">
        <OverviewCard
          title="Division Faculty"
          text="Every faculty member in your division with their rank, track, and last review."
          count={counts.faculty}
          onClick={open('faculty')}
        />

        <OverviewCard
          title="Upload Action plans"
          text="Upload action plans for faculty in your division."
          onClick={open('action-plans')}
        />

        <FetProgressCard
          title="FET Teams"
          count={counts.teams}
          groupCounts={counts.teamGroups}
          behindCount={counts.teamsBehind}
          onNavigate={onNavigate}
        />
      </OverviewGroup>
    </div>
  )
}

export default DeanOverviewCards
