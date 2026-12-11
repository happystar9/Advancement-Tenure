import ConfiguredScopeFilter from './configured-scope-filter.jsx'

// Scope pills a table opts into with `isTabs`, so they still show when the other filters are collapsed or in card view.
function ScopeTabs({ filters = [], onScopeChange, ...scopeProps }) {
  const scopeFilter = filters.find((filter) => filter.type === 'scope' && filter.isTabs)

  if (!scopeFilter || !onScopeChange) {
    return null
  }

  return <ConfiguredScopeFilter filter={scopeFilter} onScopeChange={onScopeChange} {...scopeProps} />
}

export default ScopeTabs
