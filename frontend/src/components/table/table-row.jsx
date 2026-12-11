import FacultyPhoto from '../faculty-photo.jsx'
import Pill from '../pill.jsx'
import formatTableDate from '../../lib/table/format-table-date.js'
import ExpandChevron from './expand-chevron.jsx'
import ExpandedDetails from './expanded-details.jsx'
import ReviewCell from './review-cells.jsx'

// A word too long for its column wraps instead of running into the next one.
const PAD_CLASS = 'px-2 py-3 break-words first:pl-7 last:pr-7'

function cellValue(row, column) {
  if (column.value) {
    return column.value(row)
  }

  return row[column.key]
}

const BEHIND_EDGE_CLASS = 'shadow-[inset_4px_0_0_var(--color-red-400)]'

function cellClass(column, isBehind) {
  const base = column.isName ? PAD_CLASS : `${PAD_CLASS} text-gray-600`

  return column.isName && isBehind ? `${base} ${BEHIND_EDGE_CLASS}` : base
}

function NameCell({ row, column, rowMode, isOpen, onNameClick }) {
  const name = (
    <span className="flex min-w-0 flex-col">
      <span className="font-medium text-blue-700 underline">{cellValue(row, column)}</span>
      {row.email ? <span className="truncate text-xs font-normal text-gray-400" title={row.email}>
          {row.email}
        </span> : null}
      {row.leftOn ? <Pill tone="neutral" className="mt-0.5 self-start">Left on {formatTableDate(row.leftOn)}</Pill> : null}
    </span>
  )

  return (
    <span className="flex items-center gap-1.5">
      {rowMode === 'expand' ? <ExpandChevron isOpen={isOpen} /> : null}
      {column.hasPhoto !== false ? (
        <FacultyPhoto photoUrl={row.photoUrl} name={cellValue(row, column)} sizeClass="mr-1.5 w-10" />
      ) : null}
      {onNameClick ? (
        <button
          type="button"
          className="min-w-0 cursor-pointer text-left hover:text-orange-700"
          onClick={(event) => {
            event.stopPropagation()
            onNameClick(row, event)
          }}
        >
          {name}
        </button>
      ) : (
        name
      )}
    </span>
  )
}

function TableRow({ row, rowMode, onNavigate, onNameClick, getRowHint, getExpandActions }) {
  const data = row.original
  const columns = row.getAllCells().map((cell) => cell.column.columnDef.meta)
  const isOpen = rowMode === 'expand' && row.getIsExpanded()
  const isInteractive = rowMode === 'expand' || rowMode === 'navigate'
  const handleClick = rowMode === 'expand' ? () => row.toggleExpanded() : (event) => onNavigate?.(data, event)
  const expandActions = getExpandActions?.(data) ?? []
  const cellCount = columns.length
  const rowTone = columns.map((column) => column?.rowClass?.(data)).filter(Boolean).join(' ')
  const hint = rowMode === 'navigate' ? getRowHint?.(data) : undefined

  return (
    <>
      <tr
        className={`border-b border-badger-100 transition-colors ${
          isInteractive ? 'cursor-pointer hover:bg-badger-50' : ''
        } ${isOpen ? 'bg-badger-50' : rowTone}`}
        onClick={isInteractive ? handleClick : undefined}
        title={hint}
        aria-expanded={rowMode === 'expand' ? isOpen : undefined}
      >
        {row.getAllCells().map((cell) => {
          const column = cell.column.columnDef.meta

          return (
            <td key={cell.id} className={cellClass(column, data.isBehind)}>
              {column.render ? (
                column.render(data)
              ) : column.isName ? (
                <NameCell
                  row={data}
                  column={column}
                  rowMode={rowMode}
                  isOpen={isOpen}
                  onNameClick={onNameClick ?? onNavigate}
                />
              ) : column.cell ? (
                <ReviewCell column={column} row={data} onNavigate={onNavigate} />
              ) : (
                cell.getValue()
              )}
            </td>
          )
        })}
      </tr>
      {rowMode === 'expand' && isOpen ? (
        <tr className="border-b border-badger-100">
          <td colSpan={cellCount} className="border-t border-badger-200 bg-badger-100 px-6 py-3">
            <ExpandedDetails row={data} expandActions={expandActions} />
          </td>
        </tr>
      ) : null}
    </>
  )
}

export default TableRow
