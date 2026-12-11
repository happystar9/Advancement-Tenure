const ROW_BUTTON_CLASS =
  'flex w-full cursor-pointer items-center justify-between gap-3 rounded-lg px-2 py-1 text-left text-sm text-gray-700 hover:bg-badger-50 hover:text-badger-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-badger-500'
const ALERT_CLASS = 'font-medium text-red-700 hover:text-red-800'

function CountRow({ label, count, hasLoaded, isAlert, onClick }) {
  return (
    <li>
      <button type="button" onClick={onClick} className={`${ROW_BUTTON_CLASS} ${isAlert ? ALERT_CLASS : ''}`}>
        <span>{label}</span>
        <span className="font-semibold">{hasLoaded ? count ?? 0 : '—'}</span>
      </button>
    </li>
  )
}

function CountListCard({ title, text, count, rows, hasLoaded, onOpen }) {
  const hasCount = typeof count === 'number'

  return (
    <div className="relative h-full rounded-2xl border-2 border-badger-100 bg-white p-6 shadow-md transition duration-200 hover:border-badger-500 hover:shadow-lg">
      <button
        type="button"
        onClick={onOpen}
        className="block w-full cursor-pointer text-left focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-badger-500"
      >
        {hasCount ? (
          <span className="absolute top-5 right-6 text-3xl font-bold leading-none text-badger-800">
            {count}
          </span>
        ) : null}
        <p className={`text-xl font-semibold text-badger-800 ${hasCount ? 'pr-12' : ''}`}>{title}</p>
        <p className="mt-2 text-sm text-gray-600">{text}</p>
      </button>

      <ul className="mt-3 grid gap-0.5">
        {rows.map((row) => (
          <CountRow
            key={row.key}
            label={row.label}
            count={row.count}
            hasLoaded={hasLoaded}
            isAlert={row.isAlert}
            onClick={row.onClick}
          />
        ))}
      </ul>
    </div>
  )
}

export default CountListCard
