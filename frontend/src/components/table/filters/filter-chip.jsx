const CHIP_CLASS = 'cursor-pointer rounded-lg px-3 py-1 text-xs font-medium'
const ACTIVE_CLASS = 'bg-orange-100 text-orange-800 ring-1 ring-orange-200'
const IDLE_CLASS = 'bg-badger-50 text-badger-700 ring-1 ring-badger-100 hover:bg-badger-100'

function FilterChip({ label, count, isActive, onClick }) {
  const hasCount = count !== undefined && count !== null

  return (
    <button type="button" onClick={onClick} className={`${CHIP_CLASS} ${isActive ? ACTIVE_CLASS : IDLE_CLASS}`}>
      {label}
      {hasCount ? (
        <>
          {' '}
          <span className={isActive ? 'text-orange-700' : 'text-gray-500'}>{count}</span>
        </>
      ) : null}
    </button>
  )
}

export default FilterChip
