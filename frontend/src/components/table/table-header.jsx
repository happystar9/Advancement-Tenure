import { Icons } from '../icons/icons.jsx'

const HEAD_CLASS = 'text-[11px] font-semibold tracking-wide text-badger-600 uppercase'
// Each cell sticks on its own so the header stays on screen while the page scrolls.
const PAD_CLASS =
  'sticky top-0 z-10 bg-badger-50 px-2 py-2 shadow-[inset_0_-1px_0_var(--color-badger-200)] first:pl-7 last:pr-7'

const NAME_WIDTH_CLASS = 'w-52'

function widthClass(column) {
  return column?.headerClass ?? (column?.isName ? NAME_WIDTH_CLASS : '')
}

function SortMark({ dir }) {
  return (
    <svg viewBox="0 0 12 16" className="size-3" aria-hidden="true">
      {Icons.sortAsc.map((d) => (
        <path key={d} d={d} fill="currentColor" className={dir === 'asc' ? 'text-badger-700' : 'text-badger-200'}/>
      ))}

      {Icons.sortDesc.map((d) => (
        <path key={d} d={d} fill="currentColor" className={dir === 'desc' ? 'text-badger-700' : 'text-badger-200'}/>
      ))}
    </svg>
  )
}

function SortableHeader({ column, sort, onSort }) {
  const isActive = sort?.key === column.key
  const dir = isActive ? sort.dir : null

  return (
    <th className={`${PAD_CLASS} ${widthClass(column)}`} aria-sort={isActive ? (dir === 'asc' ? 'ascending' : 'descending') : 'none'}>
      <button
        type="button"
        className="inline-flex cursor-pointer items-center gap-1 font-semibold tracking-wide text-badger-600 uppercase"
        onClick={() => onSort(column.key)}
      >
        {column.label}
        <SortMark dir={dir} />
      </button>
    </th>
  )
}

function TableHeader({ table, sort, onSort }) {
  const headerGroup = table.getHeaderGroups()[0]

  if (!headerGroup) {
    return null
  }

  return (
    <thead>
      <tr className={HEAD_CLASS}>
        {headerGroup.headers.map((header) => {
          const column = header.column.columnDef.meta

          if (column?.isSortable === false) {
            return (
              <th key={header.id} className={`${PAD_CLASS} ${widthClass(column)}`}>
                <table.FlexRender header={header} />
              </th>
            )
          }

          return <SortableHeader key={header.id} column={column} sort={sort} onSort={onSort} />
        })}
      </tr>
    </thead>
  )
}

export default TableHeader