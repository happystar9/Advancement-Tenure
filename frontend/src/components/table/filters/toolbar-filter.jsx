import DateRangeFilter from './date-range-filter.jsx'
import SearchFilter from './search-filter.jsx'
import SelectFilter from './select-filter.jsx'
import ViewFilter from './view-filter.jsx'

function ToolbarFilter({
  filter,
  search,
  onSearchChange,
  year,
  onYearChange,
  years,
  selectValues,
  selectOptions,
  onSelectChange,
  searchId,
}) {
  if (filter.type === 'search') {
    return (
      <SearchFilter
        id={filter.id ?? `${searchId}-search`}
        value={search}
        onChange={onSearchChange}
        label={filter.label ?? 'Search'}
        placeholder={filter.placeholder ?? 'Search...'}
      />
    )
  }

  if (filter.type === 'year') {
    return (
      <SelectFilter
        id={filter.id ?? `${searchId}-year`}
        label="Academic year"
        hasEmptyOption={false}
        value={year}
        onChange={onYearChange}
        options={years}
      />
    )
  }

  if (filter.type === 'dates') {
    return (
      <DateRangeFilter
        from={selectValues.from ?? ''}
        to={selectValues.to ?? ''}
        onChange={onSelectChange}
      />
    )
  }

  if (filter.type === 'view') {
    return (
      <ViewFilter
        id={filter.id ?? `${searchId}-view`}
        label={filter.label ?? 'View'}
        value={filter.value}
        options={filter.options}
      />
    )
  }

  if (filter.type === 'select') {
    const value = selectValues[filter.key] ?? ''

    return (
      <SelectFilter
        id={filter.id ?? `${searchId}-${filter.key}`}
        label={filter.label ?? filter.key}
        value={value}
        hint={filter.hint ? filter.hint(value) : undefined}
        onChange={(value) => onSelectChange(filter.key, value)}
        options={filter.options ?? selectOptions[filter.key] ?? []}
        emptyLabel={filter.emptyLabel ?? `All ${filter.label ?? filter.key}s`}
      />
    )
  }

  return null
}

export default ToolbarFilter
