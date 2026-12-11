const ACTION_LINK = 'cursor-pointer text-sm font-semibold text-badger-700 underline hover:text-badger-800'

function PacketAction({ label, onClick }) {
  return (
    <button type="button" onClick={onClick} className={ACTION_LINK}>
      {label}
    </button>
  )
}

function PacketRow({ label, value, actionLabel, onAction, children = null }) {
  return (
    <li className="flex flex-wrap items-center justify-between gap-3 px-4 py-3">
      <span className="text-sm font-medium text-badger-800">{label}</span>
      <span className="flex flex-wrap items-center gap-4">
        <span className="text-xs text-gray-500">{value}</span>
        {actionLabel ? <PacketAction label={actionLabel} onClick={onAction} /> : null}
        {children}
      </span>
    </li>
  )
}

export { PacketAction }
export default PacketRow
