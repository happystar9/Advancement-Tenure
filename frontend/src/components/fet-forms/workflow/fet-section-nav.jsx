import SelectorRows from '../../selector-rows.jsx'

const BODY_RULE = 'mt-8 border-t border-badger-300 pt-8'

function ColumnTitle({ children, info }) {
  if (!children && !info) {
    return null
  }

  return (
    <div className="flex items-center gap-2 px-1">
      {children ? (
        <p className="text-sm font-semibold text-badger-800">{children}</p>
      ) : null}
      {info}
    </div>
  )
}

function withSelectedSurface(items, selectedId) {
  return (items ?? []).map(function markSelected(item) {
    const children = item.children?.length
      ? withSelectedSurface(item.children, selectedId)
      : item.children
    const childIsSelected = Boolean(
      children?.some(function hasSelected(child) {
        return child.id === selectedId
      }),
    )

    return {
      ...item,
      children,
      surfaceClass:
        item.id === selectedId || childIsSelected
          ? 'bg-badger-50'
          : item.surfaceClass || '',
    }
  })
}

function TopSectionNav({ items, selectedId, onSelect, footer = null, message = '' }) {
  return (
    <nav aria-label="Faculty information sections" className="relative flex flex-wrap items-center gap-3">
      {items.map(function renderItem(item) {
        const isSelected = item.id === selectedId

        return (
          <div key={item.id} className="flex items-center gap-2">
            {item.info}
            <button
              type="button"
              aria-pressed={isSelected}
              onClick={() => onSelect(item.id)}
              className={`cursor-pointer rounded-xl border px-4 py-2 text-sm font-semibold shadow-sm transition-colors ${
                isSelected
                  ? 'border-badger-700 bg-badger-700 text-white'
                  : 'border-badger-200 bg-white text-badger-800 hover:bg-badger-50'
              }`}
            >
              {item.label}
              {item.caption ? (
                <span className={`ml-2 text-xs ${isSelected ? 'text-white/80' : 'text-gray-500'}`}>
                  {item.caption}
                </span>
              ) : null}
            </button>
          </div>
        )
      })}
      {footer}
      {message ? (
        <p className="absolute top-full left-0 mt-2 text-xs text-green-700">{message}</p>
      ) : null}
    </nav>
  )
}

function FetSectionLayout({
  items,
  selectedId,
  onSelect,
  navFooter = null,
  navTitle = '',
  navInfo = null,
  contentTitle = '',
  contentInfo = null,
  navPlacement = 'side',
  navMessage = '',
  hasDivider = true,
  children,
}) {
  const frameClass = hasDivider ? BODY_RULE : ''

  if (!items || items.length === 0) {
    return (
      <div className={frameClass}>
        <div className="grid min-w-0 gap-2">
          <ColumnTitle info={contentInfo}>{contentTitle}</ColumnTitle>
          <div className="relative z-10 min-w-0">{children}</div>
        </div>
      </div>
    )
  }

  if (navPlacement === 'top') {
    return (
      <div className={`${frameClass} grid gap-6`}>
        <TopSectionNav
          items={items}
          selectedId={selectedId}
          onSelect={onSelect}
          footer={navFooter}
          message={navMessage}
        />
        <div className="grid min-w-0 gap-2">
          <ColumnTitle info={contentInfo}>{contentTitle}</ColumnTitle>
          <div className="relative z-10 min-w-0">{children}</div>
        </div>
      </div>
    )
  }

  return (
    <div className={`${frameClass} grid items-start gap-6 lg:grid-cols-[18rem_minmax(0,1fr)]`}>
      <div className="grid gap-2">
        <ColumnTitle info={navInfo}>{navTitle}</ColumnTitle>
        <SelectorRows
          items={withSelectedSurface(items, selectedId)}
          selectedId={selectedId}
          onSelect={onSelect}
        />
        {navFooter}
      </div>
      <div className="grid min-w-0 gap-2">
        <ColumnTitle info={contentInfo}>{contentTitle}</ColumnTitle>
        <div className="relative z-10 min-w-0">{children}</div>
      </div>
    </div>
  )
}

export default FetSectionLayout
