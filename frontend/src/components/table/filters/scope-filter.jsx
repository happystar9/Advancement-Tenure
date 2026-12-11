import FilterChip from './filter-chip.jsx'

function ScopeFilter({
  scope,
  onChange,
  allCount,
  needsActionCount,
  needsActionLabel = 'Needs action',
  currentCount = 0,
  currentLabel,
  finishedCount = 0,
  finishedLabel,
  hasAllChip = true,
}) {
  return (
    <div className="flex flex-wrap gap-1.5">
      {currentLabel ? (
        <FilterChip
          label={currentLabel}
          count={currentCount}
          isActive={scope === 'current'}
          onClick={() => onChange('current')}
        />
      ) : null}
      {hasAllChip ? (
        <FilterChip
          label="All"
          count={allCount}
          isActive={scope === 'all'}
          onClick={() => onChange('all')}
        />
      ) : null}
      <FilterChip
        label={needsActionLabel}
        count={needsActionCount}
        isActive={scope === 'needs-action'}
        onClick={() => onChange('needs-action')}
      />
      {finishedLabel ? (
        <FilterChip
          label={finishedLabel}
          count={finishedCount}
          isActive={scope === 'finished'}
          onClick={() => onChange('finished')}
        />
      ) : null}
    </div>
  )
}

export default ScopeFilter
