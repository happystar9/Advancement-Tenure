function SearchFilter({
  id,
  value,
  onChange,
  label = 'Search',
  placeholder = 'Search...',
}) {
  return (
    <div>
      <label className="sr-only" htmlFor={id}>
        {label}
      </label>
      <input
        id={id}
        type="search"
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder={placeholder}
        className="w-56 rounded-lg border border-badger-200 bg-white px-2.5 py-1.5 text-xs text-gray-800 outline-none focus:border-orange-500"
      />
    </div>
  )
}

export default SearchFilter
