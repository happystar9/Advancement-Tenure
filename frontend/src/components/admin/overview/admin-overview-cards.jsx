import AccessSummaryCard from './access-summary-card.jsx'
import AuditLogsCard from './audit-logs-card.jsx'
import FetProgressCard from './fet-progress-card.jsx'
import OverviewCard from './overview-card.jsx'
import OverviewGroup from './overview-group.jsx'

function AdminOverviewCards({ counts, onNavigate }) {
  function open(view) {
    return function openView() {
      onNavigate(view)
    }
  }

  return (
    <div className="grid gap-10">
      <OverviewGroup title="Approve and Forward">
        <OverviewCard
          title="Dossiers Needing Approval"
          text="Submitted dossiers waiting for an Academic Affairs completeness review, plus approved dossiers still waiting for a FET."
          count={counts.dossiers}
          onClick={open('dossiers')}
        />

        <OverviewCard
          title="Record A&T Decision and Forward Packets to Provost"
          text="FET packets the A&T committee has recommended or not recommended, waiting to be sent to the Provost."
          count={counts.needsForwarding}
          onClick={open('forwarding')}
        />

        <OverviewCard
          title={(
            <>
              <span className="tracking-tight">Upload Annual Evaluations,</span>
              <br />
              <span className="whitespace-nowrap">MOUs/LOAs</span>, and <span className="whitespace-nowrap">Action Plans</span>
            </>
          )}
          text="Upload annual evaluations, MOUs/LOAs, and action plans for any faculty member. The count is faculty under review still missing an MOU/LOA."
          count={counts.needsMou}
          onClick={open('mou')}
        />
      </OverviewGroup>

      <OverviewGroup title="Monitor Faculty Evaluation Teams">
        <OverviewCard
          title="Faculty Needing a FET"
          text="Faculty under review who still need a FET assigned."
          count={counts.needsFet}
          onClick={open('needs-fet')}
        />

        <OverviewCard
          title="All Faculty"
          text="Every faculty member with their rank, track, and current review."
          count={counts.faculty}
          onClick={open('faculty')}
        />

        <FetProgressCard
          count={counts.teams}
          groupCounts={counts.teamGroups}
          behindCount={counts.teamsBehind}
          onNavigate={onNavigate}
        />
      </OverviewGroup>

      <OverviewGroup title="Manage Access and Records">
        <AccessSummaryCard summary={counts.access} onNavigate={onNavigate} />

        <OverviewCard
          title="Banner Conflicts"
          text="Field changes and new people from the last Banner pull waiting for a decision, plus reviewed faculty missing a rank or rank start date."
          count={counts.bannerConflicts}
          onClick={open('banner-conflicts')}
        />

        <AuditLogsCard summary={counts.auditLogs} onNavigate={onNavigate} />

        <OverviewCard
          title="Email Settings"
          text="Dates and timing for review emails, and whether automatic sending is turned on."
          onClick={open('email-settings')}
        />
      </OverviewGroup>
    </div>
  )
}

export default AdminOverviewCards
