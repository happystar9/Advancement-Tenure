import ToolbarFilter from './filters/toolbar-filter.jsx'

function ToolbarFilterList({ filters, searchId, filterProps }) {
  return filters.map((filter, index) => (
    <ToolbarFilter
      key={filter.id ?? `${filter.type}-${filter.key ?? index}`}
      filter={filter}
      searchId={searchId}
      {...filterProps}
    />
  ))
}

export default ToolbarFilterList
