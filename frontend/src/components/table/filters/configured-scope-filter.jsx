import ScopeFilter from './scope-filter.jsx'

function ConfiguredScopeFilter({ filter, scope, onScopeChange, allCount, needsActionCount, currentCount, finishedCount }) {
  return (
    <ScopeFilter
      scope={scope}
      onChange={onScopeChange}
      allCount={allCount}
      needsActionCount={needsActionCount}
      needsActionLabel={filter.needsActionLabel}
      currentCount={currentCount}
      currentLabel={filter.currentLabel}
      finishedCount={finishedCount}
      finishedLabel={filter.finishedLabel}
      hasAllChip={filter.hasAllChip}
    />
  )
}

export default ConfiguredScopeFilter
