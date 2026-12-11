function rowClass(isSelected, isNested, surfaceClass) {
  const surface = surfaceClass || 'bg-white'

  if (isSelected && isNested) {
    return 'bg-blue-100/80 text-badger-800'
  }

  if (isSelected) {
    return `rounded-2xl border-2 border-badger-300 ${surface} text-badger-800 shadow-sm`
  }

  if (isNested) {
    return 'bg-badger-50 text-badger-800 hover:bg-badger-100'
  }

  const hoverClass = surfaceClass ? 'hover:bg-badger-100/50' : 'hover:bg-badger-50/60'

  return `rounded-2xl border-2 border-badger-100 ${surface} text-badger-800 shadow-sm ${hoverClass}`
}

function captionClass(captionTone) {
  if (captionTone === 'positive') {
    return 'text-green-700'
  }

  return 'text-gray-500'
}

function RowCard({
  children,
  className = '',
  borderClass = 'border border-badger-100',
  surfaceClass = 'bg-white',
  isClipped = true,
}) {
  const clipClass = isClipped ? 'overflow-hidden' : ''

  return (
    <div className={`${clipClass} rounded-2xl ${surfaceClass} shadow-sm ${borderClass} ${className}`}>
      {children}
    </div>
  )
}

function RowCardList({ children, divided = true }) {
  const listClass = divided ? 'divide-y divide-badger-100' : 'grid gap-2'

  return <ul className={listClass}>{children}</ul>
}

function itemPad(isNested, hasInfo) {
  if (isNested) {
    return hasInfo ? 'py-3 pl-14 pr-12' : 'py-3 pr-4 pl-14'
  }

  if (hasInfo) {
    return 'py-3 pr-4 pl-12'
  }

  return 'px-4 py-3'
}

function RowCardItem({
  label,
  caption = '',
  captionTone = 'muted',
  isSelected = false,
  isNested = false,
  leading = null,
  info = null,
  surfaceClass = '',
  onClick,
}) {
  const frameClass = isNested ? '' : rowClass(isSelected, false, surfaceClass)

  return (
    <li className={`relative ${frameClass}`}>
      <button
        type="button"
        aria-pressed={isSelected}
        onClick={onClick}
        className={`flex w-full cursor-pointer items-center justify-between gap-3 text-left ${itemPad(isNested, Boolean(info))} ${isNested ? rowClass(isSelected, true) : ''}`}
      >
        <span className="flex min-w-0 items-center gap-2">
          {leading}
          <span className="truncate text-sm font-semibold">{label}</span>
        </span>
        {caption ? <span className={`shrink-0 text-xs ${captionClass(captionTone)}`}>{caption}</span> : null}
      </button>
      {info ? <div className="absolute top-1/2 left-2 z-10 -translate-y-1/2">{info}</div> : null}
    </li>
  )
}

export { RowCardItem, RowCardList }
export default RowCard
