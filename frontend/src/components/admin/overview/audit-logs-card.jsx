import { REASON_OPTIONS, presetRange } from '../../../lib/admin/audit-logs/audit-log-presets.js'
import CountListCard from './count-list-card.jsx'

const VIEW = 'audit-logs'
const WEEK_DAYS = 6

function AuditLogsCard({ summary, onNavigate }) {
  const week = presetRange(WEEK_DAYS)

  function open(filters) {
    return function openFiltered() {
      onNavigate(VIEW, filters)
    }
  }

  const rows = [
    {
      key: 'today',
      label: 'Changes today',
      count: summary?.today,
      onClick: open(presetRange(0)),
    },
    ...REASON_OPTIONS.map((reason) => ({
      key: reason.value,
      label: reason.label,
      count: summary?.reasons?.[reason.value],
      onClick: open({ ...week, reason: reason.value }),
    })),
    {
      key: 'unusual',
      label: 'Unusual activity',
      count: summary?.unusual,
      isAlert: summary?.unusual > 0,
      onClick: open({ ...week, unusual: 'true' }),
    },
  ]

  return (
    <CountListCard
      title="Audit Logs"
      text="Changes made in the last 7 days."
      count={summary?.week}
      rows={rows}
      hasLoaded={Boolean(summary)}
      onOpen={open({})}
    />
  )
}

export default AuditLogsCard
