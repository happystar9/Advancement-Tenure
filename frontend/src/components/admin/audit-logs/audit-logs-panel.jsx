import useAuditLogs from '../../../hooks/admin/use-audit-logs.js'
import SectionTabs from '../../section-tabs.jsx'
import { reasonLabel } from '../../../lib/admin/audit-logs/audit-log-presets.js'
import AuditLogEntry from './audit-log-entry.jsx'
import AuditLogFilters from './audit-log-filters.jsx'
import { SECONDARY_BUTTON } from '../../button-styles.js'

const TABS = [
  { id: 'activity', label: 'Activity' },
  { id: 'access', label: 'Sign-In/Views' },
]

const TAB_DESCRIPTIONS = {
  activity: 'Changes people made: added, edited, removed, and synced records.',
  access: 'Sign-ins, pages opened, and records viewed.',
}

function ActiveFilterChip({ label, onClear }) {
  return (
    <span className="inline-flex items-center gap-1 rounded-lg bg-badger-100 px-2.5 py-1 text-xs font-medium text-badger-800">
      {label}
      <button
        type="button"
        aria-label={`Remove filter ${label}`}
        onClick={onClear}
        className="cursor-pointer px-0.5 text-gray-500 hover:text-orange-700"
      >
        ×
      </button>
    </span>
  )
}

function ActiveFilters({ filters, onClearRecord, onClearReason }) {
  if (!filters.targetLabel && !filters.reason) {
    return null
  }

  return (
    <div className="flex flex-wrap items-center gap-2">
      <span className="text-xs text-gray-500">Showing only:</span>
      {filters.reason ? <ActiveFilterChip label={reasonLabel(filters.reason)} onClear={onClearReason} /> : null}
      {filters.targetLabel ? (
        <ActiveFilterChip label={`${filters.targetLabel} #${filters.rowId}`} onClear={onClearRecord} />
      ) : null}
    </div>
  )
}

function EntryList({ logs }) {
  if (logs.isLoading) {
    return (
      <div className="grid gap-3 p-4">
        {[0, 1, 2, 3, 4].map((index) => (
          <div key={index} className="h-4 animate-pulse rounded bg-badger-100" />
        ))}
      </div>
    )
  }

  if (logs.error) {
    return <p className="p-4 text-sm text-red-700">{logs.error.message}</p>
  }

  if (logs.entries.length === 0) {
    return <p className="p-4 text-sm text-gray-500">No log entries match these filters.</p>
  }

  return (
    <ul>
      {logs.entries.map((entry) => (
        <AuditLogEntry
          key={entry.id}
          entry={entry}
          onFilterRecord={logs.filterRecord}
        />
      ))}
    </ul>
  )
}

function AuditLogsPanel({ initialFilters }) {
  const logs = useAuditLogs(initialFilters)
  const { filters } = logs

  return (
    <section className="grid gap-4">
      <div>
        <h2 className="text-2xl font-semibold text-badger-800">Audit Logs</h2>
        <p className="mt-1 text-sm text-gray-600">{TAB_DESCRIPTIONS[filters.tab]}</p>
      </div>

      <SectionTabs tabs={TABS} activeId={filters.tab} onChange={logs.setTab} />

      <AuditLogFilters
        filters={filters}
        searchText={logs.searchText}
        onSearchChange={logs.setSearchText}
        onChange={logs.setFilter}
        onReset={logs.resetFilters}
      />

      <ActiveFilters
        filters={filters}
        onClearRecord={logs.clearRecord}
        onClearReason={() => logs.setFilter('reason', '')}
      />

      <div className="rounded-2xl border border-badger-100 bg-white shadow-sm">
        <EntryList logs={logs} />
      </div>

      {logs.hasMore ? (
        <button
          type="button"
          onClick={() => logs.loadMore()}
          disabled={logs.isLoadingMore}
          className={`${SECONDARY_BUTTON} mx-auto`}
        >
          {logs.isLoadingMore ? 'Loading...' : 'Load more'}
        </button>
      ) : null}
    </section>
  )
}

export default AuditLogsPanel
