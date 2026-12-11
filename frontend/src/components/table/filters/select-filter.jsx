function optionValue(option) {
  return typeof option === 'object' ? option.value : option
}

function optionLabel(option) {
  return typeof option === 'object' ? option.label : option
}

function SelectFilter({
  id,
  label,
  value,
  onChange,
  options,
  emptyLabel = 'All',
  hasEmptyOption = true,
  hint,
}) {
  if (options.length === 0) {
    return null
  }

  return (
    <div>
      <label className="sr-only" htmlFor={id}>
        {label}
      </label>
      <select
        id={id}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        title={hint}
        className="cursor-pointer rounded-lg border border-badger-200 bg-white px-2.5 py-1.5 text-xs text-gray-800 outline-none focus:border-orange-500"
      >
        {hasEmptyOption ? <option value="">{emptyLabel}</option> : null}
        {options.map((option) => (
          <option key={optionValue(option)} value={optionValue(option)}>
            {optionLabel(option)}
          </option>
        ))}
      </select>
    </div>
  )
}

export default SelectFilter
