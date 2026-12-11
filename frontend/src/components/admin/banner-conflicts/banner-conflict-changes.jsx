import useReviewSelection from '../../../hooks/admin/use-review-selection.js'
import { PRIMARY_BUTTON, SECONDARY_BUTTON, formatValue, groupByPerson } from '../../../lib/admin/banner-conflicts/banner-conflict-format.js'
import TrackPicker from './track-picker.jsx'

const HEAD_CLASS =
  'sticky top-0 z-10 bg-white px-3 py-2 text-left text-xs font-semibold uppercase tracking-wide text-gray-500 shadow-[inset_0_-1px_0_var(--color-badger-100)]'
const CELL_CLASS = 'px-3 py-2 align-top text-sm text-gray-800'

function ShownValue({ conflict, text }) {
  if (!text) {
    return <span className="italic text-gray-400">(blank)</span>
  }

  return <span>{formatValue(conflict, text)}</span>
}

function ChangeRow({ conflict, selection, onResolve, isBusy }) {
  return (
    <tr className="border-t border-badger-50">
      <td className={CELL_CLASS}>
        <input
          type="checkbox"
          aria-label={`Select ${conflict.label} for ${conflict.personName}`}
          className="cursor-pointer accent-orange-600"
          checked={selection.isSelected(conflict.id)}
          onChange={() => selection.toggle(conflict.id)}
        />
      </td>
      <td className={`${CELL_CLASS} font-medium`}>{conflict.label}</td>
      <td className={CELL_CLASS}><ShownValue conflict={conflict} text={conflict.ourValue} /></td>
      <td className={`${CELL_CLASS} font-semibold text-badger-800`}>
        <ShownValue conflict={conflict} text={conflict.bannerValue} />
      </td>
      <td className={`${CELL_CLASS} whitespace-nowrap text-right`}>
        <div className="inline-flex gap-2">
          <button type="button" disabled={isBusy} onClick={() => onResolve([conflict.id], 'use_banner')} className={PRIMARY_BUTTON}>
            Use Banner
          </button>
          <button type="button" disabled={isBusy} onClick={() => onResolve([conflict.id], 'keep_ours')} className={SECONDARY_BUTTON}>
            Keep ours
          </button>
        </div>
      </td>
    </tr>
  )
}

function PersonGroup({ group, trackChoices, selection, onResolve, isBusy }) {
  return (
    <div className="overflow-clip rounded-xl border border-badger-100 bg-white">
      <div className="flex flex-wrap items-center justify-between gap-2 bg-badger-50 px-3 py-2">
        <div>
          <p className="font-semibold text-badger-800">{group.personName}</p>
          <p className="text-xs text-gray-500">Banner ID {group.bannerId}</p>
        </div>
        <TrackPicker
          facultyId={group.facultyId}
          personName={group.personName}
          currentTrack={group.tenureStatus}
          trackChoices={trackChoices}
        />
      </div>
      <table className="w-full border-collapse">
        <thead>
          <tr>
            <th scope="col" className={`${HEAD_CLASS} w-10`}><span className="sr-only">Select</span></th>
            <th scope="col" className={HEAD_CLASS}>Field</th>
            <th scope="col" className={HEAD_CLASS}>Ours</th>
            <th scope="col" className={HEAD_CLASS}>Banner</th>
            <th scope="col" className={HEAD_CLASS}><span className="sr-only">Decision</span></th>
          </tr>
        </thead>
        <tbody>
          {group.conflicts.map((conflict) => (
            <ChangeRow key={conflict.id} conflict={conflict} selection={selection} onResolve={onResolve} isBusy={isBusy} />
          ))}
        </tbody>
      </table>
    </div>
  )
}

function ChangesBulkBar({ selection, visibleCount, onResolve, isBusy }) {
  const count = selection.selectedVisible.length

  function resolveSelected(choice) {
    onResolve(selection.selectedVisible, choice, selection.clear)
  }

  return (
    <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-badger-100 bg-white px-4 py-3">
      <label className="flex cursor-pointer items-center gap-2 text-sm text-gray-700">
        <input
          type="checkbox"
          className="cursor-pointer accent-orange-600"
          checked={selection.isAllVisible}
          disabled={visibleCount === 0}
          onChange={(event) => selection.setAllVisible(event.target.checked)}
        />
        Select all {visibleCount} shown
      </label>
      <div className="flex flex-wrap gap-2">
        <button type="button" disabled={count === 0 || isBusy} onClick={() => resolveSelected('use_banner')} className={PRIMARY_BUTTON}>
          Use Banner for selected ({count})
        </button>
        <button type="button" disabled={count === 0 || isBusy} onClick={() => resolveSelected('keep_ours')} className={SECONDARY_BUTTON}>
          Keep ours for selected ({count})
        </button>
      </div>
    </div>
  )
}

function BannerConflictChanges({ conflicts, trackChoices, onResolve, isBusy }) {
  const selection = useReviewSelection(conflicts.map((conflict) => conflict.id))

  if (conflicts.length === 0) {
    return <p className="text-sm text-gray-500">No field or office changes to review.</p>
  }

  return (
    <div className="grid gap-3">
      <ChangesBulkBar selection={selection} visibleCount={conflicts.length} onResolve={onResolve} isBusy={isBusy} />
      {groupByPerson(conflicts).map((group) => (
        <PersonGroup
          key={group.key}
          group={group}
          trackChoices={trackChoices}
          selection={selection}
          onResolve={onResolve}
          isBusy={isBusy}
        />
      ))}
    </div>
  )
}

export default BannerConflictChanges
