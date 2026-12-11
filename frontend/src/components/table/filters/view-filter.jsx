import { useSearchParams } from 'react-router-dom'

// A dropdown whose options are page views; choosing one switches the page's ?view= instead of filtering rows.
function ViewFilter({ id, label, value, options }) {
  const [, setSearchParams] = useSearchParams()

  return (
    <div>
      <label className="sr-only" htmlFor={id}>
        {label}
      </label>
      <select
        id={id}
        value={value}
        onChange={(event) => setSearchParams({ view: event.target.value })}
        className="cursor-pointer rounded-lg border border-badger-200 bg-white px-2.5 py-1.5 text-xs text-gray-800 outline-none focus:border-orange-500"
      >
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    </div>
  )
}

export default ViewFilter
