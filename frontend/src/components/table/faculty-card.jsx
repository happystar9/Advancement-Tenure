import FacultyPhoto from '../faculty-photo.jsx'
import ReviewCell from './review-cells.jsx'
import { SMALL_PRIMARY_BUTTON } from '../button-styles.js'

function CardValue({ row, column, onNavigate }) {
  if (column.render) {
    return column.render(row)
  }

  return <ReviewCell column={column} row={row} onNavigate={onNavigate} />
}

function CardField({ row, column, onNavigate }) {
  return (
    <div className={column.isCardWide ? 'col-span-2 min-w-0' : 'min-w-0'}>
      <dt className="text-[11px] font-medium uppercase tracking-wide text-gray-500">{column.label}</dt>
      <dd className={`mt-0.5 text-sm text-gray-700 ${column.isCardWide ? '' : 'truncate'}`}>
        <CardValue column={column} row={row} onNavigate={onNavigate} />
      </dd>
    </div>
  )
}

function FacultyCard({ row, columns, actions = [], onNameClick, onNavigate }) {
  const nameColumn = columns.find((column) => column.isName)
  const leadColumns = columns.filter((column) => column.isCardLead)
  const fieldColumns = columns.filter((column) => !column.isName && !column.isCardLead)
  const name = nameColumn ? row[nameColumn.key] : row.name

  return (
    <article className={`flex flex-col gap-4 rounded-2xl border-2 border-badger-100 bg-white p-4 shadow-sm ${
      row.isBehind ? 'shadow-[inset_4px_0_0_var(--color-red-400)]' : ''
    }`}>
      <div className="flex items-start gap-3">
        {leadColumns.map((column) => (
          <div key={column.key} className="pt-4">{column.render(row)}</div>
        ))}

        <FacultyPhoto photoUrl={row.photoUrl} name={name} sizeClass="w-12" />

        <div className="min-w-0 flex-1 pt-1">
          <button
            type="button"
            onClick={() => onNameClick?.(row)}
            className="cursor-pointer text-left text-base font-semibold text-blue-700 underline hover:text-orange-700"
          >
            {name || '—'}
          </button>
        </div>

        <div className="flex shrink-0 flex-col items-end gap-1.5">
          {actions.map((action) => (
            <button key={action.label} type="button" onClick={() => action.onClick(row)} className={SMALL_PRIMARY_BUTTON}>
              {action.label}
            </button>
          ))}
        </div>
      </div>

      <dl className="grid grid-cols-2 gap-x-4 gap-y-3">
        {fieldColumns.map((column) => (
          <CardField key={column.key} row={row} column={column} onNavigate={onNavigate ?? onNameClick} />
        ))}
      </dl>
    </article>
  )
}

export default FacultyCard
