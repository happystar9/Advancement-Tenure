function DateRangeFilter({ from, to, onChange }) {
  return (
    <div className="flex items-center gap-2">
      <label className="text-xs text-gray-500">
        From
        <input
          type="date"
          value={from}
          onChange={(event) => onChange('from', event.target.value)}
          className="ml-1 rounded-lg border border-badger-200 bg-white px-2 py-1 text-sm text-badger-800"
        />
      </label>
      <label className="text-xs text-gray-500">
        To
        <input
          type="date"
          value={to}
          onChange={(event) => onChange('to', event.target.value)}
          className="ml-1 rounded-lg border border-badger-200 bg-white px-2 py-1 text-sm text-badger-800"
        />
      </label>
    </div>
  )
}

export default DateRangeFilter
