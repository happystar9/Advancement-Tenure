function behindCount(group) {
  return group.rows.filter((row) => row.isBehind).length
}

function RailStatus({ group }) {
  const behind = behindCount(group)

  if (group.rows.length === 0) {
    return <span className="text-[11px] text-gray-400">No faculty</span>
  }

  if (behind > 0) {
    return <span className="text-[11px] font-semibold text-red-700">{behind} behind</span>
  }

  return <span className="text-[11px] text-gray-500">On track</span>
}

function railItemClass(isActive, isEmpty) {
  const base = 'flex w-full cursor-pointer items-center gap-3 rounded-lg border px-2.5 py-1.5 text-left transition-colors'

  if (isActive) {
    return `${base} border-badger-400 bg-badger-50`
  }

  return `${base} border-badger-200 hover:bg-badger-50/60 ${isEmpty ? 'opacity-60' : ''}`
}

function StepMarker({ group, isActive }) {
  if (!group.step) {
    return null
  }

  const tone = isActive ? 'bg-badger-200 text-badger-800' : 'bg-badger-100 text-badger-700'

  return (
    <span className={`flex size-5 shrink-0 items-center justify-center rounded-full text-[11px] font-bold ${tone}`} aria-hidden="true">
      {group.step}
    </span>
  )
}

function RailItem({ group, isActive, onJump }) {
  const isEmpty = group.rows.length === 0

  return (
    <li>
      <button
        type="button"
        onClick={() => onJump(group.id)}
        aria-current={isActive ? 'location' : undefined}
        className={railItemClass(isActive, isEmpty)}
      >
        <StepMarker group={group} isActive={isActive} />
        <span className="flex min-w-0 flex-1 flex-col">
          <span className={`text-sm leading-tight ${isActive ? 'font-semibold text-badger-800' : 'font-medium text-gray-800'}`}>
            {group.shortLabel}
          </span>
          <RailStatus group={group} />
        </span>
        <span className="shrink-0 rounded-full bg-badger-100/70 px-2 py-0.5 text-[11px] font-semibold text-badger-700">
          {group.rows.length}
        </span>
      </button>
    </li>
  )
}

function FetGroupRail({ title, groups, activeId, onJump }) {
  return (
    <nav aria-label={`Jump to ${title.toLowerCase()}`} className="sticky top-6 hidden self-start lg:block">
      <p className="px-2.5 pt-1 text-[11px] font-semibold uppercase tracking-wide text-gray-500">{title}</p>
      <ul className="mt-2 flex flex-col gap-1">
        {groups.map((group) => (
          <RailItem key={group.id} group={group} isActive={group.id === activeId} onJump={onJump} />
        ))}
      </ul>
    </nav>
  )
}

function chipClass(isActive, isEmpty) {
  const base = 'inline-flex cursor-pointer items-center gap-1.5 rounded-lg border px-3 py-1.5 text-xs font-semibold'

  if (isActive) {
    return `${base} border-badger-300 bg-badger-50 text-badger-800`
  }

  return `${base} border-badger-200 bg-white text-badger-700 hover:bg-badger-50 ${isEmpty ? 'opacity-60' : ''}`
}

function FetGroupChips({ groups, activeId, onJump }) {
  return (
    <nav aria-label="Jump to group" className="sticky top-0 z-10 -mx-2 mt-3 flex flex-wrap justify-center gap-2 bg-gray-50/95 px-2 py-3 backdrop-blur lg:hidden">
      {groups.map((group) => (
        <button
          key={group.id}
          type="button"
          onClick={() => onJump(group.id)}
          aria-current={group.id === activeId ? 'location' : undefined}
          className={chipClass(group.id === activeId, group.rows.length === 0)}
        >
          {group.shortLabel}
          <span className="font-normal text-gray-500">{group.rows.length}</span>
        </button>
      ))}
    </nav>
  )
}

export { FetGroupChips }
export default FetGroupRail
