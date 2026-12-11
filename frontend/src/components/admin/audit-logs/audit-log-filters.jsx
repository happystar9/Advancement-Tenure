import DateRangeFilter from '../../table/filters/date-range-filter.jsx'
import FilterChip from '../../table/filters/filter-chip.jsx'
import SearchFilter from '../../table/filters/search-filter.jsx'
import SelectFilter from '../../table/filters/select-filter.jsx'
import { presetRange } from '../../../lib/admin/audit-logs/audit-log-presets.js'

const ACTION_OPTIONS = [
  { value: 'add', label: 'Added' },
  { value: 'edit', label: 'Edited' },
  { value: 'remove', label: 'Removed' },
  { value: 'sync', label: 'Synced' },
]

const AREA_OPTIONS = {
  activity: [
    { value: 'reviews', label: 'Reviews' },
    { value: 'dossiers', label: 'Dossiers and documents' },
    { value: 'faculty', label: 'Faculty records' },
  ],
  access: [
    { value: 'pages', label: 'Pages' },
    { value: 'sign-ins', label: 'Sign-ins' },
    { value: 'reviews', label: 'Reviews' },
    { value: 'dossiers', label: 'Dossiers and documents' },
    { value: 'samples', label: 'Sample documents' },
  ],
}

const DATE_PRESETS = [
  { id: 'today', label: 'Today', days: 0 },
  { id: 'week', label: 'Last 7 days', days: 6 },
  { id: 'month', label: 'Last 30 days', days: 29 },
]

function DateFilters({ filters, onChange }) {
  const isAllTime = !filters.from && !filters.to

  function applyPreset(days) {
    const range = presetRange(days)

    onChange('from', range.from)
    onChange('to', range.to)
  }

  function clearDates() {
    onChange('from', '')
    onChange('to', '')
  }

  return (
    <div className="flex flex-wrap items-center gap-1.5">
      <FilterChip label="All time" isActive={isAllTime} onClick={clearDates} />
      {DATE_PRESETS.map((preset) => {
        const range = presetRange(preset.days)
        const isActive = filters.from === range.from && filters.to === range.to

        return (
          <FilterChip
            key={preset.id}
            label={preset.label}
            isActive={isActive}
            onClick={() => applyPreset(preset.days)}
          />
        )
      })}
      <div className="ml-2">
        <DateRangeFilter from={filters.from} to={filters.to} onChange={onChange} />
      </div>
    </div>
  )
}

function AuditLogFilters({ filters, searchText, onSearchChange, onChange, onReset }) {
  const isActivity = filters.tab === 'activity'

  return (
    <div className="grid gap-3">
      <DateFilters filters={filters} onChange={onChange} />

      <div className="flex flex-wrap items-center gap-2">
        <SearchFilter
          id="audit-log-search"
          label="Search by person"
          placeholder="Search by person..."
          value={searchText}
          onChange={onSearchChange}
        />

        {isActivity ? (
          <SelectFilter
            id="audit-log-action"
            label="Action"
            value={filters.action}
            options={ACTION_OPTIONS}
            emptyLabel="All actions"
            onChange={(value) => onChange('action', value)}
          />
        ) : null}

        <SelectFilter
          id="audit-log-area"
          label="Area"
          value={filters.area}
          options={AREA_OPTIONS[filters.tab]}
          emptyLabel="All areas"
          onChange={(value) => onChange('area', value)}
        />

        <label className="flex cursor-pointer items-center gap-1.5 text-xs text-gray-700">
          <input
            type="checkbox"
            checked={filters.unusual}
            onChange={(event) => onChange('unusual', event.target.checked)}
            className="cursor-pointer accent-orange-600"
          />
          Unusual only
        </label>

        <button type="button" onClick={onReset} className="ml-auto cursor-pointer text-xs text-badger-600 hover:text-orange-700">
          Clear filters
        </button>
      </div>
    </div>
  )
}

export default AuditLogFilters
